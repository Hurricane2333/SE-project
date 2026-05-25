import argparse  # 解析命令行参数（比如 Neo4j 地址、是否只建约束等）
import base64  # 用于把 "用户名:密码" 编码成 Basic Auth 需要的 base64 字符串
import json  # 用于构造/解析 Neo4j HTTP 接口的 JSON 请求/响应
import os  # 读取环境变量、处理一些运行参数的默认值
import sys  # 向 stderr 输出错误信息、设置进程退出码
import urllib.error  # 捕获 HTTP 请求的错误（比如 401/404）
import urllib.request  # 使用标准库发 HTTP 请求（不依赖 requests）

DEFAULT_NEO4J_PASSWORD = "11111111"  # 如果你不想每次手动传密码，可以在这里改成你 docker 启动时设置的密码


def _basic_auth_header(user: str, password: str) -> str:
    token = base64.b64encode(f"{user}:{password}".encode("utf-8")).decode("ascii")  # 按 Basic Auth 规范编码凭证
    return f"Basic {token}"  # 组装成 HTTP Header 里的 Authorization 值


def run_cypher(
    *,
    base_http_url: str,
    database: str,
    user: str,
    password: str,
    statement: str,
    parameters: dict | None = None,
    timeout_sec: int = 600,
) -> dict:
    base = base_http_url.rstrip("/")  # 统一把末尾的 "/" 去掉，避免拼 URL 时出现双斜杠
    url = f"{base}/db/{database}/tx/commit"  # Neo4j HTTP 事务提交接口（一次提交一组 Cypher）
    body = {  # 按 Neo4j HTTP API 的格式构造请求体
        "statements": [  # 一个请求里可以包含多条语句，这里为了简单每次只发一条
            {
                "statement": statement,  # 要执行的 Cypher 语句
                "parameters": parameters or {},  # Cypher 参数（可选；没有就用空字典）
            }
        ]
    }  # 请求体结构到这里结束

    req = urllib.request.Request(  # 构造一次 HTTP 请求对象
        url=url,  # 目标地址：Neo4j 的 tx/commit
        data=json.dumps(body).encode("utf-8"),  # 把请求体 JSON 序列化为 bytes（HTTP POST 的 body）
        method="POST",  # Neo4j 的该接口使用 POST
        headers={  # HTTP 头信息
            "Content-Type": "application/json",  # 说明 body 是 JSON
            "Accept": "application/json",  # 希望返回 JSON
            "Authorization": _basic_auth_header(user, password),  # Basic Auth 登录
        },  # headers 结束
    )  # Request 构造结束

    try:  # 捕获网络/鉴权/服务异常，把错误转成更好读的 RuntimeError
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:  # 发起请求并等待响应（设置超时）
            raw = resp.read().decode("utf-8", errors="replace")  # 读取响应并按 UTF-8 解码（无法解码的字符替换）
    except urllib.error.HTTPError as e:  # Neo4j 返回了非 2xx 的 HTTP 状态码（如 401、404、500）
        raw = e.read().decode("utf-8", errors="replace") if e.fp else str(e)  # 尽量读取响应体，便于定位问题
        raise RuntimeError(f"HTTP {e.code} calling Neo4j: {raw}") from e  # 抛出可读错误（包含 HTTP code 和返回内容）
    except Exception as e:  # 其它异常（如连接超时、DNS、网络断开等）
        raise RuntimeError(f"Failed calling Neo4j: {e}") from e  # 统一包装异常，便于脚本直接报错停止

    try:  # 把 Neo4j 返回的 JSON 字符串解析为 Python dict
        payload = json.loads(raw)  # 解析响应
    except Exception as e:  # 如果不是合法 JSON，就说明返回内容不符合预期（或被代理/错误页替换）
        raise RuntimeError(f"Neo4j returned non-JSON response: {raw[:500]}") from e  # 截断前 500 字符输出辅助定位

    errors = payload.get("errors") or []  # Neo4j HTTP API 会把 Cypher 错误放在 errors 字段里
    if errors:  # 如果有任何错误，就直接失败（避免“部分成功”导致数据不一致）
        msg = "; ".join(f"{er.get('code')}: {er.get('message')}" for er in errors)  # 把多个错误拼成一条可读字符串
        raise RuntimeError(msg)  # 抛出异常并中断脚本

    return payload  # 返回 Neo4j 的完整响应（通常包含 results 和 errors 两部分）


