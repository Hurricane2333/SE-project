# SE-Project-Alpha

## 项目简介

本项目是一个基于智联招聘数据的知识图谱系统，包含数据采集、知识抽取、图数据库存储、前后端可视化展示及职位推荐等功能。

## 功能特点

### 数据采集与知识图谱构建
- 支持多关键词批量采集（C#、C++、Java、JavaScript、HTML5、Python等）
- 自动过滤无技能标签的职位
- 智能翻页策略（点击按钮 + URL构造）
- 随机延时，避免被封锁
- **知识抽取**：岗位实体、技能实体、城市实体、公司实体及各类关系
- **知识融合清洗**：同义词合并、无效技能过滤、重复岗位剔除、层级标准化、歧义区分、职业晋升路径生成
- 数据输出为 CSV 格式（UTF-8-BOM编码，兼容Excel）

### 后端服务
- Spring Boot + Spring Data Neo4j 构建 REST API
- 支持岗位、技能、城市、公司的 CRUD 操作
- **职位推荐**：基于 Jaccard 相似度算法，匹配用户技能与岗位要求
- **职业路径**：查看岗位的晋升关系
- 忽略大小写搜索，支持多条件筛选

### 前端展示
- Vue 3 + Element Plus 构建单页应用
- **职位推荐**：输入技能、城市、薪资，获取匹配的职位列表
- **职业路径**：可视化展示岗位晋升关系
- 展示已匹配技能和还需学习技能

## 技术栈

- **数据采集**：Python 3.x, Selenium, pandas
- **图数据库**：Neo4j
- **后端**：Java 17+, Spring Boot 3.x, Spring Data Neo4j
- **前端**：Vue 3, Element Plus, Vite

## 安装依赖

### 数据采集依赖
```bash
pip install selenium pandas
```

### 后端依赖
需要安装 Java 17+ 和 Maven
```bash
cd backend
mvn clean install
```

### 前端依赖
需要安装 Node.js 16+
```bash
cd frontend
npm install
```

## 快速开始

### 1. 启动 Neo4j 并导入数据

```powershell
python neo4j_one_click_import.py
```

### 2. 启动后端服务

```bash
cd backend
mvn spring-boot:run
```

后端服务将在 http://localhost:8080 启动

### 3. 启动前端服务

```bash
cd frontend
npm run dev
```

前端将在 http://localhost:5173 启动

## 使用说明

1. **配置参数**（在 `src/knowledge_acquisition/zhaopin_stable.py` 中）：
   - `KEYWORDS`: 要采集的关键词列表
   - `MAX_PAGES`: 每个关键词最多采集的页数

2. **运行爬虫**：
   ```bash
   python src/knowledge_acquisition/zhaopin_stable.py
   ```
   - 数据保存到 `src/knowledge_acquisition/data_original/` 文件夹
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
   - 输出文件（`data/data_extracted/` 目录下）：
     - `nodes_position.csv`: 岗位实体
     - `nodes_skill.csv`: 技能实体
     - `nodes_city.csv`: 城市实体
     - `nodes_company.csv`: 公司实体
     - `rel_pos_skill.csv`: 岗位-技能关系 (REQUIRES_SKILL)
     - `rel_pos_city.csv`: 岗位-城市关系 (IN_CITY)
     - `rel_pos_company.csv`: 岗位-公司关系 (POSTED_BY)

5. **知识融合清洗**（同义词合并 + 层级标准化 + 歧义区分 + 晋升路径）：
   ```bash
   python src/knowledge_extraction/zhaopin_fusion.py
   ```
   - 功能说明：
     - **同义词合并**：`前端开发`/`web前端` → `前端开发工程师`；`Vue`/`VUE`/`vue` → `Vue`
     - **剔除重复岗位**：按 `id:ID` 去重，保留第一条记录
     - **剔除无效技能**：过滤"经验"、"熟悉"、"年以上"等无意义词
     - **层级标准化**：识别 `intern`/`junior`/`assistant`/`mid`/`mid_senior`/`senior`/`lead`/`supervisor`/`expert` 等层级
     - **晋升路径生成**：为每个岗位计算下一、下两级晋升目标
     - **同名歧义区分**：为同名岗位添加行业标注，如 `Java开发工程师(软件/IT服务)`
   - 输出文件（`data/fusion/` 目录下）：
     - 实体表：`nodes_position.csv`（新增 `level`、`base_position`、`promotion_path` 字段）、`nodes_skill.csv`、`nodes_city.csv`、`nodes_company.csv`
     - 关系表：`rel_pos_skill.csv`、`rel_pos_city.csv`、`rel_pos_company.csv`

