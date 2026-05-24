import pandas as pd
import re
import os

# ==================== 配置 ====================
INPUT_FILE = "../../data/zhaopin_cleaned.csv"
OUTPUT_DIR = "../../data/data"

# ==================== 1. 同义词映射 ====================
# 技能同义词映射（被映射到标准技能）
SKILL_SYNONYMS = {
    # 前端相关
    "前端开发": "前端开发",
    "web前端": "前端开发",
    "Web前端": "前端开发",
    "前端": "前端开发",
    "H5": "HTML5",
    "html5": "HTML5",
    "Html5": "HTML5",
    "VUE": "Vue",
    "vue": "Vue",
    "Vue.js": "Vue",
    "REACT": "React",
    "react": "React",
    "React.js": "React",
    "ANGULAR": "Angular",
    "AngularJS": "Angular",
    
    # 后端相关
    "后端开发": "后端开发",
    "后端": "后端开发",
    "Java开发": "Java",
    "Java开发工程师": "Java",
    "C++开发": "C++",
    "C++开发工程师": "C++",
    "C#开发": "C#",
    "C#开发工程师": "C#",
    "Python开发": "Python",
    "Python开发工程师": "Python",
    
    # .NET相关
    ".NET": ".NET",
    ".net": ".NET",
    ".NET Core": ".NET Core",
    ".NET CORE": ".NET Core",
    "dotnet": ".NET",
    "ASP.NET": "ASP.NET",
    "asp.net": "ASP.NET",
    ".NET Framework": ".NET Framework",
    
    # 数据库相关
    "MySQL": "MySQL",
    "mysql": "MySQL",
    "MYSQL": "MySQL",
    "SqlServer": "SQL Server",
    "SQLSERVER": "SQL Server",
    "sqlserver": "SQL Server",
    "Oracle": "Oracle",
    "oracle": "Oracle",
    "Redis": "Redis",
    "redis": "Redis",
    "MongoDB": "MongoDB",
    "mongodb": "MongoDB",
    
    # 框架相关
    "Spring": "Spring",
    "SPRING": "Spring",
    "SpringBoot": "Spring Boot",
    "Spring boot": "Spring Boot",
    "Django": "Django",
    "django": "Django",
    "Flask": "Flask",
    "flask": "Flask",
    "SpringCloud": "Spring Cloud",
    "springcloud": "Spring Cloud",
    
    # 工具/其他
    "Git": "Git",
    "git": "Git",
    "Docker": "Docker",
    "docker": "Docker",
    "K8S": "Kubernetes",
    "kubernetes": "Kubernetes",
    "Linux": "Linux",
    "linux": "Linux",
    "Vuejs": "Vue",
    "JS": "Javascript",
    "js": "Javascript",
    "Javascript": "Javascript",
    "javascript": "Javascript",
    "CSS3": "CSS",
    "css3": "CSS",
    "HTML": "HTML5",
    "html": "HTML5",
    "Jquery": "jQuery",
    "jquery": "jQuery",
    "JQUERY": "jQuery",
    "Ajax": "Ajax",
    "ajax": "Ajax",
    "WebService": "Web Service",
    "webservice": "Web Service",
    "RESTful": "RESTful",
    "restful": "RESTful",
    "REST": "RESTful",
    "上位机": "上位机开发",
    "上位机开发": "上位机开发",
}

# 岗位名称同义词映射
POSITION_SYNONYMS = {
    "前端开发工程师": "前端开发工程师",
    "web前端开发工程师": "前端开发工程师",
    "Web前端开发工程师": "前端开发工程师",
    "前端开发": "前端开发工程师",
    "web前端": "前端开发工程师",
    "Java开发工程师": "Java开发工程师",
    "Java工程师": "Java开发工程师",
    "Java高级开发工程师": "Java高级开发工程师",
    "C++开发工程师": "C++开发工程师",
    "C++工程师": "C++开发工程师",
    "C++高级开发工程师": "C++高级开发工程师",
    "C#开发工程师": "C#开发工程师",
    "C#工程师": "C#开发工程师",
    "C#高级开发工程师": "C#高级开发工程师",
    "Python开发工程师": "Python开发工程师",
    "Python工程师": "Python开发工程师",
    "Python高级开发工程师": "Python高级开发工程师",
    "软件工程师": "软件工程师",
    "软件开发工程师": "软件工程师",
    "高级软件工程师": "高级软件工程师",
    "资深软件工程师": "资深软件工程师",
}

