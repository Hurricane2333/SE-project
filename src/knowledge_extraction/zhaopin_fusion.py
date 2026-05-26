import pandas as pd
import re
import os

import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

# ==================== 配置 ====================
INPUT_DIR = "../../data/data_extracted"
OUTPUT_DIR = "../../data/fusion"

# ==================== 1. 同义词映射 ====================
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
    ".NET CORE开发": ".NET Core",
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
    "届应届生", "届毕业生", "应届生", "毕业生", "校招",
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

LEVEL_ORDER = ["intern", "junior", "assistant", "mid", "mid_senior", "senior", "lead", "supervisor", "expert"]

# ==================== 4. 辅助函数 ====================
def normalize_skill(skill):
    """标准化技能名称"""
    if pd.isna(skill):
        return None
    skill = str(skill).strip()
    if not skill:
        return None
    
    # 移除括号内容
    skill = re.sub(r'[（(].*?[）)]', '', skill).strip()
    
    # 处理重复字符（如 C#C# -> C#）
    skill = re.sub(r'([A-Za-z#\+]+)\1+', r'\1', skill)
    
    # 全角转半角（注意：全角加号是 '＋'，半角是 '+'）
    skill = skill.replace('＋', '+')
    
    # 处理 C＋＋ -> C++（全角转半角后可能变成 C++ 或 C+）
    # 检查并修复单加号问题
    skill = re.sub(r'C\+(?=[^+])', 'C++', skill)
    skill = re.sub(r'C\+\+\+', 'C++', skill)
    
    # 常见拼写错误纠正
    skill_fixes = {
        'DOCKE': 'Docker',
        'DOBBO': 'Dubbo',
        'BLUETOTH': 'BLUETOOTH',
        'Botstrap': 'Bootstrap',
        'CPCHECK': 'CPPCHECK',
        'CYPRES': 'CYPRESS',
        'CS3': 'CSS3',
        'c端': 'C端',
        'Bost': 'Boost',
    }
    if skill in skill_fixes:
        skill = skill_fixes[skill]
    
    # 处理包含错误拼写的组合词
    skill = skill.replace('BLUETOTH协议', 'BLUETOOTH协议')
    
    # 处理 CSS3/JAVASCRIPT 这类组合
    if 'CS3/JAVASCRIPT' in skill:
        skill = skill.replace('CS3/JAVASCRIPT', 'CSS3/JAVASCRIPT')
    
    # 处理 C+ 问题（单独的 C+ 或在组合中）
    skill = re.sub(r'\bC\+\b(?!\+)', 'C++', skill)
    skill = re.sub(r'C/C\+(?!\+)', 'C/C++', skill)
    
    # 先检查精确匹配
    if skill in SKILL_SYNONYMS:
        return SKILL_SYNONYMS[skill]
    
    # 检查大小写变体
    for key in SKILL_SYNONYMS:
        if key.lower() == skill.lower():
            return SKILL_SYNONYMS[key]
    
    # 移除常见后缀（开发、工程师等）
    skill = re.sub(r'(开发|工程师|编程|设计|技术)$', '', skill).strip()
    
    # 再次检查
    if skill in SKILL_SYNONYMS:
        return SKILL_SYNONYMS[skill]
    
    return skill

