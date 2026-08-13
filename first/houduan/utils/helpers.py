"""
通用工具函数
"""

def format_poem(record):
    """格式化诗歌输出"""
    return {
        "title": record.get("title", "无题"),
        "author": record.get("author", "佚名"),
        "content": record.get("content", ""),
        "images": record.get("images", [])
    }

def clean_line(line):
    """清除诗句中的标点符号"""
    return ''.join(c for c in line if c not in '，。、；：？！')

def extract_json_from_text(text):
    """从文本中提取 JSON 部分"""
    import re
    json_match = re.search(r'\{.*\}', text, re.DOTALL)
    if json_match:
        return json_match.group()
    return None

def safe_get(data, key, default=None):
    """安全获取字典值"""
    if isinstance(data, dict):
        return data.get(key, default)
    return default

def chunk_list(lst, chunk_size):
    """将列表分块"""
    for i in range(0, len(lst), chunk_size):
        yield lst[i:i + chunk_size]