# ==================== 2. 无效/低价值技能词 ====================
INVALID_SKILLS = {
    # 通用无意义词
    "经验", "工作", "负责", "熟悉", "了解", "掌握", "精通",
    "优先", "择优", "合适", "即可", "优秀", "良好", "较差",
    "年以上", "年以下", "以下", "以上", "左右", "若干",
    "计算机相关", "相关专业", "专业背景", "行业经验",
    "团队协作", "沟通能力", "表达能力", "学习能力", "逻辑思维",
    "项目经验", "实践经验", "工作经验", "工作经历",
    "以上学历", "学历要求", "大专", "本科", "硕士", "博士",
    "面议", "待遇", "薪资", "工资", "薪酬",
    "招聘", "岗位", "职位", "用工",
    "男女不限", "年龄", "性别",
    "IT软件", "IT", "互联网",
    "全栈开发", "全栈",
    "软件开发", "程序开发",
    "C#开发经验",  # 包含经验字样
}

# ==================== 3. 层级前缀定义 ====================
LEVEL_PREFIXES = {
    "高级": "senior",
    "资深": "senior", 
    "专家": "expert",
    "主管": "supervisor",
    "Lead": "lead",
    "leader": "lead",
    "初级": "junior",
    "助理": "assistant",
    "实习": "intern",
    "应届": "intern",
    "中高级": "mid_senior",
    "中级": "mid",
}

# 级别顺序（用于晋升路径）
LEVEL_ORDER = ["intern", "junior", "assistant", "mid", "mid_senior", "senior", "lead", "supervisor", "expert"]

# ==================== 4. 辅助函数 ====================
def normalize_skill(skill):
    """标准化技能名称"""
    if pd.isna(skill):
        return None
    skill = str(skill).strip()
    if not skill:
        return None
    # 去除技能中的括号内容（如 "C++（QT）" -> "C++"）
    skill = re.sub(r'[（(].*?[）)]', '', skill).strip()
    return SKILL_SYNONYMS.get(skill, skill)

def is_valid_skill(skill):
    """判断技能是否有效"""
    if pd.isna(skill) or not skill:
        return False
    skill = str(skill).strip()
    # 太短或太长的跳过
    if len(skill) < 2 or len(skill) > 50:
        return False
    # 包含经验/年等无意义词
    for invalid in INVALID_SKILLS:
        if invalid in skill:
            return False
    # 全是数字或符号
    if re.match(r'^[\d\.\-\+\*\/]+$', skill):
        return False
    return True

def normalize_position_name(name):
    """标准化岗位名称"""
    if pd.isna(name):
        return None
    name = str(name).strip()
    if not name:
        return None
    # 去除括号内容
    name = re.sub(r'[（(].*?[）)]', '', name).strip()
    # 去除结尾的特殊字符
    name = re.sub(r'[/\\\-–—]+.*$', '', name).strip()
    return POSITION_SYNONYMS.get(name, name)

def extract_level(position_name):
    """从岗位名称中提取层级"""
    if pd.isna(position_name):
        return "mid"
    position_name = str(position_name)
    for prefix, level in LEVEL_PREFIXES.items():
        if prefix in position_name:
            return level
    # 默认中级
    return "mid"

def extract_base_position(position_name):
    """提取基础岗位（去掉层级前缀）"""
    if pd.isna(position_name):
        return None
    position_name = str(position_name)
    for prefix in LEVEL_PREFIXES.keys():
        position_name = position_name.replace(prefix, "")
    return position_name.strip()

def get_promotion_path(level):
    """获取晋升路径"""
    if level not in LEVEL_ORDER:
        return []
    idx = LEVEL_ORDER.index(level)
    # 返回下一级和下两级
    path = []
    if idx + 1 < len(LEVEL_ORDER):
        path.append(LEVEL_ORDER[idx + 1])
    if idx + 2 < len(LEVEL_ORDER):
        path.append(LEVEL_ORDER[idx + 2])
    return path