def is_valid_skill(skill):
    """判断技能是否有效"""
    if pd.isna(skill) or not skill:
        return False
    skill = str(skill).strip()
    if len(skill) < 2 or len(skill) > 50:
        return False
    for invalid in INVALID_SKILLS:
        if invalid in skill:
            return False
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
    
    # 全角转半角
    name = name.replace('＋', '+')
    
    # 标准化技术栈名称的大小写
    tech_stack_patterns = [
        (r'\bjava\b', 'Java'),
        (r'\bJAVA\b', 'Java'),
        (r'\bjavascript\b', 'JavaScript'),
        (r'\bJAVASCRIPT\b', 'JavaScript'),
        (r'\bc\+\+\b', 'C++'),
        (r'\bC\+\+\b', 'C++'),
        (r'\bc#\b', 'C#'),
        (r'\bC#\b', 'C#'),
        (r'\bpython\b', 'Python'),
        (r'\bPYTHON\b', 'Python'),
        (r'\bhtml\b', 'HTML'),
        (r'\bHTML\b', 'HTML'),
        (r'\bcss\b', 'CSS'),
        (r'\bCSS\b', 'CSS'),
        (r'\bvue\b', 'Vue'),
        (r'\bVUE\b', 'Vue'),
        (r'\breact\b', 'React'),
        (r'\bREACT\b', 'React'),
    ]
    
    for pattern, replacement in tech_stack_patterns:
        name = re.sub(pattern, replacement, name, flags=re.IGNORECASE)
    
    name = re.sub(r'[（(].*?[）)]', '', name).strip()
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
    path = []
    if idx + 1 < len(LEVEL_ORDER):
        path.append(LEVEL_ORDER[idx + 1])
    if idx + 2 < len(LEVEL_ORDER):
        path.append(LEVEL_ORDER[idx + 2])
    return path

# ==================== 5. 主流程 ====================
def load_kg_data():
    """加载知识抽取的输出"""
    input_dir = os.path.join(os.path.dirname(__file__), INPUT_DIR)
    
    # 加载实体表
    df_position = pd.read_csv(f"{input_dir}/nodes_position.csv", encoding='utf-8-sig')
    df_skill = pd.read_csv(f"{input_dir}/nodes_skill.csv", encoding='utf-8-sig')
    df_city = pd.read_csv(f"{input_dir}/nodes_city.csv", encoding='utf-8-sig')
    df_company = pd.read_csv(f"{input_dir}/nodes_company.csv", encoding='utf-8-sig')
    
    # 加载关系表
    df_rel_skill = pd.read_csv(f"{input_dir}/rel_pos_skill.csv", encoding='utf-8-sig')
    df_rel_city = pd.read_csv(f"{input_dir}/rel_pos_city.csv", encoding='utf-8-sig')
    df_rel_company = pd.read_csv(f"{input_dir}/rel_pos_company.csv", encoding='utf-8-sig')
    
    print(f"加载数据:")
    print(f"  岗位节点: {len(df_position)}")
    print(f"  技能节点: {len(df_skill)}")
    print(f"  城市节点: {len(df_city)}")
    print(f"  公司节点: {len(df_company)}")
    print(f"  岗位-技能关系: {len(df_rel_skill)}")
    print(f"  岗位-城市关系: {len(df_rel_city)}")
    print(f"  岗位-公司关系: {len(df_rel_company)}")
    
    return df_position, df_skill, df_city, df_company, df_rel_skill, df_rel_city, df_rel_company

def merge_synonyms(df_position, df_rel_skill):
    """同义词合并"""
    print("\n1. 同义词合并...")
    
    # 标准化岗位名称
    df_position['name_cn:label'] = df_position['name_cn:label'].apply(normalize_position_name)
    
    # 标准化技能名称
    original_skills = set(df_rel_skill[':END_ID'].unique())
    df_rel_skill[':END_ID'] = df_rel_skill[':END_ID'].apply(normalize_skill)
    
    # 过滤无效技能
    df_rel_skill = df_rel_skill[df_rel_skill[':END_ID'].apply(is_valid_skill)]
    
    # 去重
    df_rel_skill = df_rel_skill.drop_duplicates()
    
    normalized_skills = set(df_rel_skill[':END_ID'].unique())
    changed_count = len(original_skills) - len(normalized_skills)
    print(f"   技能标准化: {len(original_skills)} -> {len(normalized_skills)} (移除无效: {changed_count})")
    
    return df_position, df_rel_skill

