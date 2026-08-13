# Test BERT-CCPoem
from .poetry_style_analyzer import PoetryStyleAnalyzer

# 测试诗词
test_poems = [
    {
        "poem": "床前明月光\n疑是地上霜\n举头望明月\n低头思故乡",
        "poet": "李白"
    },
    {
        "poem": "春眠不觉晓\n处处闻啼鸟\n夜来风雨声\n花落知多少",
        "poet": "孟浩然"
    },
    {
        "poem": "锄禾日当午\n汗滴禾下土\n谁知盘中餐\n粒粒皆辛苦",
        "poet": "李绅"
    }
]

def test_style_analyzer():
    """测试风格分析器"""
    print("=== 测试诗词风格分析器 ===")
    
    try:
        analyzer = PoetryStyleAnalyzer()
        print("[OK] 分析器初始化成功")
        
        for i, test_case in enumerate(test_poems):
            print(f"\n--- 测试用例 {i+1} ---")
            print(f"诗人: {test_case['poet']}")
            print(f"诗词:\n{test_case['poem']}")
            
            result = analyzer.analyze_style(test_case['poem'], test_case['poet'])
            print("\n分析结果:")
            print(f"风格分析: {result['style']}")
            print(f"格律检测: {result['meter']}")
            print(f"特征提取: {result['features']}")
            
        print("\n=== 测试完成 ===")
        return True
    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        return False

if __name__ == "__main__":
    test_style_analyzer()