6. **生成岗位晋升关系**：
   ```bash
   python src/knowledge_extraction/zhaopin_position_relation.py
   ```
   - 功能：基于岗位层级信息，生成岗位间的晋升关系
   - 输出文件：`data/fusion/rel_pos_promotion.csv`

## Neo4j（Docker）启动与一键导入

本项目推荐使用 Docker 方式启动 Neo4j（无需 Neo4j Desktop），并使用脚本一键导入 `data/fusion/` 下的 4 个实体表 + 4 个关系表。

### 1. 使用脚本一键导入

**直接运行脚本即可完成所有操作**，无需手动执行多个步骤：

```powershell
cd C:\Users\15073\Desktop\se-project
python .\neo4j_one_click_import.py
```

启动后访问 Neo4j Browser：
- http://localhost:7474
- 用户名：`neo4j`
- 密码：`11111111`（默认）

**脚本会自动执行以下步骤**：

1. **复制数据文件**：将 `data/fusion/` 下的所有 CSV 文件复制到 `neo4j-import/` 目录
2. **重建 Docker 容器**：如果容器已存在，先停止并删除，然后创建新容器
3. **等待 Neo4j 启动**：自动检测 Neo4j 服务是否就绪
4. **导入数据**：创建约束/索引并导入所有实体和关系

**执行示例输出**：

```
============================================================
 Neo4j 一键导入脚本 - 完整流程模式
============================================================
正在复制文件从 '.../data/fusion' 到 '.../neo4j-import'...
  复制: nodes_city.csv
  复制: nodes_company.csv
  ...
完成！共复制 8 个文件
容器 'neo4j-se' 已存在，正在停止并删除...
容器 'neo4j-se' 已删除。
创建并启动 Neo4j 容器 'neo4j-se'...
容器 'neo4j-se' 创建并启动成功！
等待 Neo4j 服务启动...
等待中... (0s)
等待中... (5s)
等待中... (10s)
Neo4j 服务启动成功！
============================================================
开始导入数据...
============================================================
Imported. Position count: 4268
```

**脚本完整参数说明**：

| 参数 | 说明 |
|------|------|
| `--docker-start` | 仅启动 Neo4j Docker 容器（已存在则先删除重建） |
| `--docker-stop` | 仅停止 Neo4j Docker 容器 |
| `--docker-restart` | 仅重启 Neo4j Docker 容器 |
| `--docker-status` | 查看容器运行状态 |
| `--constraints-only` | 只创建约束/索引，不导入数据 |
| `--import-only` | 只导入数据，不创建约束/索引 |
| `--skip-docker` | 跳过 Docker 操作（假设 Neo4j 已运行） |
| `--password <pwd>` | 指定 Neo4j 密码（默认：11111111） |
| `--uri <url>` | 指定 Neo4j HTTP 地址（默认：http://localhost:7474） |

**其他常用操作示例**：

```powershell
# 仅启动容器（不导入数据）
python .\neo4j_one_click_import.py --docker-start

# 仅停止容器
python .\neo4j_one_click_import.py --docker-stop

# 查看容器状态
python .\neo4j_one_click_import.py --docker-status

# 跳过 Docker 操作，仅导入数据（假设 Neo4j 已运行）
python .\neo4j_one_click_import.py --skip-docker

# 指定自定义密码
python .\neo4j_one_click_import.py --password mypassword
```

### 2. 常用查询

导入后用于检查数据、抽查关系、统计 Top 技能/城市/公司、查看晋升关系等查询，见 [import.md](import.md)。

