"""
诗词数据准备模块
"""
import json
import torch
from torch.utils.data import Dataset, DataLoader
from transformers import BertTokenizer

class PoetryDataset(Dataset):
    """诗词数据集"""
    def __init__(self, poems_data, tokenizer_name='bert-base-chinese', max_length=128):
        self.poems = poems_data
        self.tokenizer = BertTokenizer.from_pretrained(tokenizer_name)
        self.max_length = max_length
        
        # 风格标签映射
        self.style_to_id = {
            '飘逸': 0,     # 李白风格
            '沉郁': 1,     # 杜甫风格
            '山水': 2,     # 王维风格
            '边塞': 3,     # 岑参风格
            '婉约': 4,     # 李清照风格
            '豪放': 5      # 苏轼风格
        }
        
    def __len__(self):
        return len(self.poems)
    
    def __getitem__(self, idx):
        poem = self.poems[idx]
        
        # 编码诗词文本
        encoding = self.tokenizer(
            poem['content'],
            truncation=True,
            padding='max_length',
            max_length=self.max_length,
            return_tensors='pt'
        )
        
        # 获取风格标签
        style_label = self.style_to_id.get(poem.get('style', '未知'), 0)
        
        return {
            'input_ids': encoding['input_ids'].squeeze(0),
            'attention_mask': encoding['attention_mask'].squeeze(0),
            'style_label': torch.tensor(style_label, dtype=torch.long),
            'poet': poem.get('author', ''),
            'title': poem.get('title', '')
        }

def load_poems_from_json(json_file):
    """从JSON文件加载诗词数据"""
    with open(json_file, 'r', encoding='utf-8') as f:
        poems = json.load(f)
    return poems