def generate_position_id(normalized_name, company, city, industry):
    """生成岗位唯一ID"""
    key = f"{normalized_name}|{company}|{city}|{industry}"
    return f"ZP_{abs(hash(key)) % (10**15):015d}"

# ==================== 5. 知识融合主流程 ====================
def load_data():
    """加载数据"""
    input_path = os.path.join(os.path.dirname(__file__), INPUT_FILE)
    df = pd.read_csv(input_path, encoding='utf-8-sig')
    print(f"加载数据: {len(df)} 条记录")
    return df

def merge_synonyms(df):
    """同义词合并"""
    print("\n1. 同义词合并...")
    
    # 标准化技能标签
    def process_skills(skill_str):
        if pd.isna(skill_str):
            return []
        skills = str(skill_str).replace('，', ',').replace('、', ',').split(',')
        normalized = []
        for s in skills:
            s = s.strip()
            norm = normalize_skill(s)
            if norm and is_valid_skill(norm):
                normalized.append(norm)
        # 去重保持顺序
        seen = set()
        result = []
        for s in normalized:
            if s not in seen:
                seen.add(s)
                result.append(s)
        return result
    
    df['技能标签_标准化'] = df['技能标签'].apply(process_skills)
    df['技能标签_合并'] = df['技能标签_标准化'].apply(lambda x: ', '.join(x) if x else '')
    
    # 统计合并情况
    skill_count_before = df['技能标签'].fillna('').apply(lambda x: len(str(x).split(',')))
    skill_count_after = df['技能标签_标准化'].apply(len)
    print(f"   技能词合并: {skill_count_before.sum()} -> {skill_count_after.sum()}")
    
    # 标准化岗位名称
    df['岗位名称_标准化'] = df['岗位名称'].apply(normalize_position_name)
    
    # 统计岗位名称变化
    changed = df[df['岗位名称'] != df['岗位名称_标准化']]['岗位名称'].unique()
    print(f"   岗位名称标准化: 涉及 {len(changed)} 个不同名称")
    
    return df

def remove_duplicates(df):
    """剔除重复岗位"""
    print("\n2. 剔除重复岗位...")
    
    # 按标准化岗位名+公司+城市+行业去重，保留薪资最高的
    def parse_salary_min(s):
        if pd.isna(s) or s == '面议' or s == '':
            return 0
        match = re.search(r'(\d+(?:\.\d+)?)', str(s))
        return float(match.group(1)) if match else 0
    
    df['薪资_数值'] = df['薪资'].apply(parse_salary_min)
    
    # 标准化用于去重的关键字段
    df['去重键'] = (
        df['岗位名称_标准化'].fillna('') + '|' + 
        df['公司名称'].fillna('') + '|' + 
        df['工作地点'].fillna('') + '|' +
        df['公司行业'].fillna('')
    )
    
    # 按薪资降序排列，然后去重
    df_sorted = df.sort_values('薪资_数值', ascending=False)
    df_dedup = df_sorted.drop_duplicates(subset=['去重键'], keep='first')
    
    removed_count = len(df) - len(df_dedup)
    print(f"   移除重复岗位: {removed_count} 条")
    
    return df_dedup

def clean_invalid_skills(df):
    """剔除无效技能"""
    print("\n3. 剔除无效技能...")
    
    def filter_valid_skills(skills_list):
        return [s for s in skills_list if is_valid_skill(s)]
    
    df['技能标签_清洗后'] = df['技能标签_标准化'].apply(filter_valid_skills)
    df['技能标签_最终'] = df['技能标签_清洗后'].apply(lambda x: ', '.join(x) if x else '')
    
    # 统计清洗掉的技能
    before_count = df['技能标签_标准化'].apply(len).sum()
    after_count = df['技能标签_清洗后'].apply(len).sum()
    removed = before_count - after_count
    print(f"   移除无效技能词: {removed} 个")
    
    return df

