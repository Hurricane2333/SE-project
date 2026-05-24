# SE-Project-Alpha

## 项目简介

本项目是一个基于 Selenium 的智联招聘职位信息爬虫与知识图谱构建系统，用于批量采集技术岗位数据并进行知识抽取与融合，最终生成可导入Neo4j的图谱数据。

## 功能特点

- 支持多关键词批量采集（C#、C++、Java、JavaScript、HTML5、Python等）
- 自动过滤无技能标签的职位
- 智能翻页策略（点击按钮 + URL构造）
- 随机延时，避免被封锁
- **知识抽取**：岗位实体、技能实体、岗位-技能关系
- **知识融合清洗**：同义词合并、层级标准化、歧义区分、职业晋升路径生成
- 数据输出为 CSV 格式（UTF-8-BOM编码，兼容Excel）

## 技术栈

- Python 3.x
- Selenium
- Edge WebDriver

## 安装依赖

```bash
pip install selenium
```

## 使用说明

1. **配置参数**（在 `src/knowledge_acquisition/zhaopin_stable.py` 中）：
   - `KEYWORDS`: 要采集的关键词列表
   - `MAX_PAGES`: 每个关键词最多采集的页数

2. **运行爬虫**：
   ```bash
   python src/knowledge_acquisition/zhaopin_stable.py
   ```
   - 数据保存到 `data_original/` 文件夹
   - 文件格式：`zhaopin_positions_{keyword}.csv`

3. **数据清洗**（合并、去重、薪资标准化）：
   ```bash
   python src/knowledge_acquisition/zhaopin_clean.py
   ```
   - 输出文件：`data/zhaopin_cleaned.csv`

4. **知识抽取**（实体抽取 + 属性抽取 + 关系抽取）：
   ```bash
   python src/knowledge_extraction/zhaopin_extract.py
   ```
   - 输出文件：
     - `nodes_position.csv`: 岗位实体
     - `nodes_skill.csv`: 技能实体
     - `nodes_city.csv`: 城市实体（IN_CITY）
     - `nodes_company.csv`: 公司实体
     - `rel_pos_skill.csv`: 岗位-技能关系 (REQUIRE) 
     - `rel_pos_city.csv`: 岗位-城市关系 (IN_CITY)
     - `rel_pos_company.csv`: 岗位-公司关系 (POSTED_BY)

5. **知识融合清洗**（同义词合并 + 层级标准化 + 歧义区分 + 晋升路径）：
   ```bash
   python src/knowledge_extraction/zhaopin_fusion.py
   ```
   - 功能说明：
     - 同义词合并：`前端开发`/`web前端` → `前端开发工程师`；`Vue`/`VUE`/`vue` → `Vue`
     - 剔除重复岗位：按岗位+公司+城市+行业去重，保留薪资最高
     - 剔除无效技能：过滤"经验"、"熟悉"、"年以上"等无意义词
     - 层级标准化：识别 `intern`/`junior`/`mid`/`senior`/`lead`/`expert` 等层级
     - 晋升路径生成：如 `mid` → `mid_senior → senior`
     - 同名歧义区分：如 `C#资深软件专家(仪器仪表)` vs `C#资深软件专家(半导体/芯片)`
   - 输出文件（`*_fused.csv`）：
     - `nodes_position_fused.csv`: 融合后岗位节点（含层级、晋升路径）
     - `nodes_skill_fused.csv`: 融合后技能节点
     - `nodes_city_fused.csv`: 城市节点
     - `nodes_company_fused.csv`: 公司节点
     - `rel_pos_skill_fused.csv`: 岗位-技能关系
     - `rel_pos_city_fused.csv`: 岗位-城市关系
     - `rel_pos_company_fused.csv`: 岗位-公司关系

## 数据字段

| 字段 | 说明 |
|------|------|
| 岗位名称 | 职位名称 |
| 公司名称 | 公司全称 |
| 薪资 | 薪资范围 |
| 工作地点 | 工作城市及区域 |
| 经验要求 | 工作经验要求 |
| 学历要求 | 学历要求 |
| 公司性质 | 公司类型（国企/民营等） |
| 公司规模 | 员工数量规模 |
| 公司行业 | 所属行业 |
| 职位福利 | 福利待遇 |
| 技能标签 | 所需技能（逗号分隔） |
| 详情页链接 | 职位详情页面URL |
| 关键词 | 搜索关键词 |

