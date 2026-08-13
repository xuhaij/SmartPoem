"""
完整风格分析模型
"""
import torch
import torch.nn as nn
from bert_encoder import PoetryBERTEncoder
from attention_mechanism import StyleFeatureExtractor

class PoetryStyleAnalyzer(nn.Module):
    """诗词风格分析器"""
    def __init__(self, num_styles=6, freeze_bert=False):
        super().__init__()
        self.bert_encoder = PoetryBERTEncoder(freeze_bert=freeze_bert)
        self.style_extractor = StyleFeatureExtractor(num_style_features=num_styles)
        
    def forward(self, input_ids, attention_mask):
        """
        input_ids: [batch_size, seq_len]
        attention_mask: [batch_size, seq_len]
        """
        # BERT编码
        bert_output = self.bert_encoder(input_ids, attention_mask)
        
        # 风格特征提取
        style_output = self.style_extractor(bert_output, attention_mask)
        
        return {
            'style_features': style_output['style_features'],
            'style_logits': style_output['style_logits'],
            'attn_weights': style_output['attn_weights'],
            'bert_attentions': bert_output['attentions']
        }
    
    def get_style_embedding(self, input_ids, attention_mask):
        """获取风格特征向量（用于聚类分析）"""
        with torch.no_grad():
            output = self.forward(input_ids, attention_mask)
            return output['style_features'].cpu().numpy()