def build_hierarchy(df):
    """构建层级结构，梳理晋升路径"""
    print("\n4. 层级结构与晋升路径...")
    
    # 为每个岗位添加层级信息
    df['岗位层级'] = df['岗位名称_标准化'].apply(extract_level)
    df['基础岗位'] = df['岗位名称_标准化'].apply(extract_base_position)
    
    # 按基础岗位分组，统计不同层级的岗位
    base_positions = df['基础岗位'].dropna().unique()
    print(f"   识别基础岗位类型: {len(base_positions)} 种")
    
    # 构建晋升路径映射
    promotion_map = {}
    for level in LEVEL_ORDER:
        promotion_map[level] = get_promotion_path(level)
    
    # 为每个基础岗位生成晋升路径
    def get_level_promotion(level):
        return promotion_map.get(level, [])
    
    df['晋升路径'] = df['岗位层级'].apply(lambda x: ' -> '.join(get_level_promotion(x)) if get_level_promotion(x) else '')
    
    return df

def resolve_ambiguity(df):
    """解决同名歧义（区分同名不同行业岗位）"""
    print("\n5. 同名歧义解决...")
    
    # 找出同名岗位（相同标准化名称）
    position_counts = df['岗位名称_标准化'].value_counts()
    ambiguous_positions = position_counts[position_counts > 1].index.tolist()
    
    # 为同名岗位添加区分信息
    def disambiguate(row):
        pos_name = row['岗位名称_标准化']
        if pos_name in ambiguous_positions:
            industry = row.get('公司行业', '')
            city = row.get('工作地点', '')
            # 行业+城市作为区分
            if pd.notna(industry) and industry:
                return f"{pos_name}({industry}"
            elif pd.notna(city) and city:
                city_part = city.split('·')[0] if '·' in city else city
                return f"{pos_name}({city_part})"
        return pos_name
    
    df['岗位名称_消歧'] = df.apply(disambiguate, axis=1)
    
    # 统计消歧情况
    disambiguated_count = len(df[df['岗位名称_标准化'] != df['岗位名称_消歧']])
    print(f"   消歧处理岗位: {disambiguated_count} 条")
    
    return df

def generate_kg_nodes(df):
    """生成知识图谱节点"""
    print("\n6. 生成知识图谱节点...")
    
    # 岗位节点
    positions = df[['岗位名称_消歧', '公司名称', '薪资', '工作地点', 
                     '经验要求', '学历要求', '公司性质', '公司规模', 
                     '公司行业', '技能标签_最终', '岗位层级', '基础岗位', '晋升路径']].copy()
    positions.columns = ['name_cn', 'company_name', 'salary_text', 'city', 
                         'working_exp', 'edu_level', 'company_type', 
                         'company_scale', 'company_industry', 'skills', 
                         'level', 'base_position', 'promotion_path']
    positions['id'] = positions.apply(
        lambda r: generate_position_id(r['name_cn'], r['company_name'], r['city'], r['company_industry']), 
        axis=1
    )
    
    # 提取所有技能作为节点
    all_skills = set()
    for skills_str in df['技能标签_清洗后']:
        all_skills.update(skills_str)
    
    skills_df = pd.DataFrame({'id:ID': list(all_skills)})
    skills_df[':LABEL'] = 'Skill'
    
    # 提取所有城市作为节点
    all_cities = df['工作地点'].dropna().apply(lambda x: x.split('·')[0] if '·' in x else x).unique()
    cities_df = pd.DataFrame({'id:ID': list(all_cities)})
    cities_df[':LABEL'] = 'City'
    
    # 提取所有公司作为节点
    all_companies = df['公司名称'].dropna().unique()
    companies_df = pd.DataFrame({'id:ID': list(all_companies)})
    companies_df[':LABEL'] = 'Company'
    
    print(f"   岗位节点: {len(positions)}")
    print(f"   技能节点: {len(skills_df)}")
    print(f"   城市节点: {len(cities_df)}")
    print(f"   公司节点: {len(companies_df)}")
    
    return positions, skills_df, cities_df, companies_df

