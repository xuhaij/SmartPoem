"""
注意力机制模块 - 捕捉风格特征
"""
import torch
import torch.nn as nn
import torch.nn.functional as F

class MultiHeadStyleAttention(nn.Module):
    """多头注意力机制 - 用于捕捉不同维度的风格特征"""
    def __init__(self, hidden_size=768, num_heads=12, dropout=0.1):
        super().__init__()
        self.num_heads = num_heads
        self.hidden_size = hidden_size
        self.head_dim = hidden_size // num_heads
        
        assert self.head_dim * num_heads == hidden_size, "hidden_size必须能被num_heads整除"
        
        # 定义Q、K、V线性变换
        self.q_linear = nn.Linear(hidden_size, hidden_size)
        self.k_linear = nn.Linear(hidden_size, hidden_size)
        self.v_linear = nn.Linear(hidden_size, hidden_size)
        
        # 输出线性变换
        self.out_linear = nn.Linear(hidden_size, hidden_size)
        
        self.dropout = nn.Dropout(dropout)
        
    def forward(self, x, mask=None):
        """
        x: [batch_size, seq_len, hidden_size]
        mask: [batch_size, seq_len] - 1表示有效位置，0表示padding
        """
        batch_size, seq_len, _ = x.shape
        
        # 线性变换并分头
        Q = self.q_linear(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        K = self.k_linear(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        V = self.v_linear(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        
        # 计算注意力分数
        scores = torch.matmul(Q, K.transpose(-2, -1)) / (self.head_dim ** 0.5)
        
        # 应用mask（如果有）
        if mask is not None:
            mask = mask.unsqueeze(1).unsqueeze(2)  # [batch_size, 1, 1, seq_len]
            scores = scores.masked_fill(mask == 0, -1e9)
        
        # 注意力权重
        attn_weights = F.softmax(scores, dim=-1)
        attn_weights = self.dropout(attn_weights)
        
        # 加权求和
        context = torch.matmul(attn_weights, V)  # [batch_size, num_heads, seq_len, head_dim]
        
        # 合并多头
        context = context.transpose(1, 2).contiguous().view(batch_size, seq_len, -1)
        
        # 输出线性变换
        output = self.out_linear(context)
        
        return output, attn_weights

class StyleFeatureExtractor(nn.Module):
    """风格特征提取器"""
    def __init__(self, hidden_size=768, num_style_features=6):
        super().__init__()
        self.attention = MultiHeadStyleAttention(hidden_size)
        
        # 风格特征池化层
        self.style_pool = nn.AdaptiveAvgPool1d(num_style_features)
        
        # 风格分类器
        self.style_classifier = nn.Sequential(
            nn.Linear(hidden_size * num_style_features, 256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, num_style_features)
        )
        
    def forward(self, bert_output, attention_mask=None):
        """
        bert_output: BERT编码器的输出字典
        """
        # 获取BERT最后一层输出
        last_hidden = bert_output['last_hidden_state']  # [batch_size, seq_len, 768]
        
        # 应用注意力机制
        attended_features, attn_weights = self.attention(last_hidden, attention_mask)
        
        # 池化得到风格特征向量
        # [batch_size, seq_len, 768] -> [batch_size, 768, seq_len]
        pooled = attended_features.transpose(1, 2)
        style_features = self.style_pool(pooled)  # [batch_size, 768, 6]
        
        # 展平
        style_features_flat = style_features.view(style_features.size(0), -1)
        
        # 风格分类
        style_logits = self.style_classifier(style_features_flat)
        
        return {
            'style_features': style_features,
            'style_logits': style_logits,
            'attn_weights': attn_weights
        }