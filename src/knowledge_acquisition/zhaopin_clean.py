import pandas as pd
import glob
import re
import os
from urllib.parse import urlparse

import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

# ==================== 配置 ====================
INPUT_PATTERN = "data_original/zhaopin_positions_*.csv"
OUTPUT_FILE = "../../data/zhaopin_cleaned.csv"
KEEP_COLUMNS = [
    '岗位名称', '公司名称', '薪资', '工作地点', '经验要求', '学历要求',
    '公司性质', '公司规模', '公司行业', '技能标签', '详情页链接'
]

# ==================== 1. 合并与去重 ====================
def merge_and_deduplicate():
    files = glob.glob(INPUT_PATTERN)
    if not files:
        raise FileNotFoundError(f"未找到任何匹配 {INPUT_PATTERN} 的文件")
    print(f"找到 {len(files)} 个文件: {files}")
    df_list = []
    for f in files:
        df = pd.read_csv(f, encoding='utf-8-sig')
        print(f"{f}: {len(df)} 条")
        df_list.append(df)
    df = pd.concat(df_list, ignore_index=True)
    print(f"合并后总记录数: {len(df)}")

    def get_base_url(url):
        if pd.isna(url):
            return None
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"

    df['base_url'] = df['详情页链接'].apply(get_base_url)
    original_count = len(df)
    df = df.drop_duplicates(subset=['base_url'], keep='first')
    print(f"去重后记录数: {len(df)} (移除了 {original_count - len(df)} 条重复)")
    df = df.drop(columns=['base_url'])
    return df

# ==================== 2. 薪资格式解析与统一 ====================
def parse_salary_advanced(s):
    """
    输入原始薪资格式，返回标准化薪资字符串。
    格式: "低-高 *月数"  例如 "11-17 *14"
    若无后缀则月数为12，如 "8-10 *12"
    无法解析或面议则返回原值或"面议"
    """
    if pd.isna(s) or str(s).strip() == '':
        return ''
    s = str(s).strip()
    if '面议' in s:
        return '面议'

    # 提取月数（·14薪等）
    month_match = re.search(r'·(\d+)薪', s)
    months = int(month_match.group(1)) if month_match else 12

    # 先尝试提取数字区间（如 8-10, 1-2万）
    match = re.search(r'(\d+(?:\.\d+)?)\s*[-~]\s*(\d+(?:\.\d+)?)', s)
    
    if match:
        low = float(match.group(1))
        high = float(match.group(2))
    else:
        # 如果没有区间，尝试提取单一数值（如 100元/时, 100元/天）
        single_match = re.search(r'(\d+(?:\.\d+)?)', s)
        if not single_match:
            return s
        # 单一数值，low和high都设为同一个值
        low = high = float(single_match.group(1))

    # 单位转换：统一为千元/月
    if '元/时' in s:
        low = low * 8 * 22 / 1000  # 时薪 × 8小时/天 × 22天/月 ÷ 1000
        high = high * 8 * 22 / 1000
    elif '元/天' in s:
        low = low * 22 / 1000  # 按每月22工作日计算
        high = high * 22 / 1000
    elif '万' in s:
        low = low * 10   # 万 -> 千元
        high = high * 10
    elif '元' in s:
        low = low / 1000
        high = high / 1000
    # 其他如 K 或数值本身已是千元，不做处理

    # 格式化数字（去掉不必要的 .0）
    def fmt(num):
        if num == int(num):
            return str(int(num))
        else:
            # 保留一位小数，去除末尾0
            return f"{num:.1f}".rstrip('0').rstrip('.')

    salary_str = f"{fmt(low)}-{fmt(high)} *{months}"
    return salary_str

def standardize_salary_column(df):
    df['薪资'] = df['薪资'].apply(parse_salary_advanced)
    return df

# ==================== 3. 修复字段错位 ====================
def fix_shifted_columns(row):
    industry = row['公司行业']
    scale = row['公司规模']
    nature = row['公司性质']
    if pd.isna(industry) or str(industry).strip() == '':
        if pd.notna(scale) and str(scale).strip() != '':
            row['公司性质'] = "未知"
            row['公司规模'] = nature
            row['公司行业'] = scale
    return row

# ==================== 4. 清理详情页链接 ====================
def clean_detail_url(url):
    if pd.isna(url):
        return ''
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"

# ==================== 5. 主流程 ====================
def main():
    filename = OUTPUT_FILE
    output_dir = os.path.dirname(filename)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    df = merge_and_deduplicate()
    print("\n标准化薪资格式（例如 11-17 *14）...")
    df = standardize_salary_column(df)
    print("修复字段错位...")
    df = df.apply(fix_shifted_columns, axis=1)
    print("清理详情页链接...")
    df['详情页链接'] = df['详情页链接'].apply(clean_detail_url)
    print("删除多余列...")
    available_cols = [col for col in KEEP_COLUMNS if col in df.columns]
    df_clean = df[available_cols].copy()
    df_clean.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
    print(f"\n清洗完成！输出文件: {OUTPUT_FILE}")
    print(f"最终记录数: {len(df_clean)}")
    print("\n前5行预览:")
    print(df_clean.head())

    # 统计薪资标准化情况
    valid_salary = df_clean[~df_clean['薪资'].isin(['', '面议'])].shape[0]
    print(f"\n标准化薪资成功（非面议且非空）: {valid_salary}/{len(df_clean)} 条")

if __name__ == "__main__":
    main()