def generate_kg_relations(df, positions):
    """生成知识图谱关系"""
    print("\n7. 生成知识图谱关系...")
    
    # 岗位-技能关系
    pos_skills = []
    for _, row in df.iterrows():
        pos_id = positions[positions['name_cn'] == row['岗位名称_消歧']].iloc[0]['id']
        for skill in row['技能标签_清洗后']:
            pos_skills.append({':START_ID': pos_id, ':END_ID': skill, ':TYPE': 'REQUIRES', 'source': 'zhaopin'})
    
    pos_skill_df = pd.DataFrame(pos_skills) if pos_skills else pd.DataFrame(columns=[':START_ID', ':END_ID', ':TYPE', 'source'])
    
    # 岗位-城市关系
    pos_cities = []
    for _, row in df.iterrows():
        pos_id = positions[positions['name_cn'] == row['岗位名称_消歧']].iloc[0]['id']
        city = row['工作地点'].split('·')[0] if '·' in str(row['工作地点']) else row['工作地点']
        pos_cities.append({':START_ID': pos_id, ':END_ID': city, ':TYPE': 'LOCATED_IN', 'source': 'zhaopin'})
    
    pos_city_df = pd.DataFrame(pos_cities)
    
    # 岗位-公司关系
    pos_companies = []
    for _, row in df.iterrows():
        pos_id = positions[positions['name_cn'] == row['岗位名称_消歧']].iloc[0]['id']
        pos_companies.append({':START_ID': pos_id, ':END_ID': row['公司名称'], ':TYPE': 'OFFERED_BY', 'source': 'zhaopin'})
    
    pos_company_df = pd.DataFrame(pos_companies)
    
    print(f"   岗位-技能关系: {len(pos_skill_df)}")
    print(f"   岗位-城市关系: {len(pos_city_df)}")
    print(f"   岗位-公司关系: {len(pos_company_df)}")
    
    return pos_skill_df, pos_city_df, pos_company_df

def save_outputs(positions, skills_df, cities_df, companies_df, 
                 pos_skill_df, pos_city_df, pos_company_df):
    """保存输出文件"""
    output_dir = os.path.join(os.path.dirname(__file__), OUTPUT_DIR)
    os.makedirs(output_dir, exist_ok=True)
    
    # 保存节点
    positions.to_csv(f"{output_dir}/nodes_position_fused.csv", index=False, encoding='utf-8-sig')
    skills_df.to_csv(f"{output_dir}/nodes_skill_fused.csv", index=False, encoding='utf-8-sig')
    cities_df.to_csv(f"{output_dir}/nodes_city_fused.csv", index=False, encoding='utf-8-sig')
    companies_df.to_csv(f"{output_dir}/nodes_company_fused.csv", index=False, encoding='utf-8-sig')
    
    # 保存关系
    pos_skill_df.to_csv(f"{output_dir}/rel_pos_skill_fused.csv", index=False, encoding='utf-8-sig')
    pos_city_df.to_csv(f"{output_dir}/rel_pos_city_fused.csv", index=False, encoding='utf-8-sig')
    pos_company_df.to_csv(f"{output_dir}/rel_pos_company_fused.csv", index=False, encoding='utf-8-sig')
    
    print(f"\n输出文件已保存到: {output_dir}")

# ==================== 主流程 ====================
def main():
    print("=" * 50)
    print("知识融合清洗流程启动")
    print("=" * 50)
    
    # 1. 加载数据
    df = load_data()
    
    # 2. 同义词合并
    df = merge_synonyms(df)
    
    # 3. 剔除重复岗位
    df = remove_duplicates(df)
    
    # 4. 剔除无效技能
    df = clean_invalid_skills(df)
    
    # 5. 层级结构与晋升路径
    df = build_hierarchy(df)
    
    # 6. 同名歧义解决
    df = resolve_ambiguity(df)
    
    # 7. 生成知识图谱节点
    positions, skills_df, cities_df, companies_df = generate_kg_nodes(df)
    
    # 8. 生成知识图谱关系
    pos_skill_df, pos_city_df, pos_company_df = generate_kg_relations(df, positions)
    
    # 9. 保存输出
    save_outputs(positions, skills_df, cities_df, companies_df, 
                 pos_skill_df, pos_city_df, pos_company_df)
    
    print("\n" + "=" * 50)
    print("知识融合清洗完成!")
    print("=" * 50)
    
    return df

if __name__ == "__main__":
    main()
