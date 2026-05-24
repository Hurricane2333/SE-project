"""
第3步:知识抽取(实体抽取 + 属性抽取 + 关系抽取)

输入:
- data/zhaopin_cleaned.csv(由第2步清洗脚本输出)
  字段包含:岗位名称、公司名称、薪资、工作地点、经验要求、学历要求、公司性质、公司规模、公司行业、技能标签、详情页链接

输出(Neo4j 导入三件套及扩展关系):
- data/nodes_position.csv:岗位实体(Position)及其属性
- data/nodes_skill.csv:技能实体(Skill)
- data/nodes_city.csv:城市实体(City)
- data/nodes_company.csv:公司实体(Company)
- data/rel_pos_skill.csv:岗位-技能关系 (Position)-[:REQUIRE]->(Skill)
- data/rel_pos_city.csv:岗位-城市关系 (Position)-[:IN_CITY]->(City)
- data/rel_pos_company.csv:岗位-公司关系 (Position)-[:POSTED_BY]->(Company)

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


@dataclass(frozen=True)
class Salary:
    # 解析后的薪资结构，用于把原始字符串拆成可计算/可筛选的字段
    salary_text: str
    salary_min: float | None
    salary_max: float | None
    salary_months: int | None


def parse_salary(s: str) -> Salary:
    # 将清洗后的薪资格式(如 "11-17 *14")解析为 min/max/months
    # 如果无法解析或为“面议”，就只保留 salary_text，其他字段为空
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
    # 从“工作地点”中提取主城市:
    # 例如 "北京·朝阳·左家庄" -> ("北京", "北京·朝阳·左家庄")
    display = (location or "").strip()
    if not display:
        return "", ""
    for sep in ("·", "-", "—", "–", " ", "，", ","):
        if sep in display:
            return display.split(sep, 1)[0].strip(), display
    return display, display


def normalize_skill_name(name: str) -> str:
    # 技能名称做最小规范化:
    # - 去前后空格、合并多空格
    # - 处理少量常见同义/写法(c# / csharp -> C#，c++/cpp -> C++，.net -> .NET 等)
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
    # 将“技能标签”列拆成技能数组:
    # - 支持中英文逗号/分号分隔
    # - 每条岗位内部去重(大小写不敏感)
    raw = (tags or "").strip()
    if not raw:
        return []
    parts = re.split(r"[,，;；]+", raw)
    skills: list[str] = []
    for p in parts:
        n = normalize_skill_name(p)
        if n:
            skills.append(n)
    seen: set[str] = set()
    deduped: list[str] = []
    for s in skills:
        key = s.lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(s)
    return deduped


def normalize_detail_url(url: str) -> str:
    # 清理详情页链接，只保留 scheme://host/path，去掉 query/fragment，便于稳定生成ID与去重
    u = (url or "").strip()
    if not u:
        return ""
    parsed = urlparse(u)
    if not parsed.scheme or not parsed.netloc:
        return u
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"


def position_id_from_url(url: str) -> str:
    # 使用 jobdetail 页面中的编号生成岗位ID:
    # 例如 http://www.zhaopin.com/jobdetail/CC000054840J40736639806.htm -> ZP_CC000054840J40736639806
    #
    # 如果 URL 不符合预期，退化为对 base_url 做 sha1 前缀，尽量保证稳定唯一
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
    # 写出 CSV(utf-8-sig 方便 Excel 直接打开不乱码)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def main() -> None:
    # 1) 定位输入输出路径(以 se-project 为根)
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

    # 2) 各类“抽取结果”的内存容器:
    # - positions:岗位实体(id -> 属性字典)
    # - skills_set:技能实体(小写key -> 规范化后的展示名)
    # - cities_set:城市实体(城市名集合)
    # - companies_set:公司实体(公司名集合)
    # - rel_skill_set:岗位-技能关系 (岗位id, 技能名)
    # - rel_city_set:岗位-城市关系 (岗位id, 城市名)
    # - rel_company_set:岗位-公司关系 (岗位id, 公司名)
    positions: dict[str, dict] = {}
    skills_set: dict[str, str] = {}
    cities_set: set[str] = set()
    companies_set: set[str] = set()
    rel_skill_set: set[tuple[str, str]] = set()
    rel_city_set: set[tuple[str, str]] = set()
    rel_company_set: set[tuple[str, str]] = set()

    # 3) 逐行读取清洗后的数据，完成:
    # - 实体抽取:岗位节点、技能节点
    # - 属性抽取:薪资/城市/经验/学历/公司信息等写入岗位节点属性
    # - 关系抽取:岗位 -> 技能 的 REQUIRE 关系
    with open(input_file, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            job_name = (row.get("岗位名称") or "").strip()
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

            if not job_name:
                continue

            pid = position_id_from_url(detail_url)
            city, city_display = normalize_city(location_raw)
            salary = parse_salary(salary_raw)

            # 岗位实体(Position)+ 属性抽取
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

            # 技能实体(Skill)与岗位-技能关系(REQUIRE)
            skills = split_skills(skill_tags)
            for s in skills:
                key = s.lower()
                if key not in skills_set:
                    skills_set[key] = s
                rel_skill_set.add((pid, skills_set[key]))

            # 城市实体(City)与岗位-城市关系(IN_CITY)
            if city:
                cities_set.add(city)
                rel_city_set.add((pid, city))

            # 公司实体(Company)与岗位-公司关系(POSTED_BY)
            if company_name:
                companies_set.add(company_name)
                rel_company_set.add((pid, company_name))

    # 4) 将内存结构转换为可写出的行列表，并排序(保证输出稳定、方便 diff/复现)
    position_rows = list(positions.values())
    position_rows.sort(key=lambda r: r["id:ID"])

    skill_rows = [{"id:ID": s} for s in sorted(skills_set.values(), key=lambda x: x.lower())]
    city_rows = [{"id:ID": c} for c in sorted(cities_set)]
    company_rows = [{"id:ID": c} for c in sorted(companies_set)]

    rel_skill_rows = [
        {":START_ID": pid, ":END_ID": skill, "source": "zhaopin"}
        for (pid, skill) in sorted(rel_skill_set, key=lambda t: (t[0], t[1].lower()))
    ]
    rel_city_rows = [
        {":START_ID": pid, ":END_ID": city, "source": "zhaopin"}
        for (pid, city) in sorted(rel_city_set)
    ]
    rel_company_rows = [
        {":START_ID": pid, ":END_ID": company, "source": "zhaopin"}
        for (pid, company) in sorted(rel_company_set)
    ]

    # 5) 写出所有 CSV 文件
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