## 注意事项

- 请确保已安装 Edge 浏览器及对应版本的 WebDriver
- 爬虫会自动在关键词之间添加 15-25 秒延时
- 每页采集间隔 5-8 秒
- 仅保留有技能标签的职位数据

## 项目结构

```
SE-Project-Alpha/
├── src/
│   ├── knowledge_acquisition/         # 知识获取层
│   │   ├── zhaopin_stable.py         # 智联招聘爬虫主程序
│   │   └── zhaopin_clean.py          # 数据清洗脚本
│   └── knowledge_extraction/          # 知识处理层
│       ├── zhaopin_extract.py        # 知识抽取：节点与关系CSV生成
│       └── zhaopin_fusion.py          # 知识融合清洗：同义词、层级、路径
├── data_original/                     # 原始数据输出目录
├── data/                              # 清洗后与抽取结果目录
└── README.md                          # 项目说明文档
```

## 知识融合清洗说明

知识融合清洗基于 `nodes_position.csv`、`nodes_skill.csv`、`rel_pos_skill.csv`，对数据进行深度融合处理：

### 1. 同义词合并
内置技能同义词映射表，将不同写法的技能名称统一为规范名称：
- `前端开发` = `web前端` = `Web前端` = `前端`
- `Java` = `java` = `JAVA` = `Java开发`
- `Python` = `python` = `Python开发`
- 详见脚本中的 `SKILL_SYNONYMS` 列表

### 2. 重复岗位剔除
通过「岗位名称 + 公司名称 + 城市」组合键进行去重，避免重复数据进入知识图谱。

### 3. 无效技能过滤
过滤以下类型的无效技能：
- 经验要求（如"3-5年"、"经验不限"）
- 学历要求（如"本科"、"大专"）
- 薪资福利（如"面议"、"五险一金"）
- 无意义词汇（如"相关"、"优先"、"熟悉"）

### 4. 层级结构标准化
为每个岗位标注层级信息：

| 层级编号 | 层级名称 | 示例 |
|----------|----------|------|
| 0 | 应届 | 应届生、实习生 |
| 1 | 初级 | 初级Java开发工程师 |
| 2 | 中级 | Java开发工程师 |
| 3 | 高级 | 高级Java开发工程师 |
| 4 | 资深 | 资深Java开发工程师 |
| 5 | 管理/专家 | 技术经理、架构师、总监 |

### 5. 歧义岗位区分
为同名但不同行业的岗位添加行业标注：
- `中级前端开发工程师[软件/IT服务]`
- `中级前端开发工程师[通信运营商]`

### 6. 职业晋升路径
根据预定义的晋升规则，自动生成岗位间的 `CAN_TRANSFER_TO` 关系：

| 基础岗位 | 晋升路径 |
|----------|----------|
| Java开发工程师 | 初级 → 中级 → 高级 → 资深 → 技术经理 |
| Python开发工程师 | 初级 → 中级 → 高级 → 资深 → 技术经理 |
| 前端开发工程师 | 初级 → 中级 → 高级 → 资深 → 前端技术经理 |
| 软件测试工程师 | 初级 → 中级 → 高级 → 资深 → 测试经理 |
| 算法工程师 | 初级 → 中级 → 高级 → 资深 → 算法专家 |

### 知识抽取产物说明

本项目第3步输出的 CSV 文件采用 Neo4j Admin Import 格式表头，可直接导入图数据库：

| 文件名 | 抽取类型 | 说明 | 核心字段 |
| :--- | :--- | :--- | :--- |
| `nodes_position.csv` | 实体/属性 | 岗位主表 | `id:ID`, `name_cn:label`, 薪资, 经验等属性 |
| `nodes_skill.csv` | 实体 | 技能标签全量表 | `id:ID` (技能名) |
| `nodes_city.csv` | 实体 | 城市全量表 | `id:ID` (城市名) |
| `nodes_company.csv` | 实体 | 公司全量表 | `id:ID` (公司名) |
| `rel_pos_skill.csv` | 关系 | 岗位需要的技能 | `:START_ID`(岗位), `:END_ID`(技能) |
| `rel_pos_city.csv` | 关系 | 岗位所属城市 | `:START_ID`(岗位), `:END_ID`(城市) |
| `rel_pos_company.csv` | 关系 | 岗位所属公司 | `:START_ID`(岗位), `:END_ID`(公司) |
