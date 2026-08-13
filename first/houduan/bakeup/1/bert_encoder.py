"""
BERT编码器模块
"""
import torch
import torch.nn as nn
from transformers import BertModel

class PoetryBERTEncoder(nn.Module):
    """诗词BERT编码器"""
    def __init__(self, model_name='bert-base-chinese', freeze_bert=False):
        super().__init__()
        self.bert = BertModel.from_pretrained(model_name)
        
        # 是否冻结BERT参数（微调时可选）
        if freeze_bert:
            for param in self.bert.parameters():
                param.requires_grad = False
    
    def forward(self, input_ids, attention_mask):
        """
        前向传播
        input_ids: [batch_size, seq_len]
        attention_mask: [batch_size, seq_len]
        """
        outputs = self.bert(
            input_ids=input_ids,
            attention_mask=attention_mask,
            output_attentions=True
        )
        
        # 获取所有token的隐藏状态
        last_hidden_state = outputs.last_hidden_state  # [batch_size, seq_len, 768]
        
        # 获取注意力权重
        attentions = outputs.attentions  # 12层注意力，每层 [batch_size, num_heads, seq_len, seq_len]
        
        return {
            'last_hidden_state': last_hidden_state,
            'pooler_output': outputs.pooler_output,  # [CLS]向量
            'attentions': attentions
        }