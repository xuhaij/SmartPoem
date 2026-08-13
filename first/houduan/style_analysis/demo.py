"""
BERT-CCPoem 诗词风格分析演示
"""
from poetry_style_analyzer import PoetryStyleAnalyzer

def main():
    # 初始化分析器
    analyzer = PoetryStyleAnalyzer(model_path='./BERT_CCPoem_v1')
    
    # 示例1：找相似诗句
    print("="*50)
    print("示例1：找相似诗句")
    print("="*50)
    
    query = "一行白鹭上青天"
    candidates = [
        "一行白鹭下汀洲",
        "白鹭一行飞绿野",
        "两个黄鹂鸣翠柳",
        "孤帆远影碧空尽",
        "床前明月光"
    ]
    
    results = analyzer.analyzer.find_similar_sentences(query, candidates, top_k=3)
    print(f"查询句：{query}")
    print("最相似的句子：")
    for r in results:
        print(f"  {r['sentence']} (相似度: {r['similarity']:.4f})")
    
    # 示例2：准备诗人数据（需要从你的数据库获取）
    print("\n" + "="*50)
    print("示例2：诗人风格分析")
    print("="*50)
    
    # 这里用示例数据，实际应从你的Neo4j获取
    poets_data = {
        '李白': [
            {'content': '床前明月光，疑是地上霜。举头望明月，低头思故乡。'},
            {'content': '日照香炉生紫烟，遥看瀑布挂前川。飞流直下三千尺，疑是银河落九天。'},
            {'content': '朝辞白帝彩云间，千里江陵一日还。两岸猿声啼不住，轻舟已过万重山。'}
        ],
        '杜甫': [
            {'content': '国破山河在，城春草木深。感时花溅泪，恨别鸟惊心。'},
            {'content': '两个黄鹂鸣翠柳，一行白鹭上青天。窗含西岭千秋雪，门泊东吴万里船。'},
            {'content': '好雨知时节，当春乃发生。随风潜入夜，润物细无声。'}
        ],
        '王维': [
            {'content': '空山新雨后，天气晚来秋。明月松间照，清泉石上流。'},
            {'content': '人闲桂花落，夜静春山空。月出惊山鸟，时鸣春涧中。'},
            {'content': '红豆生南国，春来发几枝。愿君多采撷，此物最相思。'}
        ]
    }
    
    # 分析诗人风格
    results = analyzer.compare_poets(poets_data)
    
    # 打印结果
    for r in results:
        print(f"\n诗人：{r['poet']}（分析{r['num_poems']}首）")
        profile = r['style_profile']
        for dim, score in profile.items():
            print(f"  {dim}: {score:.3f}")
    
    # 可视化对比
    analyzer.visualize_style_comparison(results)
    
    # 示例3：找代表作
    print("\n" + "="*50)
    print("示例3：最具代表性的诗")
    print("="*50)
    
    for poet_name, poems in poets_data.items():
        rep = analyzer.find_most_representative_poem(poet_name, poems)
        if rep:
            print(f"{poet_name}的代表作：{rep['content'][:30]}...")


if __name__ == '__main__':
    main()