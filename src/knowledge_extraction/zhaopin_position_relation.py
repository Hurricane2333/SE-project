import pandas as pd
import os

import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

INPUT_DIR = "../../data/fusion"
OUTPUT_DIR = "../../data/fusion"

LEVEL_ORDER = ["intern", "junior", "assistant", "mid", "mid_senior", "senior", "lead", "supervisor", "expert"]

def load_positions():
    """加载岗位节点数据"""
    input_dir = os.path.join(os.path.dirname(__file__), INPUT_DIR)
    df = pd.read_csv(f"{input_dir}/nodes_position.csv", encoding='utf-8-sig')
    print(f"加载岗位节点: {len(df)} 条")
    return df

def build_promotion_relations(df_position):
    """构建岗位间的晋升关系"""
    print("\n构建晋升关系...")

    relations = []

    # 按基础岗位分组
    grouped = df_position.groupby('base_position')

    for base_pos, group in grouped:
        if pd.isna(base_pos) or base_pos.strip() == '':
            continue

        # 按层级排序
        level_to_ids = {}
        for _, row in group.iterrows():
            pos_id = row['id:ID']
            level = row['level']
            if level not in level_to_ids:
                level_to_ids[level] = []
            level_to_ids[level].append(pos_id)

        # 生成晋升关系：每个层级的岗位可以晋升到下一层级的岗位
        for i, current_level in enumerate(LEVEL_ORDER):
            if current_level not in level_to_ids:
                continue

            # 晋升到下一层级
            if i + 1 < len(LEVEL_ORDER):
                next_level = LEVEL_ORDER[i + 1]
                if next_level in level_to_ids:
                    for from_id in level_to_ids[current_level]:
                        for to_id in level_to_ids[next_level]:
                            relations.append({
                                ':START_ID': from_id,
                                ':END_ID': to_id,
                                ':TYPE': 'PROMOTES_TO',
                                'promotion_level': f"{current_level}-> {next_level}"
                            })

            # 晋升到下两层级（跳过一级）
            if i + 2 < len(LEVEL_ORDER):
                next_next_level = LEVEL_ORDER[i + 2]
                if next_next_level in level_to_ids:
                    for from_id in level_to_ids[current_level]:
                        for to_id in level_to_ids[next_next_level]:
                            relations.append({
                                ':START_ID': from_id,
                                ':END_ID': to_id,
                                ':TYPE': 'PROMOTES_TO',
                                'promotion_level': f"{current_level}-> {next_next_level}"
                            })

    df_relations = pd.DataFrame(relations)
    print(f"生成晋升关系: {len(df_relations)} 条")

    # 去重
    df_relations = df_relations.drop_duplicates()
    print(f"去重后: {len(df_relations)} 条")

    return df_relations

def save_relations(df_relations):
    """保存关系表"""
    output_dir = os.path.join(os.path.dirname(__file__), OUTPUT_DIR)
    os.makedirs(output_dir, exist_ok=True)

    output_path = f"{output_dir}/rel_pos_promotion.csv"
    df_relations.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"\n保存晋升关系表到: {output_path}")

def main():
    print("=" * 50)
    print("生成岗位间晋升关系")
    print("=" * 50)

    # 1. 加载岗位节点
    df_position = load_positions()

    # 2. 构建晋升关系
    df_relations = build_promotion_relations(df_position)

    # 3. 保存关系表
    save_relations(df_relations)

    print("\n" + "=" * 50)
    print("晋升关系生成完成!")
    print("=" * 50)

    return df_relations

if __name__ == "__main__":
    main()