## 后端 API 文档

### 职位推荐
```
GET /api/positions/recommend?skills=Java&skills=Python&city=北京&minSalary=10&page=1&size=10
```

**参数：**
- `skills`: 用户技能列表（必填）
- `city`: 城市（可选）
- `minSalary`: 最低薪资（可选）
- `page`: 页码（默认 1）
- `size`: 每页数量（默认 10）

**返回：**
```json
{
  "data": [
    {
      "position": { ... },
      "matchScore": 0.85,
      "matchedSkills": ["Java", "Python"],
      "missingSkills": ["Spring Boot"]
    }
  ],
  "total": 100
}
```

### 职业路径
```
GET /api/positions/career-path?positionId=xxx
```

### 其他接口
- `GET /api/positions/page`: 分页获取岗位
- `GET /api/skills`: 获取所有技能
- `GET /api/cities`: 获取所有城市
- `GET /api/companies`: 获取所有公司

## 前端功能

### 职位推荐
- 输入技能（支持多选和搜索）
- 选择城市（支持搜索）
- 输入最低薪资
- 查看匹配结果，包含匹配度、已匹配技能、还需学习技能
- 点击"查看详情"跳转到职位详情页

### 职业路径
- 选择岗位
- 查看该岗位的晋升路径

## 数据字段

