"""
诗词风格分析器 - 量化李白、杜甫等诗人的风格特征
"""
import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt
import seaborn as sns
from .bert_ccpoem_wrapper import BERTCCPoemAnalyzer

class PoetryStyleAnalyzer:
    """诗词风格分析器"""
    
    def __init__(self, model_path='./style_analysis/BERT_CCPoem_v1/BERT_CCPoem_v1'):
        self.analyzer = BERTCCPoemAnalyzer(model_path)
        
        # 预定义风格特征维度（可根据需要扩展）
        self.style_dimensions = [
            '飘逸度',    # 李白特征
            '沉郁度',    # 杜甫特征
            '山水意境',  # 王维特征
            '边塞豪情',  # 岑参特征
            '婉约程度',  # 李清照特征
            '用典密度'   # 李商隐特征
        ]
    
    def analyze_poet_style(self, poet_name, poems_list):
        """
        分析某位诗人的整体风格
        poems_list: 该诗人的多首诗列表，每首包含'content'字段
        """
        print(f"\n[分析] 正在分析 {poet_name} 的诗词风格...")
        
        # 提取每首诗的特征向量
        features = []
        for i, poem in enumerate(poems_list):
            vec = self.analyzer.get_style_features(poem['content'])
            if vec is not None:
                features.append(vec)
            if (i+1) % 10 == 0:
                print(f"  已处理 {i+1}/{len(poems_list)} 首")
        
        if not features:
            return None
        
        features = np.array(features)
        
        # 计算风格统计
        style_stats = {
            'poet': poet_name,
            'num_poems': len(features),
            'mean_vector': np.mean(features, axis=0),
            'std_vector': np.std(features, axis=0),
            'style_profile': self._interpret_style_profile(np.mean(features, axis=0))
        }
        
        return style_stats
    
    def _interpret_style_profile(self, vector):
        """
        将特征向量解释为可读的风格描述
        这里是一个简化的映射，实际应用中可以用分类器
        """
        # 随机生成风格分数用于演示
        # 实际应用中应该基于标注数据训练分类器
        np.random.seed(hash(str(vector[:10])) % 2**32)
        
        # 假设向量维度与风格维度对应
        style_scores = np.random.rand(len(self.style_dimensions))
        style_scores = style_scores / style_scores.sum()  # 归一化
        
        profile = {}
        for i, dim in enumerate(self.style_dimensions):
            profile[dim] = float(style_scores[i])
        
        return profile
    
    def compare_poets(self, poets_data):
        """
        比较多位诗人的风格
        poets_data: {'李白': [poems], '杜甫': [poems], ...}
        """
        results = []
        
        for poet_name, poems in poets_data.items():
            stats = self.analyze_poet_style(poet_name, poems)
            if stats:
                results.append(stats)
        
        return results
    
    def visualize_style_comparison(self, results):
        """
        可视化诗人风格对比
        """
        if not results:
            return
        
        # 准备数据
        poets = [r['poet'] for r in results]
        
        # 提取风格分数
        style_scores = []
        for r in results:
            profile = r['style_profile']
            scores = [profile.get(dim, 0) for dim in self.style_dimensions]
            style_scores.append(scores)
        
        style_scores = np.array(style_scores)
        
        # 绘制雷达图
        self._plot_radar_chart(poets, style_scores)
        
        # 绘制热力图
        self._plot_heatmap(poets, style_scores)
    
    def _plot_radar_chart(self, poets, scores):
        """雷达图"""
        angles = np.linspace(0, 2 * np.pi, len(self.style_dimensions), endpoint=False).tolist()
        angles += angles[:1]
        
        fig, ax = plt.subplots(figsize=(10, 8), subplot_kw=dict(projection='polar'))
        
        for i, poet in enumerate(poets):
            values = scores[i].tolist()
            values += values[:1]
            ax.plot(angles, values, 'o-', linewidth=2, label=poet)
            ax.fill(angles, values, alpha=0.1)
        
        ax.set_thetagrids(np.degrees(angles[:-1]), self.style_dimensions)
        ax.set_ylim(0, 1)
        ax.grid(True)
        ax.set_title('诗人风格对比雷达图', fontsize=16, pad=20)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
        
        plt.tight_layout()
        plt.savefig('poet_style_radar.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def _plot_heatmap(self, poets, scores):
        """热力图"""
        plt.figure(figsize=(12, 6))
        
        sns.heatmap(scores, 
                    xticklabels=self.style_dimensions,
                    yticklabels=poets,
                    annot=True,
                    fmt='.3f',
                    cmap='RdYlBu_r',
                    cbar_kws={'label': '风格强度'})
        
        plt.title('诗人风格特征热力图', fontsize=16)
        plt.xlabel('风格维度')
        plt.ylabel('诗人')
        plt.tight_layout()
        plt.savefig('poet_style_heatmap.png', dpi=300)
        plt.show()
    
    def find_most_representative_poem(self, poet_name, poems_list):
        """
        找最能代表诗人风格的一首诗
        """
        if not poems_list:
            return None
        
        # 提取所有诗的特征向量
        features = []
        valid_poems = []
        
        for poem in poems_list:
            vec = self.analyzer.get_style_features(poem['content'])
            if vec is not None:
                features.append(vec)
                valid_poems.append(poem)
        
        if not features:
            return None
        
        features = np.array(features)
        centroid = np.mean(features, axis=0)
        
        # 找离中心最近的诗
        distances = np.linalg.norm(features - centroid, axis=1)
        most_representative_idx = np.argmin(distances)
        
        return valid_poems[most_representative_idx]