def remove_duplicate_positions(df_position, df_rel_skill, df_rel_city, df_rel_company):
    """剔除重复岗位"""
    print("\n2. 剔除重复岗位...")
    
    # 按 id 去重（同一岗位可能有多条记录）
    original_count = len(df_position)
    df_position = df_position.drop_duplicates(subset=['id:ID'], keep='first')
    
    # 保留只出现在去重后岗位中的关系
    valid_ids = set(df_position['id:ID'])
    
    df_rel_skill = df_rel_skill[df_rel_skill[':START_ID'].isin(valid_ids)]
    df_rel_city = df_rel_city[df_rel_city[':START_ID'].isin(valid_ids)]
    df_rel_company = df_rel_company[df_rel_company[':START_ID'].isin(valid_ids)]
    
    print(f"   岗位去重: {original_count} -> {len(df_position)}")
    
    return df_position, df_rel_skill, df_rel_city, df_rel_company

def clean_invalid_skills(df_skill, df_rel_skill):
    """剔除无效技能并标准化"""
    print("\n3. 剔除无效技能...")
    
    original_count = len(df_skill)
    
    # 标准化技能实体表的技能名称
    df_skill['id:ID'] = df_skill['id:ID'].apply(normalize_skill)
    
    # 过滤无效技能
    df_skill = df_skill[df_skill['id:ID'].apply(is_valid_skill)]
    
    # 去重（按标准化后的名称）
    df_skill = df_skill.drop_duplicates(subset=['id:ID'], keep='first')
    
    # 更新技能标签（如果有）
    if 'name_cn:label' in df_skill.columns:
        df_skill['name_cn:label'] = df_skill['id:ID']
    
    # 保留有效技能的关系
    valid_skills = set(df_skill['id:ID'])
    df_rel_skill = df_rel_skill[df_rel_skill[':END_ID'].isin(valid_skills)]
    
    removed = original_count - len(df_skill)
    print(f"   技能节点清洗: {original_count} -> {len(df_skill)} (移除: {removed})")
    
    return df_skill, df_rel_skill

def build_hierarchy(df_position):
    """构建层级结构"""
    print("\n4. 层级结构与晋升路径...")
    
    # 添加层级字段
    df_position['level'] = df_position['name_cn:label'].apply(extract_level)
    df_position['base_position'] = df_position['name_cn:label'].apply(extract_base_position)
    
    # 生成晋升路径
    def get_promotion(level):
        path = get_promotion_path(level)
        return ' -> '.join(path) if path else ''
    
    df_position['promotion_path'] = df_position['level'].apply(get_promotion)
    
    base_positions = df_position['base_position'].dropna().unique()
    print(f"   识别基础岗位类型: {len(base_positions)} 种")
    print(f"   层级分布: {df_position['level'].value_counts().to_dict()}")
    
    return df_position

def resolve_ambiguity(df_position, df_rel_skill, df_rel_city, df_rel_company):
    """解决同名歧义"""
    print("\n5. 同名歧义解决...")
    
    # 找出同名岗位
    position_counts = df_position['name_cn:label'].value_counts()
    ambiguous = position_counts[position_counts > 1].index.tolist()
    
    # 为同名岗位添加区分标识（公司+城市+ID）
    def disambiguate(row):
        pos_name = row['name_cn:label']
        if pos_name in ambiguous:
            company = row.get('company_name', '')
            city = row.get('city', '')
            pos_id = row.get('id:ID', '')
            
            # 组合公司和城市进行区分
            parts = []
            if pd.notna(company) and str(company).strip():
                company_short = str(company)[:8]  # 取公司名前8个字符
                parts.append(company_short)
            if pd.notna(city) and str(city).strip():
                parts.append(city)
            
            # 如果公司+城市仍不能区分，添加ID后缀
            if parts:
                suffix = '_'.join(parts)
            else:
                suffix = str(pos_id)[-6:] if pd.notna(pos_id) else ''
            
            return f"{pos_name}[{suffix}]"
        
        return pos_name
    
    df_position['name_cn:label'] = df_position.apply(disambiguate, axis=1)
    
    # 检查是否还有重复，如果有则添加唯一ID后缀
    position_counts = df_position['name_cn:label'].value_counts()
    still_ambiguous = position_counts[position_counts > 1].index.tolist()
    
    if still_ambiguous:
        print(f"   仍有 {len(still_ambiguous)} 组重复，添加唯一ID...")
        # 创建计数器
        counter = {}
        
        def add_unique_id(row):
            pos_name = row['name_cn:label']
            if pos_name in still_ambiguous:
                if pos_name not in counter:
                    counter[pos_name] = 1
                else:
                    counter[pos_name] += 1
                # 在现有的后缀后面添加数字
                return f"{pos_name}_{counter[pos_name]}"
            return pos_name
        
        df_position['name_cn:label'] = df_position.apply(add_unique_id, axis=1)
    
    disambiguated = len(df_position[df_position['name_cn:label'].isin(ambiguous)])
    print(f"   消歧处理: {disambiguated} 条岗位")
    
    return df_position, df_rel_skill, df_rel_city, df_rel_company

