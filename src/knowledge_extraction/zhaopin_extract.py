"""
第3步:知识抽取(实体抽取 + 属性抽取 + 关系抽取)

输入:
- data/zhaopin_cleaned.csv(由第2步清洗脚本输出)
  字段包含:岗位名称、公司名称、薪资、工作地点、经验要求、学历要求、公司性质、公司规模、公司行业、技能标签、详情页链接

输出(Neo4j 导入三件套及扩展关系):
- data/data_extracted/nodes_position.csv:岗位实体(Position)及其属性
- data/data_extracted/nodes_skill.csv:技能实体(Skill)
- data/data_extracted/nodes_city.csv:城市实体(City)
- data/data_extracted/nodes_company.csv:公司实体(Company)
- data/data_extracted/rel_pos_skill.csv:岗位-技能关系 (Position)-[:REQUIRE]->(Skill)
- data/data_extracted/rel_pos_city.csv:岗位-城市关系 (Position)-[:IN_CITY]->(City)
- data/data_extracted/rel_pos_company.csv:岗位-公司关系 (Position)-[:POSTED_BY]->(Company)

说明:
- 本脚本不做“证书/专业”等增强抽取，只基于现有字段落地岗位-技能图谱骨架
- 使用“详情页链接”生成稳定的岗位 ID(ZP_ + jobdetail 编号)
"""

import csv
import hashlib
import os
import re
from dataclasses import dataclass
from urllib.parse import urlparse

import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

# 这些 import/工具在“Step 3/5 逐行抽取”里会用到：
# - csv: 读入清洗后的表、写出节点表/关系表
# - re: 解析薪资、拆分技能标签、从 URL 提取 jobdetail 编号
# - hashlib/os: 当 URL 不符合预期时，用 hash/随机数生成兜底岗位 ID（保证一定能生成）
# - urlparse: 规范化详情页链接（去掉 query/fragment），让同一岗位链接更稳定


@dataclass(frozen=True)
class Salary:
    """薪资解析结构：把字符串拆成 min/max/months（解析失败则为 None）。"""

    salary_text: str
    salary_min: float | None
    salary_max: float | None
    salary_months: int | None


def parse_salary(s: str) -> Salary:
    """把清洗后的薪资格式（如 '11-17 *14'）解析为结构体。"""

    # Step 3/5 会调用这个函数：把“薪资”字符串拆成数值字段，写进 Position 的 salary_min/salary_max/salary_months
    text = (s or "").strip()
    if not text or "面议" in text:
        return Salary(salary_text=text or "面议", salary_min=None, salary_max=None, salary_months=None)

    m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*(?:\*(\d+))?\s*$", text)
    if not m:
        return Salary(salary_text=text, salary_min=None, salary_max=None, salary_months=None)

    low = float(m.group(1))
    high = float(m.group(2))
    months = int(m.group(3)) if m.group(3) else None
    return Salary(salary_text=text, salary_min=low, salary_max=high, salary_months=months)


def normalize_city(location: str) -> tuple[str, str]:
    """从“工作地点”中提取主城市，并保留展示字段（例如 '北京·朝阳·左家庄'）。"""

    # Step 3/5 会调用这个函数：
    # - 返回 city：用于 City 节点、Position->City 关系
    # - 返回 display：原始展示字符串，写进 Position.city_display 方便排查/展示
    display = (location or "").strip()
    if not display:
        return "", ""
    for sep in ("·", "-", "—", "–", " ", "，", ","):
        if sep in display:
            return display.split(sep, 1)[0].strip(), display
    return display, display


def normalize_skill_name(name: str) -> str:
    """技能名称做最小规范化：处理空白、少量常见写法（C# / C++ / .NET / SQL 等）。"""

    # Step 3/5 -> split_skills() 会调用这个函数：避免同一技能出现多个写法导致重复节点（例如 csharp/C#）
    s = (name or "").strip()
    s = re.sub(r"\s+", " ", s)
    if not s:
        return ""

    lower = s.lower()
    if lower in {"c#", "csharp", "c-sharp"}:
        return "C#"
    if lower in {"c++", "cpp"}:
        return "C++"
    if lower == "c":
        return "C"
    if lower in {".net", "dotnet", "dot net"}:
        return ".NET"
    if lower in {"asp.net", "asp .net"}:
        return "ASP.NET"
    if lower in {"sql", "mysql", "oracle"}:
        return lower.upper()

    return s


def split_skills(tags: str) -> list[str]:
    """把“技能标签”列拆成技能数组，并对单岗位内的技能去重（大小写不敏感）。"""

    # Step 3/5 会调用这个函数：把一行里的“技能标签”拆成多个 Skill，并做规范化 + 去重
    raw = (tags or "").strip()
    if not raw:
        return []
    #分离技能标签中的每个技能
    parts = re.split(r"[,，;；]+", raw)
    skills: list[str] = []
    for p in parts:
        n = normalize_skill_name(p)
        if n:
            skills.append(n)
    #去重，
    seen: set[str] = set()
    deduped: list[str] = []
    for s in skills:
        key = s.lower() #小写
        if key in seen:
            continue
        seen.add(key)
        deduped.append(s)
    return deduped


