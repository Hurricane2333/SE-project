# Neo4j 导入后常用检查/查询（Cypher）

以下命令在 Neo4j Browser 中直接执行，用于确认数据是否导入成功、关系是否存在、以及做简单抽查。

## 1. 是否有数据

```cypher
MATCH (n) RETURN count(n) AS total_nodes;
```

```cypher
MATCH ()-[r]->() RETURN count(r) AS total_rels;
```

## 2. 各类节点/关系数量

```cypher
MATCH (p:Position) RETURN count(p) AS positions;
MATCH (s:Skill) RETURN count(s) AS skills;
MATCH (c:City) RETURN count(c) AS cities;
MATCH (c:Company) RETURN count(c) AS companies;
```

```cypher
MATCH ()-[r]->()
RETURN type(r) AS rel_type, count(r) AS cnt
ORDER BY cnt DESC;
```

## 3. 抽查：随便看一些节点属性

```cypher
MATCH (p:Position)
RETURN p.id, p.name_cn, p.company_name, p.city, p.salary_text, p.level
LIMIT 20;
```

```cypher
MATCH (s:Skill) RETURN s.id LIMIT 50;
MATCH (c:City) RETURN c.id LIMIT 50;
MATCH (c:Company) RETURN c.id LIMIT 50;
```

## 4. 抽查：关系是否正确连起来

岗位 -> 技能：

```cypher
MATCH (p:Position)-[:REQUIRES]->(s:Skill)
RETURN p.name_cn, collect(s.id)[0..10] AS skills
LIMIT 10;
```

岗位 -> 城市：

```cypher
MATCH (p:Position)-[:LOCATED_IN]->(c:City)
RETURN p.name_cn, c.id AS city
LIMIT 20;
```

岗位 -> 公司：

```cypher
MATCH (p:Position)-[:OFFERED_BY]->(c:Company)
RETURN p.name_cn, c.id AS company
LIMIT 20;
```

## 5. 统计：Top 技能/城市/公司（确认分布是否正常）

Top 技能：

```cypher
MATCH (:Position)-[:REQUIRES]->(s:Skill)
RETURN s.id AS skill, count(*) AS cnt
ORDER BY cnt DESC
LIMIT 20;
```

Top 城市：

```cypher
MATCH (:Position)-[:LOCATED_IN]->(c:City)
RETURN c.id AS city, count(*) AS cnt
ORDER BY cnt DESC
LIMIT 20;
```

Top 公司：

```cypher
MATCH (:Position)-[:OFFERED_BY]->(c:Company)
RETURN c.id AS company, count(*) AS cnt
ORDER BY cnt DESC
LIMIT 20;
```

## 6. 晋升关系（如果你导入了 rel_pos_promotion.csv）

查看是否存在晋升边：

```cypher
MATCH ()-[r:PROMOTES_TO]->()
RETURN count(r) AS promotion_rels;
```

抽查几条晋升边（带 promotion_level 属性）：

```cypher
MATCH (p1:Position)-[r:PROMOTES_TO]->(p2:Position)
RETURN p1.name_cn, r.promotion_level, p2.name_cn
LIMIT 20;
```

## 7. 查某个岗位的“全景”（技能 + 城市 + 公司）

先设置参数（把 pid 换成你库里真实存在的 Position.id）：

```cypher
:param pid => 'ZP_CC000145900J40809320201';
```

```cypher
MATCH (p:Position {id:$pid})
OPTIONAL MATCH (p)-[:REQUIRES]->(s:Skill)
OPTIONAL MATCH (p)-[:LOCATED_IN]->(c:City)
OPTIONAL MATCH (p)-[:OFFERED_BY]->(co:Company)
RETURN
  p.id,
  p.name_cn,
  p.salary_text,
  collect(DISTINCT s.id)[0..20] AS skills,
  collect(DISTINCT c.id) AS cities,
  collect(DISTINCT co.id) AS companies;
```

## 8. （可选）查看约束/索引是否存在

```cypher
SHOW CONSTRAINTS;
SHOW INDEXES;
```
