#!/usr/bin/env python3
"""
从JSON文件中提取诗人列表
"""
import json
import os

# JSON文件路径
JSON_FILE_PATH = r"D:\毕设\chinese-poetry-master\全唐诗\poet.song.0.json"

def extract_poets():
    """从JSON文件中提取诗人列表"""
    try:
        # 读取JSON文件
        with open(JSON_FILE_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 提取诗人列表
        poets = set()
        for item in data:
            if 'author' in item:
                poets.add(item['author'])
        
        # 转换为列表并排序
        poet_list = sorted(list(poets))
        
        print(f"成功提取到 {len(poet_list)} 位诗人")
        print("前20位诗人:")
        for poet in poet_list[:20]:
            print(f"- {poet}")
        
        return poet_list
        
    except FileNotFoundError:
        print(f"文件不存在: {JSON_FILE_PATH}")
        return []
    except Exception as e:
        print(f"提取诗人失败: {e}")
        return []

def generate_poet_data(poets):
    """生成诗人数据结构"""
    poet_data = []
    for poet in poets:
        poet_data.append({
            "name": poet,
            "dynasty": "宋代",  # 从文件名看是宋诗
            "description": f"宋代诗人",
            "works": []
        })
    return poet_data

if __name__ == "__main__":
    poets = extract_poets()
    if poets:
        poet_data = generate_poet_data(poets)
        print(f"\n生成诗人数据结构，共 {len(poet_data)} 条")
        print("前5条数据:")
        for data in poet_data[:5]:
            print(data)