def normalize_detail_url(url: str) -> str:
    """清理详情页链接：只保留 scheme://host/path，去掉 query/fragment。"""

    # Step 3/5 -> position_id_from_url() 会调用这个函数：让 URL 更稳定，避免 query 变化导致同一岗位生成不同 id
    u = (url or "").strip()
    if not u:
        return ""
    parsed = urlparse(u)
    if not parsed.scheme or not parsed.netloc:
        return u
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"


def position_id_from_url(url: str) -> str:
    """使用 jobdetail 页面编号生成岗位 ID；URL 不符合预期时退化为 hash。"""

    # Step 3/5 会调用这个函数：生成 Position 的主键 id（Neo4j 导入时会用作唯一键）
    base = normalize_detail_url(url)
    m = re.search(r"/jobdetail/([^/?#]+)\.htm$", base)
    if m:
        return f"ZP_{m.group(1)}"
    if base:
        h = hashlib.sha1(base.encode("utf-8")).hexdigest()[:16]
        return f"ZP_{h}"
    h = hashlib.sha1(os.urandom(16)).hexdigest()[:16]
    return f"ZP_{h}"


def write_csv(path: str, fieldnames: list[str], rows: list[dict]) -> None:
    """写出 CSV（utf-8-sig 方便 Excel 直接打开不乱码）。"""

    # Step 5/5 会调用这个函数：把 Step 4/5 生成的“行列表”真正写到磁盘
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def main() -> None:
    # Step 1/5：定位输入输出文件路径（固定约定：输入是 data/zhaopin_cleaned.csv，输出是 data/data_extracted/*.csv）
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, "..", ".."))

    input_file = os.path.join(project_root, "data", "zhaopin_cleaned.csv")
    out_positions = os.path.join(project_root, "data/data_extracted", "nodes_position.csv")
    out_skills = os.path.join(project_root, "data/data_extracted", "nodes_skill.csv")
    out_cities = os.path.join(project_root, "data/data_extracted", "nodes_city.csv")
    out_companies = os.path.join(project_root, "data/data_extracted", "nodes_company.csv")
    out_rel_skill = os.path.join(project_root, "data/data_extracted", "rel_pos_skill.csv")
    out_rel_city = os.path.join(project_root, "data/data_extracted", "rel_pos_city.csv")
    out_rel_company = os.path.join(project_root, "data/data_extracted", "rel_pos_company.csv")

    if not os.path.exists(input_file):
        raise FileNotFoundError(f"找不到清洗后的数据文件: {input_file}")

    # Step 2/5：准备“去重 + 组装输出”的内存容器
    # - 之所以先放内存：方便对同一个 id 去重、对技能/城市/公司做集合去重、对关系做集合去重。
    positions: dict[str, dict] = {}
    skills_set: dict[str, str] = {}
    cities_set: set[str] = set()
    companies_set: set[str] = set()
    rel_skill_set: set[tuple[str, str]] = set()
    rel_city_set: set[tuple[str, str]] = set()
    rel_company_set: set[tuple[str, str]] = set()

    # Step 3/5：逐行读取清洗后的表，完成三件事：
    # 1) 实体抽取：Position/Skill/City/Company 四类节点
    # 2) 属性抽取：把薪资/地点/经验/学历/公司信息写入 Position 节点属性
    # 3) 关系抽取：Position->Skill / Position->City / Position->Company 三类边
    with open(input_file, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            job_name = (row.get("岗位名称") or "").strip()
            if not job_name:
                continue

            company_name = (row.get("公司名称") or "").strip()
            salary_raw = (row.get("薪资") or "").strip()
            location_raw = (row.get("工作地点") or "").strip()
            exp_raw = (row.get("经验要求") or "").strip()
            edu_raw = (row.get("学历要求") or "").strip()
            company_type = (row.get("公司性质") or "").strip()
            company_scale = (row.get("公司规模") or "").strip()
            company_industry = (row.get("公司行业") or "").strip()
            skill_tags = (row.get("技能标签") or "").strip()
            detail_url = (row.get("详情页链接") or "").strip()

            # 核心：岗位唯一 ID。优先用 jobdetail 编号，保证“同一岗位详情页”跨运行稳定。
            pid = position_id_from_url(detail_url)
            # 城市：抽主城市（用于建 City 节点和关系），同时保留原展示（用于 UI 展示/排查）。
            city, city_display = normalize_city(location_raw)
            # 薪资：解析出 min/max/months（后续推荐/筛选会用到数值字段）。
            salary = parse_salary(salary_raw)

            # Position 节点：以 pid 为主键；如果 pid 重复，后写入会覆盖前写入（等价于按 pid 去重）。
            positions[pid] = {
                "id:ID": pid,
                "name_cn:label": job_name,
                "company_name": company_name,
                "salary_text": salary.salary_text,
                "salary_min": "" if salary.salary_min is None else salary.salary_min,
                "salary_max": "" if salary.salary_max is None else salary.salary_max,
                "salary_months": "" if salary.salary_months is None else salary.salary_months,
                "city": city,
                "city_display": city_display,
                "working_exp": exp_raw,
                "edu_level": edu_raw,
                "company_type": company_type,
                "company_scale": company_scale,
                "company_industry": company_industry,
                "detail_url": normalize_detail_url(detail_url),
                "source": "zhaopin",
            }

            # Skill 节点 + Position->Skill 关系：单岗位内技能先做规范化与去重，整体再用 set 去重关系。
            for s in split_skills(skill_tags):
                key = s.lower()
                if key not in skills_set:
                    skills_set[key] = s
                rel_skill_set.add((pid, skills_set[key]))

            # City 节点 + Position->City 关系：只要主城市非空就建立。
            if city:
                cities_set.add(city)
                rel_city_set.add((pid, city))

            # Company 节点 + Position->Company 关系：公司名非空就建立。
            if company_name:
                companies_set.add(company_name)
                rel_company_set.add((pid, company_name))

    # Step 4/5：把 Step 2/5 的“内存容器”变成“可以直接写 CSV 的 rows 列表”，并做排序保证输出稳定。
    #
    # 为什么要做这一步（你可以用“从集合/字典 -> 行列表 -> CSV”来理解）：
    # - Step 3/5 里我们为了去重，用了 dict/set 保存结果；但 csv.DictWriter 需要 list[dict] 这种“行”的形式。
    # - set/dict 本身是无序的，如果不排序，每次写出来的 CSV 行顺序可能不同，导致：
    #   - 导入 Neo4j 时虽然不影响正确性，但不利于复现和排查
    #
    # 所以 Step 4/5 做两件事：
    # 1) 把 positions/skills_set/cities_set/companies_set/rel_*_set 转成对应的 rows 列表
    # 2) 给这些 rows 排序，保证每次输出一致
    position_rows = list(positions.values())
    # Position：positions 的 value 本来就是“每个岗位一行 dict”，直接取出来即可；再按 id 排序保证稳定
    position_rows.sort(key=lambda r: r["id:ID"])
    # Skill：skills_set 的 value 是规范化后的技能名（用于作为 Skill.id），组装成 {"id:ID": "..."} 的行
    # 这里按 lower() 排序是为了大小写更稳定（例如 SQL / sql）
    skill_rows = [{"id:ID": s} for s in sorted(skills_set.values(), key=lambda x: x.lower())]
    # City/Company：集合里只有字符串 id，同样包装成 {"id:ID": "..."} 的行
    city_rows = [{"id:ID": c} for c in sorted(cities_set)]
    company_rows = [{"id:ID": c} for c in sorted(companies_set)]

    # 关系表：Step 3/5 时用 set 去重，这里把 (start,end) tuple 转成 Neo4j 导入格式的行 dict
    rel_skill_rows = [
        {":START_ID": pid, ":END_ID": skill, "source": "zhaopin"}
        for (pid, skill) in sorted(rel_skill_set, key=lambda t: (t[0], t[1].lower()))
    ]
    # Position->City：按 (pid, city) 排序输出
    rel_city_rows = [{":START_ID": pid, ":END_ID": city, "source": "zhaopin"} for (pid, city) in sorted(rel_city_set)]
    # Position->Company：按 (pid, company) 排序输出
    rel_company_rows = [
        {":START_ID": pid, ":END_ID": company, "source": "zhaopin"}
        for (pid, company) in sorted(rel_company_set)
    ]

    # Step 5/5：把节点表/关系表写到 data/data_extracted/（Neo4j LOAD CSV / admin import 都能用）
    write_csv(
        out_positions,
        [
            "id:ID",
            "name_cn:label",
            "company_name",
            "salary_text",
            "salary_min",
            "salary_max",
            "salary_months",
            "city",
            "city_display",
            "working_exp",
            "edu_level",
            "company_type",
            "company_scale",
            "company_industry",
            "detail_url",
            "source",
        ],
        position_rows,
    )
    write_csv(out_skills, ["id:ID"], skill_rows)
    write_csv(out_cities, ["id:ID"], city_rows)
    write_csv(out_companies, ["id:ID"], company_rows)
    write_csv(out_rel_skill, [":START_ID", ":END_ID", "source"], rel_skill_rows)
    write_csv(out_rel_city, [":START_ID", ":END_ID", "source"], rel_city_rows)
    write_csv(out_rel_company, [":START_ID", ":END_ID", "source"], rel_company_rows)

    print("知识抽取完成:")
    print(f"- 岗位节点: {len(position_rows)} -> {out_positions}")
    print(f"- 技能节点: {len(skill_rows)} -> {out_skills}")
    print(f"- 城市节点: {len(city_rows)} -> {out_cities}")
    print(f"- 公司节点: {len(company_rows)} -> {out_companies}")
    print(f"- 岗位-技能关系: {len(rel_skill_rows)} -> {out_rel_skill}")
    print(f"- 岗位-城市关系: {len(rel_city_rows)} -> {out_rel_city}")
    print(f"- 岗位-公司关系: {len(rel_company_rows)} -> {out_rel_company}")


if __name__ == "__main__":
    main()