def _statements_create_constraints() -> list[str]:
    return [  # 返回一组“建约束/索引”的 Cypher 语句（IF NOT EXISTS 保证可重复执行）
        "CREATE CONSTRAINT position_id IF NOT EXISTS FOR (p:Position) REQUIRE p.id IS UNIQUE;",  # 岗位唯一键
        "CREATE CONSTRAINT skill_id IF NOT EXISTS FOR (s:Skill) REQUIRE s.id IS UNIQUE;",  # 技能唯一键
        "CREATE CONSTRAINT city_id IF NOT EXISTS FOR (c:City) REQUIRE c.id IS UNIQUE;",  # 城市唯一键
        "CREATE CONSTRAINT company_id IF NOT EXISTS FOR (c:Company) REQUIRE c.id IS UNIQUE;",  # 公司唯一键
        "CREATE CONSTRAINT role_key IF NOT EXISTS FOR (r:Role) REQUIRE r.key IS UNIQUE;",  # Role 唯一键（用于晋升关系）
        "CREATE INDEX position_base IF NOT EXISTS FOR (p:Position) ON (p.base_position);",  # 常用查询字段索引：基础岗位
        "CREATE INDEX position_level IF NOT EXISTS FOR (p:Position) ON (p.level);",  # 常用查询字段索引：层级
    ]  # 语句列表结束


def _statement_import_simple_nodes(label: str, csv_name: str) -> str:
    # 返回“导入仅有 id:ID 的节点表”的 Cypher（Skill/City/Company 共用）
    return f"""
LOAD CSV WITH HEADERS FROM 'file:///{csv_name}' AS row
CALL (row) {{
  WITH row, coalesce(row['id:ID'], row['\ufeffid:ID']) AS node_id
  WHERE node_id IS NOT NULL AND node_id <> ''
  MERGE (n:{label} {{id: node_id}})
}} IN TRANSACTIONS OF 5000 ROWS;
""".strip()


def _statement_import_positions(csv_name: str) -> str:
    # 返回“导入 Position 节点”的 Cypher（从指定 CSV 文件加载）
    return f"""
LOAD CSV WITH HEADERS FROM 'file:///{csv_name}' AS row
CALL (row) {{
  WITH
    row,
    coalesce(row['id:ID'], row['\ufeffid:ID']) AS pid,
    coalesce(row['name_cn:label'], row['\ufeffname_cn:label']) AS name_cn
  WHERE pid IS NOT NULL AND pid <> ''
  MERGE (p:Position {{id: pid}})
  SET p.name_cn          = name_cn,
      p.company_name     = nullIf(row.company_name, ''),
      p.salary_text      = nullIf(row.salary_text, ''),
      p.salary_min       = CASE WHEN row.salary_min IS NULL OR row.salary_min = '' THEN null ELSE toFloat(row.salary_min) END,
      p.salary_max       = CASE WHEN row.salary_max IS NULL OR row.salary_max = '' THEN null ELSE toFloat(row.salary_max) END,
      p.salary_months    = CASE WHEN row.salary_months IS NULL OR row.salary_months = '' THEN null ELSE toInteger(toFloat(row.salary_months)) END,
      p.city             = nullIf(row.city, ''),
      p.city_display     = nullIf(row.city_display, ''),
      p.working_exp      = nullIf(row.working_exp, ''),
      p.edu_level        = nullIf(row.edu_level, ''),
      p.company_type     = nullIf(row.company_type, ''),
      p.company_scale    = nullIf(row.company_scale, ''),
      p.company_industry = nullIf(row.company_industry, ''),
      p.detail_url       = nullIf(row.detail_url, ''),
      p.source           = nullIf(row.source, ''),
      p.level            = nullIf(row.level, ''),
      p.base_position    = nullIf(row.base_position, ''),
      p.promotion_path   = nullIf(row.promotion_path, ''),
      p.promotion_levels = CASE WHEN row.promotion_path IS NULL OR row.promotion_path = '' THEN [] ELSE split(row.promotion_path, ' -> ') END
}} IN TRANSACTIONS OF 5000 ROWS;
""".strip()


def _statement_import_rel_pos_skill(csv_name: str) -> str:
    # 返回“导入 Position-REQUIRES-Skill 关系”的 Cypher
    return f"""
LOAD CSV WITH HEADERS FROM 'file:///{csv_name}' AS row
CALL (row) {{
  MATCH (p:Position {{id: row[":START_ID"]}})
  MERGE (s:Skill {{id: row[":END_ID"]}})
  MERGE (p)-[r:REQUIRES]->(s)
  SET r.source = row.source
}} IN TRANSACTIONS OF 5000 ROWS;
""".strip()