def save_outputs(df_position, df_skill, df_city, df_company, 
                df_rel_skill, df_rel_city, df_rel_company):
    """保存输出到 fusion 文件夹"""
    output_dir = os.path.join(os.path.dirname(__file__), OUTPUT_DIR)
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"\n6. 保存输出到: {output_dir}")
    
    # 保存实体表（4个）
    df_position.to_csv(f"{output_dir}/nodes_position.csv", index=False, encoding='utf-8-sig')
    df_skill.to_csv(f"{output_dir}/nodes_skill.csv", index=False, encoding='utf-8-sig')
    df_city.to_csv(f"{output_dir}/nodes_city.csv", index=False, encoding='utf-8-sig')
    df_company.to_csv(f"{output_dir}/nodes_company.csv", index=False, encoding='utf-8-sig')
    
    # 保存关系表（3个）
    df_rel_skill.to_csv(f"{output_dir}/rel_pos_skill.csv", index=False, encoding='utf-8-sig')
    df_rel_city.to_csv(f"{output_dir}/rel_pos_city.csv", index=False, encoding='utf-8-sig')
    df_rel_company.to_csv(f"{output_dir}/rel_pos_company.csv", index=False, encoding='utf-8-sig')
    
    print(f"   实体表: nodes_position.csv ({len(df_position)}), nodes_skill.csv ({len(df_skill)})")
    print(f"           nodes_city.csv ({len(df_city)}), nodes_company.csv ({len(df_company)})")
    print(f"   关系表: rel_pos_skill.csv ({len(df_rel_skill)})")
    print(f"           rel_pos_city.csv ({len(df_rel_city)})")
    print(f"           rel_pos_company.csv ({len(df_rel_company)})")

def main():
    print("=" * 50)
    print("知识融合清洗流程启动")
    print("=" * 50)
    
    # 1. 加载知识抽取的输出
    df_position, df_skill, df_city, df_company, df_rel_skill, df_rel_city, df_rel_company = load_kg_data()
    
    # 2. 同义词合并
    df_position, df_rel_skill = merge_synonyms(df_position, df_rel_skill)
    
    # 3. 剔除重复岗位
    df_position, df_rel_skill, df_rel_city, df_rel_company = remove_duplicate_positions(
        df_position, df_rel_skill, df_rel_city, df_rel_company)
    
    # 4. 剔除无效技能
    df_skill, df_rel_skill = clean_invalid_skills(df_skill, df_rel_skill)
    
    # 5. 层级结构与晋升路径
    df_position = build_hierarchy(df_position)
    
    # 6. 同名歧义解决
    df_position, df_rel_skill, df_rel_city, df_rel_company = resolve_ambiguity(
        df_position, df_rel_skill, df_rel_city, df_rel_company)
    
    # 7. 保存输出
    save_outputs(df_position, df_skill, df_city, df_company, 
                df_rel_skill, df_rel_city, df_rel_company)
    
    print("\n" + "=" * 50)
    print("知识融合清洗完成!")
    print("=" * 50)
    
    return df_position, df_skill, df_city, df_company, df_rel_skill, df_rel_city, df_rel_company

if __name__ == "__main__":
    main()
