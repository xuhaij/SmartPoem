"""
风格分析应用 - 用于实际预测和分析
"""
import torch
import numpy as np
import matplotlib.pyplot as plt
from transformers import BertTokenizer

from style_analysis_model import PoetryStyleAnalyzer

class StyleAnalyzerApp:
    """风格分析应用"""
    def __init__(self, model_path='poetry_style_model.pth'):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.tokenizer = BertTokenizer.from_pretrained('bert-base-chinese')
        
        # 加载模型
        self.model = PoetryStyleAnalyzer(num_styles=6)
        self.model.load_state_dict(torch.load(model_path, map_location=self.device))
        self.model.to(self.device)
        self.model.eval()
        
        self.style_names = ['飘逸', '沉郁', '山水', '边塞', '婉约', '豪放']
        
    def analyze_poem(self, poem_text, poet_name=None):
        """分析单首诗词的风格"""
        # 编码
        encoding = self.tokenizer(
            poem_text,
            truncation=True,
            padding='max_length',
            max_length=128,
            return_tensors='pt'
        )
        
        input_ids = encoding['input_ids'].to(self.device)
        attention_mask = encoding['attention_mask'].to(self-device)
        
        # 预测
        with torch.no_grad():
            outputs = self.model(input_ids, attention_mask)
            
        style_logits = outputs['style_logits']
        style_probs = torch.softmax(style_logits, dim=-1).cpu().numpy()[0]
        
        # 获取注意力权重
        attn_weights = outputs['attn_weights'].cpu().numpy()
        
        return {
            'style_probs': style_probs,
            'predicted_style': self.style_names[np.argmax(style_probs)],
            'style_features': outputs['style_features'].cpu().numpy(),
            'attentions': attn_weights
        }
    
    def compare_poets(self, poet1_poems, poet2_poems):
        """比较两位诗人的风格差异"""
        poet1_features = []
        poet2_features = []
        
        for poem in poet1_poems:
            result = self.analyze_poem(poem['content'])
            poet1_features.append(result['style_features'].flatten())
            
        for poem in poet2_poems:
            result = self.analyze_poem(poem['content'])
            poet2_features.append(result['style_features'].flatten())
            
        poet1_avg = np.mean(poet1_features, axis=0)
        poet2_avg = np.mean(poet2_features, axis=0)
        
        # 计算风格差异
        style_diff = np.abs(poet1_avg - poet2_avg)
        
        return {
            'poet1_features': poet1_avg,
            'poet2_features': poet2_avg,
            'style_diff': style_diff
        }
    
    def visualize_attention(self, poem_text, attn_weights, top_k=10):
        """可视化注意力权重，找出关键风格词"""
        tokens = self.tokenizer.tokenize(poem_text)
        
        # 取平均注意力权重（跨头平均）
        avg_attn = np.mean(attn_weights[0], axis=0)  # [seq_len, seq_len]
        
        # 计算每个token的总注意力（作为被关注的程度）
        token_importance = np.sum(avg_attn, axis=1)
        
        # 找出最重要的token
        important_indices = np.argsort(token_importance)[-top_k:][::-1]
        
        print(f"最重要的 {top_k} 个词（风格特征关键词）：")
        for idx in important_indices:
            if idx < len(tokens):
                print(f"{tokens[idx]}: {token_importance[idx]:.4f}")
        
        return tokens, token_importance
    
    def plot_style_radar(self, style_probs, title="诗词风格雷达图"):
        """绘制风格雷达图"""
        angles = np.linspace(0, 2 * np.pi, len(self.style_names), endpoint=False).tolist()
        angles += angles[:1]
        
        values = style_probs.tolist()
        values += values[:1]
        
        fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(projection='polar'))
        ax.plot(angles, values, 'o-', linewidth=2)
        ax.fill(angles, values, alpha=0.25)
        ax.set_thetagrids(np.degrees(angles[:-1]), self.style_names)
        ax.set_ylim(0, 1)
        ax.grid(True)
        ax.set_title(title, fontsize=16)
        
        plt.show()

# 使用示例
if __name__ == '__main__':
    analyzer = StyleAnalyzerApp()
    
    # 分析一首诗
    poem = "床前明月光，疑是地上霜。举头望明月，低头思故乡。"
    result = analyzer.analyze_poem(poem)
    
    print(f"预测风格: {result['predicted_style']}")
    print("风格概率分布:")
    for style, prob in zip(analyzer.style_names, result['style_probs']):
        print(f"  {style}: {prob:.4f}")
    
    # 绘制雷达图
    analyzer.plot_style_radar(result['style_probs'])
    
    # 可视化注意力
    tokens, importance = analyzer.visualize_attention(poem, result['attentions'])