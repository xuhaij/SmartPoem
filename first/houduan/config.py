"""
系统配置文件
"""
import os

# Neo4j 配置
NEO4J_URI = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.environ.get('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.environ.get('NEO4J_PASSWORD', '123456')

# Kimi API 配置
KIMI_API_KEY = os.environ.get('KIMI_API_KEY', 'sk-ZC2J3sgtsK4VnWIMPI7WePd30ClsAauHE9dg63wyWYQ5m8iE')
KIMI_BASE_URL = os.environ.get('KIMI_BASE_URL', 'https://api.moonshot.cn/v1/')
KIMI_MODELS = {
    "8k": "moonshot-v1-8k",
    "32k": "moonshot-v1-32k",
    "128k": "moonshot-v1-128k",
}

# 数据文件路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')