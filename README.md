# SE-Project-Alpha

## 项目简介

本项目是一个基于 Selenium 的智联招聘职位信息爬虫，用于批量采集多个技术关键词的职位数据。

## 功能特点

- 支持多关键词批量采集
- 自动过滤无技能标签的职位
- 支持知识抽取（岗位实体、技能实体、岗位-技能关系）
- 智能翻页策略（点击按钮 + URL构造）
- 随机延时，避免被封锁
- 数据输出为 CSV 格式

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

3. **输出结果**：
   - 数据保存到 `data_original/` 文件夹
   - 文件格式：`zhaopin_positions_{keyword}.csv`

4. **运行清洗**（合并、去重、薪资标准化等）：
   ```bash
   python src/knowledge_acquisition/zhaopin_clean.py
   ```
   - 输出文件：`data/zhaopin_cleaned.csv`

5. **运行知识抽取**（第3步：实体抽取 + 属性抽取 + 关系抽取）：
   ```bash
   python src/knowledge_extraction/zhaopin_extract.py
   ```
   - 输出文件：
     - `data/nodes_position.csv`：岗位节点（Position）+ 属性
     - `data/nodes_skill.csv`：技能节点（Skill）
     - `data/rel_pos_skill.csv`：岗位-技能关系（Position)-[:REQUIRE]->(Skill)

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
│   └── knowledge_acquisition/
│       └── zhaopin_stable.py    # 智联招聘爬虫主程序
│   └── knowledge_extraction/
│       └── zhaopin_extract.py   # 知识抽取：节点与关系CSV生成
├── data_original/                # 原始数据输出目录
├── data/                         # 清洗后与抽取结果目录
└── README.md                     # 项目说明文档
```

## 知识抽取产物说明

知识抽取基于 `data/zhaopin_cleaned.csv` 的字段（岗位名称、薪资、地点、经验、学历、公司信息、技能标签、详情页链接），输出三类图谱导入文件：

1. **实体抽取**
   - `data/nodes_position.csv`：岗位实体（Position）
   - `data/nodes_skill.csv`：技能实体（Skill）

2. **属性抽取**
   - 位于 `data/nodes_position.csv` 的列中，例如：
     - `salary_text/salary_min/salary_max/salary_months`（薪资）
     - `city/city_display`（城市与展示文本）
     - `working_exp/edu_level`（经验/学历）
     - `company_*`（公司信息）

3. **关系抽取**
   - `data/rel_pos_skill.csv`：岗位-技能关系（REQUIRE）
     - `:START_ID` 对应岗位 `id:ID`
     - `:END_ID` 对应技能 `id:ID`