| 字段 | 说明 |
|------|------|
| 岗位名称 | 职位名称 |
| 公司名称 | 公司全称 |
| 薪资 | 薪资范围（格式：`12-20 *12`） |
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
├── backend/                           # Spring Boot 后端
│   ├── src/main/java/com/example/kg/
│   │   ├── controller/               # REST API 控制器
│   │   ├── service/                  # 业务逻辑层
│   │   ├── repository/               # 数据访问层
│   │   ├── entity/                   # 实体类
│   │   └── dto/                      # 数据传输对象
│   └── pom.xml
├── frontend/                          # Vue 3 前端
│   ├── src/
│   │   ├── components/               # 组件
│   │   │   ├── JobRecommendation.vue  # 职位推荐
│   │   │   └── CareerPath.vue        # 职业路径
│   │   ├── App.vue
│   │   └── main.js
│   └── package.json
├── src/                               # 知识获取与处理
│   ├── knowledge_acquisition/         # 知识获取层
│   │   ├── data_original/             # 原始数据输出目录
│   │   ├── zhaopin_stable.py         # 智联招聘爬虫主程序
│   │   └── zhaopin_clean.py          # 数据清洗脚本
│   └── knowledge_extraction/          # 知识处理层
│       ├── zhaopin_extract.py        # 知识抽取
│       ├── zhaopin_fusion.py          # 知识融合清洗
│       └── zhaopin_position_relation.py   # 岗位晋升关系生成
├── data/                              # 数据目录
│   ├── data_extracted/                # 知识抽取输出
│   └── fusion/                        # 知识融合清洗输出
├── neo4j_one_click_import.py          # Neo4j 一键导入脚本
└── README.md
```

## 知识融合清洗说明

知识融合清洗基于 `data/data_extracted/` 目录下的文件，对数据进行深度融合处理：

### 1. 同义词合并

内置技能同义词映射表（共 96 条映射规则），将不同写法的技能名称统一为规范名称：

| 类别 | 映射示例 |
|------|----------|
| 前端 | `web前端` → `前端开发`, `H5` → `HTML5`, `VUE` → `Vue` |
| 后端 | `Java开发工程师` → `Java`, `C++开发` → `C++` |
| 框架 | `SpringBoot` → `Spring Boot`, `Django` → `Django` |
| 数据库 | `SqlServer` → `SQL Server`, `mysql` → `MySQL` |
| 工具 | `K8S` → `Kubernetes`, `JS` → `Javascript` |

详见脚本中的 `SKILL_SYNONYMS` 字典。

### 2. 重复岗位剔除

通过 `id:ID` 字段进行去重，保留第一条记录。同时自动清理关联关系表中失效的记录，确保数据一致性。

### 3. 无效技能过滤

过滤以下类型的无效/低价值技能词（共 45+ 个）：

| 类别 | 示例 |
|------|------|
| 通用形容词 | 经验、熟悉、了解、掌握、精通、优先 |
| 学历要求 | 大专、本科、硕士、博士 |
| 薪资福利 | 面议、待遇、薪资 |
| 团队能力 | 团队协作、沟通能力、学习能力 |
| 其他 | IT、互联网、全栈开发 |

详见脚本中的 `INVALID_SKILLS` 集合。

### 4. 层级结构标准化

为每个岗位标注层级信息，层级顺序如下：

| 层级代码 | 层级名称 | 匹配前缀 | 说明 |
|----------|----------|----------|------|
| intern | 实习/应届生 | 实习、应届 | 初级入门 |
| junior | 初级 | 初级 | 初级工程师 |
| assistant | 助理 | 助理 | 助理岗位 |
| mid | 中级 | （默认） | 中级工程师 |
| mid_senior | 中高级 | 中高级 | 中高级工程师 |
| senior | 高级 | 高级、资深 | 高级工程师 |
| lead | 负责人 | Lead、leader | 技术负责人 |
| supervisor | 主管 | 主管 | 主管 |
| expert | 专家 | 专家 | 专家 |

### 5. 歧义岗位区分

为同名但不同行业的岗位添加行业标注，例如：
- `Java开发工程师(软件/IT服务)`
- `Java开发工程师(工业自动化/机器人)`

### 6. 职业晋升路径

根据预定义的层级顺序，自动为每个岗位计算晋升路径（下一、下两级）：

| 当前层级 | 晋升路径 |
|----------|----------|
| intern | junior → assistant |
| junior | assistant → mid |
| assistant | mid → mid_senior |
| mid | mid_senior → senior |
| mid_senior | senior → lead |
| senior | lead → supervisor |
| lead | supervisor → expert |
| supervisor | expert |
| expert | （无） |

### 7. 岗位晋升关系（可选）

运行 `zhaopin_position_relation.py` 可生成岗位间的晋升关系表 `rel_pos_promotion.csv`，包含以下字段：

| 字段 | 说明 |
|------|------|
| :START_ID | 起始岗位ID（较低层级） |
| :END_ID | 目标岗位ID（较高层级） |
| :TYPE | 关系类型，固定为 `PROMOTES_TO` |
| promotion_level | 晋升层级描述（如 `mid-> senior`） |

## 知识图谱数据格式

本项目输出的 CSV 文件采用 Neo4j Admin Import 格式，可直接导入图数据库：

### 实体表

| 文件名 | 实体类型 | 核心字段 |
| :--- | :--- | :--- |
| `nodes_position.csv` | Position | `id:ID`, `name_cn:label`, `level`, `base_position`, `promotion_path`, 薪资、经验、学历等属性 |
| `nodes_skill.csv` | Skill | `id:ID`（技能名称） |
| `nodes_city.csv` | City | `id:ID`（城市名称） |
| `nodes_company.csv` | Company | `id:ID`（公司名称） |

### 关系表

| 文件名 | 关系类型 | 说明 | 核心字段 |
| :--- | :--- | :--- | :--- |
| `rel_pos_skill.csv` | REQUIRES_SKILL | 岗位需要的技能 | `:START_ID`(岗位), `:END_ID`(技能) |
| `rel_pos_city.csv` | IN_CITY | 岗位所在城市 | `:START_ID`(岗位), `:END_ID`(城市) |
| `rel_pos_company.csv` | POSTED_BY | 岗位所属公司 | `:START_ID`(岗位), `:END_ID`(公司) |
| `rel_pos_promotion.csv` | PROMOTES_TO | 岗位晋升关系 | `:START_ID`(岗位), `:END_ID`(岗位), `promotion_level` |

## 知识图谱模式

```
(Position)-[:REQUIRES_SKILL]->(Skill)
(Position)-[:IN_CITY]->(City)
(Position)-[:POSTED_BY]->(Company)
(Position)-[:PROMOTES_TO]->(Position)
```
