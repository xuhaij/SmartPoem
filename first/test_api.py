import requests
import json

# 测试AI分析诗词接口
url = "http://localhost:5000/api/ai/analyze/poem"
headers = {"Content-Type": "application/json"}
data = {
    "title": "静夜思",
    "content": "床前明月光，疑是地上霜。举头望明月，低头思故乡。",
    "author": "李白"
}

try:
    response = requests.post(url, headers=headers, json=data)
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
except Exception as e:
    print(f"错误: {e}")