def _statement_import_rel_pos_city(csv_name: str) -> str:
    # 返回“导入 Position-LOCATED_IN-City 关系”的 Cypher
    return f"""
LOAD CSV WITH HEADERS FROM 'file:///{csv_name}' AS row
CALL (row) {{
  MATCH (p:Position {{id: row[":START_ID"]}})
  MERGE (c:City {{id: row[":END_ID"]}})
  MERGE (p)-[r:LOCATED_IN]->(c)
  SET r.source = row.source
}} IN TRANSACTIONS OF 5000 ROWS;
""".strip()


def _statement_import_rel_pos_company(csv_name: str) -> str:
    # 返回“导入 Position-OFFERED_BY-Company 关系”的 Cypher
    return f"""
LOAD CSV WITH HEADERS FROM 'file:///{csv_name}' AS row
CALL (row) {{
  MATCH (p:Position {{id: row[":START_ID"]}})
  MERGE (c:Company {{id: row[":END_ID"]}})
  MERGE (p)-[r:OFFERED_BY]->(c)
  SET r.source = row.source
}} IN TRANSACTIONS OF 5000 ROWS;
""".strip()


def _statement_import_rel_pos_promotion(csv_name: str) -> str:
    # 返回“导入岗位-岗位晋升关系 PROMOTES_TO”的 Cypher
    return f"""
LOAD CSV WITH HEADERS FROM 'file:///{csv_name}' AS row
CALL (row) {{
  MATCH (p1:Position {{id: row[":START_ID"]}})
  MATCH (p2:Position {{id: row[":END_ID"]}})
  MERGE (p1)-[r:PROMOTES_TO]->(p2)
  SET r.promotion_level = nullIf(row.promotion_level, '')
}} IN TRANSACTIONS OF 5000 ROWS;
""".strip()


def _statements_build_promotion_graph() -> list[str]:
    return [  # 返回一组“构建晋升关系图”的 Cypher 语句（分三步更清晰）
        """
MATCH (p:Position)
WHERE p.base_position IS NOT NULL AND p.base_position <> ''
  AND p.level IS NOT NULL AND p.level <> ''
MERGE (r:Role {key: p.base_position + '|' + p.level})
ON CREATE SET r.base_position = p.base_position, r.level = p.level;
""".strip(),
        """
MATCH (p:Position)
WHERE p.base_position IS NOT NULL AND p.base_position <> ''
  AND p.level IS NOT NULL AND p.level <> ''
MATCH (r:Role {key: p.base_position + '|' + p.level})
MERGE (p)-[:INSTANCE_OF]->(r);
""".strip(),
        """
MATCH (p:Position)
WHERE p.base_position IS NOT NULL AND p.base_position <> ''
  AND p.level IS NOT NULL AND p.level <> ''
MATCH (from:Role {key: p.base_position + '|' + p.level})
UNWIND coalesce(p.promotion_levels, []) AS nl
WITH p, from, nl
WHERE nl IS NOT NULL AND nl <> ''
MERGE (to:Role {key: p.base_position + '|' + nl})
ON CREATE SET to.base_position = p.base_position, to.level = nl
MERGE (from)-[:NEXT_LEVEL]->(to);
""".strip(),
    ]  # 晋升相关语句列表结束


