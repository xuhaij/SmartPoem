"""
批量分析不同诗人的风格特征
"""
import json
import numpy as np
import matplotlib.pyplot as plt
from style_analysis_app import StyleAnalyzerApp

def analyze_poet_style(poet_name, poems_list, analyzer):
    """分析某个诗人的整体风格"""
    all_probs = []
    
    for poem in poems_list:
        result = analyzer.analyze_poem(poem['content'])
        all_probs.append(result['style_probs'])
    
    avg_probs = np.mean(all_probs, axis=0)
    std_probs = np.std(all_probs, axis=0)
    
    return {
        'poet': poet_name,
        'avg_style': avg_probs,
        'std_style': std_probs,
        'num_poems': len(all_probs)
    }

def compare_all_poets(poets_data, analyzer):
    """比较所有诗人的风格"""
    results = []
    
    for poet_name, poems in poets_data.items():
        result = analyze_poet_style(poet_name, poems, analyzer)
        results.append(result)
        print(f"\n{poet_name} 风格分析 ({result['num_poems']}首诗):")
        for style, prob, std in zip(analyzer.style_names, result['avg_style'], result['std_style']):
            print(f"  {style}: {prob:.4f} ± {std:.4f}")
    
    return results

def plot_poet_comparison(results, analyzer):
    """绘制诗人风格对比图"""
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    axes = axes.flatten()
    
    for i, style in enumerate(analyzer.style_names):
        ax = axes[i]
        
        poets = [r['poet'] for r in results]
        values = [r['avg_style'][i] for r in results]
        errors = [r['std_style'][i] for r in results]
        
        ax.bar(poets, values, yerr=errors, capsize=5)
        ax.set_title(style)
        ax.set_ylim(0, 1)
        ax.set_ylabel('概率')
        
    plt.tight_layout()
    plt.show()

# 准备数据（示例）
poets_data = {
    '李白': [
        {'content': '床前明月光，疑是地上霜。举头望明月，低头思故乡。'},
        {'content': '日照香炉生紫烟，遥看瀑布挂前川。飞流直下三千尺，疑是银河落九天。'},
        {'content': '朝辞白帝彩云间，千里江陵一日还。两岸猿声啼不住，轻舟已过万重山。'},
    ],
    '杜甫': [
        {'content': '国破山河在，城春草木深。感时花溅泪，恨别鸟惊心。'},
        {'content': '两个黄鹂鸣翠柳，一行白鹭上青天。窗含西岭千秋雪，门泊东吴万里船。'},
        {'content': '好雨知时节，当春乃发生。随风潜入夜，润物细无声。'},
    ],
    '王维': [
        {'content': '空山新雨后，天气晚来秋。明月松间照，清泉石上流。'},
        {'content': '人闲桂花落，夜静春山空。月出惊山鸟，时鸣春涧中。'},
        {'content': '红豆生南国，春来发几枝。愿君多采撷，此物最相思。'},
    ]
}

if __name__ == '__main__':
    analyzer = StyleAnalyzerApp()
    results = compare_all_poets(poets_data, analyzer)
    plot_poet_comparison(results, analyzer)