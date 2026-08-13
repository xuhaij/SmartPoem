"""
BERT-CCPoem 封装器 - 提供诗词向量化和分析功能
"""
import torch
from transformers import BertModel, BertTokenizer
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import matplotlib.pyplot as plt
import seaborn as sns

class BERTCCPoemAnalyzer:
    """BERT-CCPoem 诗词分析器"""
    
    def __init__(self, model_path='./BERT_CCPoem_v1'):
        """
        初始化模型
        model_path: 下载的模型文件夹路径
        """
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"使用设备: {self.device}")
        
        # 加载分词器和模型（使用本地文件）
        self.tokenizer = BertTokenizer.from_pretrained(model_path, local_files_only=True)
        self.model = BertModel.from_pretrained(model_path, local_files_only=True)
        self.model.to(self.device)
        self.model.eval()
        
        print("[OK] BERT-CCPoem 模型加载成功")
    
    def get_sentence_vector(self, sentence):
        """
        获取单句的向量表示（平均池化）
        参考官方示例：https://github.com/THUNLP-AIPoet/BERT-CCPoem [citation:7]
        """
        # 编码
        inputs = self.tokenizer(sentence, return_tensors='pt')
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = self.model(**inputs)
        
        # 获取最后一层隐藏状态 [batch_size, seq_len, hidden_size]
        last_hidden = outputs.last_hidden_state
        
        # 平均池化（取所有token的平均值作为句子向量）
        sentence_vector = torch.mean(last_hidden, dim=1).squeeze()
        
        return sentence_vector.cpu().numpy()
    
    def get_poem_vector(self, poem_content):
        """
        获取整首诗的向量表示（多句平均）
        poem_content: 诗词内容，可以包含多个句子
        """
        # 按标点分割句子
        import re
        sentences = re.split('[。，、；：？！]', poem_content)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return None
        
        # 获取每个句子的向量
        vectors = []
        for sent in sentences:
            vec = self.get_sentence_vector(sent)
            vectors.append(vec)
        
        # 平均所有句子的向量
        poem_vector = np.mean(vectors, axis=0)
        
        return poem_vector
    
    def find_similar_sentences(self, query_sentence, candidate_sentences, top_k=5):
        """
        找与查询句最相似的句子
        官方示例：输入"一行白鹭上青天"找相似句 [citation:4][citation:7]
        """
        # 获取查询句向量
        query_vec = self.get_sentence_vector(query_sentence).reshape(1, -1)
        
        # 获取候选句向量
        candidate_vecs = []
        for sent in candidate_sentences:
            vec = self.get_sentence_vector(sent)
            candidate_vecs.append(vec)
        
        candidate_vecs = np.array(candidate_vecs)
        
        # 计算余弦相似度
        similarities = cosine_similarity(query_vec, candidate_vecs)[0]
        
        # 获取top_k结果
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            results.append({
                'sentence': candidate_sentences[idx],
                'similarity': float(similarities[idx])
            })
        
        return results
    
    def get_style_features(self, poem_content):
        """
        提取诗词的风格特征（可用于后续分类）
        返回一个特征向量
        """
        poem_vec = self.get_poem_vector(poem_content)
        return poem_vec
    
    def visualize_attention(self, sentence, layer=-1, head=None):
        """
        可视化注意力权重
        使用BertViz库实现 [citation:8][citation:10]
        """
        try:
            from bertviz import head_view, model_view
            
            # 编码
            inputs = self.tokenizer(sentence, return_tensors='pt')
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # 获取注意力权重
            with torch.no_grad():
                outputs = self.model(**inputs, output_attentions=True)
            
            attentions = outputs.attentions  # 所有层的注意力权重
            
            # 获取token列表
            tokens = self.tokenizer.convert_ids_to_tokens(inputs['input_ids'][0])
            
            if head is not None and layer >= 0:
                # 显示特定层和头的注意力
                return head_view(
                    attentions, 
                    tokens, 
                    layer=layer, 
                    heads=[head] if isinstance(head, int) else head
                )
            else:
                # 显示模型视图
                return model_view(attentions, tokens)
                
        except ImportError:
            print("请先安装 bertviz: pip install bertviz")
            return None