def main() -> int:
    parser = argparse.ArgumentParser()  # 创建命令行参数解析器
    parser.add_argument("--uri", default=os.getenv("NEO4J_URI", "http://localhost:7474"))  # Neo4j HTTP 地址
    parser.add_argument("--database", default=os.getenv("NEO4J_DATABASE", "neo4j"))  # 目标数据库名（Neo4j 5 默认 neo4j）
    parser.add_argument("--user", default=os.getenv("NEO4J_USER", "neo4j"))  # Neo4j 用户名
    parser.add_argument("--password", default=os.getenv("NEO4J_PASSWORD") or DEFAULT_NEO4J_PASSWORD)  # Neo4j 密码（环境变量优先；否则用脚本内默认）
    parser.add_argument("--timeout-sec", type=int, default=int(os.getenv("NEO4J_TIMEOUT_SEC", "600")))  # HTTP 请求超时
    parser.add_argument("--constraints-only", action="store_true")  # 只创建约束/索引，不导入数据
    parser.add_argument("--import-only", action="store_true")  # 只导入数据，不创建约束/索引
    parser.add_argument("--with-promotion", action="store_true")  # 是否额外生成晋升图（Role/NEXT_LEVEL，基于 promotion_path）
    parser.add_argument("--positions-csv", default="nodes_position.csv")  # 岗位节点 CSV 文件名（在 import 目录下）
    parser.add_argument("--skills-csv", default="nodes_skill.csv")  # 技能节点 CSV 文件名
    parser.add_argument("--cities-csv", default="nodes_city.csv")  # 城市节点 CSV 文件名
    parser.add_argument("--companies-csv", default="nodes_company.csv")  # 公司节点 CSV 文件名
    parser.add_argument("--rel-skill-csv", default="rel_pos_skill.csv")  # 岗位-技能关系 CSV 文件名
    parser.add_argument("--rel-city-csv", default="rel_pos_city.csv")  # 岗位-城市关系 CSV 文件名
    parser.add_argument("--rel-company-csv", default="rel_pos_company.csv")  # 岗位-公司关系 CSV 文件名
    parser.add_argument("--rel-promotion-csv", default="rel_pos_promotion.csv")  # 岗位-岗位晋升关系 CSV 文件名
    args = parser.parse_args()  # 真正解析命令行参数，得到 args 对象

    if not args.password:  # 密码必填：不然 Neo4j 会返回 401
        print("Missing Neo4j password. Set NEO4J_PASSWORD or pass --password.", file=sys.stderr)  # 输出错误到 stderr
        return 2  # 用非 0 退出码表示失败

    if args.constraints_only and args.import_only:  # 两个互斥参数不能同时指定
        print("Choose at most one of --constraints-only / --import-only.", file=sys.stderr)  # 告诉用户正确用法
        return 2  # 参数错误也用非 0 退出码

    def exec_stmt(stmt: str) -> None:  # 一个小封装：用统一的连接参数执行一条 Cypher
        run_cypher(  # 调用上面的 run_cypher 发送 HTTP 请求给 Neo4j
            base_http_url=args.uri,  # Neo4j 的 HTTP 地址
            database=args.database,  # Neo4j 的数据库名
            user=args.user,  # 用户名
            password=args.password,  # 密码
            statement=stmt,  # 要执行的 Cypher
            timeout_sec=args.timeout_sec,  # 超时时间
        )  # 执行结束（失败会抛异常，脚本会退出）

    if not args.import_only:  # 如果不是“仅导入”，就先创建约束/索引
        for stmt in _statements_create_constraints():  # 逐条取出要执行的约束/索引语句
            exec_stmt(stmt)  # 执行该语句

    if not args.constraints_only:  # 如果不是“仅建约束”，就执行导入逻辑
        exec_stmt(_statement_import_simple_nodes("Skill", args.skills_csv))  # 导入 Skill 节点（id:ID）
        exec_stmt(_statement_import_simple_nodes("City", args.cities_csv))  # 导入 City 节点（id:ID）
        exec_stmt(_statement_import_simple_nodes("Company", args.companies_csv))  # 导入 Company 节点（id:ID）
        exec_stmt(_statement_import_positions(args.positions_csv))  # 导入 Position 节点（岗位主表）
        exec_stmt(_statement_import_rel_pos_skill(args.rel_skill_csv))  # 导入岗位-技能关系（同时会 MERGE 出 Skill 节点）
        exec_stmt(_statement_import_rel_pos_city(args.rel_city_csv))  # 导入岗位-城市关系（同时会 MERGE 出 City 节点）
        exec_stmt(_statement_import_rel_pos_company(args.rel_company_csv))  # 导入岗位-公司关系（同时会 MERGE 出 Company 节点）
        exec_stmt(_statement_import_rel_pos_promotion(args.rel_promotion_csv))  # 导入岗位-岗位晋升关系（PROMOTES_TO）
        if args.with_promotion:  # 如果开启晋升图构建
            for stmt in _statements_build_promotion_graph():  # 逐条执行晋升相关 Cypher
                exec_stmt(stmt)  # 执行该语句

        summary = run_cypher(  # 导入完成后做一个最小验收：统计 Position 数量
            base_http_url=args.uri,  # Neo4j HTTP 地址
            database=args.database,  # 数据库名
            user=args.user,  # 用户名
            password=args.password,  # 密码
            statement='MATCH (p:Position) RETURN count(p) AS positions;',  # 统计岗位节点数量
            timeout_sec=args.timeout_sec,  # 超时
        )  # 请求返回后得到 summary（JSON）
        positions = (  # 从 Neo4j 的 JSON 结构里把 count 值取出来（没有就返回 None）
            summary.get("results", [{}])[0].get("data", [{}])[0].get("row", [None])[0]  # 取第一条结果的第一列
            if summary.get("results")  # results 存在才取
            else None  # 否则给 None
        )  # positions 变量计算结束
        print(f"Imported. Position count: {positions}")  # 打印导入结果（便于你确认“确实导进去了”）

    return 0  # 正常结束，返回 0 代表成功


if __name__ == "__main__":
    raise SystemExit(main())  # 以 main() 的返回值作为进程退出码（0 成功，非 0 失败）
