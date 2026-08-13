#!/usr/bin/env python3
"""
从原始 JSON 文件提取诗人数据并生成前端所需的 JSON 文件
"""
import json
import os

# 原始 JSON 文件路径
ORIGINAL_JSON_PATH = r"D:\毕设\chinese-poetry-master\全唐诗\poet.song.0.json"
# 生成的 JSON 文件路径
OUTPUT_JSON_PATH = r"d:\bishe\first\vue-project\src\data\poets.json"

def generate_poets_json():
    """从原始 JSON 文件提取诗人数据并生成前端所需的 JSON 文件"""
    try:
        # 读取原始 JSON 文件
        with open(ORIGINAL_JSON_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 提取诗人列表并去重
        poets_set = set()
        for item in data:
            if 'author' in item:
                poets_set.add(item['author'])
        
        # 转换为列表并排序
        poets_list = sorted(list(poets_set))
        
        # 生成诗人数据结构
        poets_data = []
        for poet in poets_list:
            poets_data.append({
                "name": poet,
                "dynasty": "宋代",  # 从文件名看是宋诗
                "description": "宋代诗人",
                "works": []
            })
        
        # 生成最终的 JSON 结构
        output_data = {
            "poets": poets_data
        }
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(OUTPUT_JSON_PATH), exist_ok=True)
        
        # 写入输出 JSON 文件
        with open(OUTPUT_JSON_PATH, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        print(f"成功生成诗人数据文件: {OUTPUT_JSON_PATH}")
        print(f"共提取到 {len(poets_data)} 位诗人")
        
        return True
        
    except FileNotFoundError:
        print(f"原始文件不存在: {ORIGINAL_JSON_PATH}")
        return False
    except Exception as e:
        print(f"生成诗人数据失败: {e}")
        return False

if __name__ == "__main__":
    generate_poets_json()
