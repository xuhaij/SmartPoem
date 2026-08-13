"""
AI 生成和分析接口
"""
from flask import Blueprint, jsonify, request
from services.ai_service import AIService
from services.poem_service import PoemService
import logging
from style_analysis.poetry_style_analyzer import PoetryStyleAnalyzer

logger = logging.getLogger(__name__)
ai_bp = Blueprint('ai', __name__)

ai_service = AIService()
poem_service = PoemService()
style_analyzer = PoetryStyleAnalyzer(model_path='./style_analysis/BERT_CCPoem_v1/BERT_CCPoem_v1')
# 处理 OPTIONS 预检请求的辅助函数
def handle_options():
    """处理 OPTIONS 请求"""
    return '', 200  # 只返回空响应，让 app.py 统一添加 CORS 头

@ai_bp.route('/ai/generate', methods=['POST', 'OPTIONS'])
def ai_generate_poem():
    """使用 Kimi 生成诗词"""
    # 处理 OPTIONS 预检请求
    if request.method == 'OPTIONS':
        return handle_options()
    
    data = request.json
    poet = data.get('poet', '李白')
    theme = data.get('theme', '秋思')
    form = data.get('form', '七言绝句')
    keywords = data.get('keywords', [])
    
    result = ai_service.generate_poem(poet, theme, form, keywords)
    
    if result.get('success'):
        return jsonify(result)
    else:
        return jsonify(result), 500

@ai_bp.route('/ai/complete', methods=['POST', 'OPTIONS'])
def ai_complete_line():
    """根据上句续写下句"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    data = request.json
    first_line = data.get('first_line', '')
    poet = data.get('poet', '李白')
    lines = data.get('lines', 2)
    
    if not first_line:
        return jsonify({"error": "请提供上句"}), 400
    
    result = ai_service.complete_line(first_line, poet, lines)
    
    if result.get('success'):
        return jsonify(result)
    else:
        return jsonify(result), 500

@ai_bp.route('/ai/acrostic', methods=['POST', 'OPTIONS'])
def ai_acrostic():
    """生成藏头诗"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    data = request.json
    head = data.get('head', '')
    poet = data.get('poet', '李白')
    form = data.get('form', '五言绝句')
    
    if not head:
        return jsonify({"error": "请提供藏头字"}), 400
    
    result = ai_service.generate_acrostic(head, poet, form)
    
    if result.get('success'):
        return jsonify(result)
    else:
        return jsonify(result), 500

@ai_bp.route('/ai/analyze/poem', methods=['POST', 'OPTIONS'])
def ai_analyze_poem():
    """分析诗词"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    data = request.json
    title = data.get('title', '')
    content = data.get('content', '')
    author = data.get('author', '')
    
    if not content:
        return jsonify({"error": "请提供诗词内容"}), 400
    
    result = ai_service.analyze_poem(title, content, author)
    
    if result.get('success'):
        return jsonify(result)
    else:
        return jsonify(result), 500

@ai_bp.route('/ai/analyze/poet/<poet_name>', methods=['GET', 'OPTIONS'])
def ai_analyze_poet(poet_name):
    """分析诗人风格"""
    if request.method == 'OPTIONS':
        return handle_options()

    try:
        poems = poem_service.get_poems_by_poet(poet_name)
        if not poems:
            return jsonify({"error": "诗人不存在或无作品"}), 404

        result = ai_service.analyze_poet(poet_name, poems[:5])

        if result.get('success'):
            return jsonify(result)
        else:
            return jsonify(result), 500
    except Exception as e:
        logger.error(f"分析诗人风格失败: {e}")
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/ai/analyze/style', methods=['POST', 'OPTIONS'])
def analyze_poem_style():
    """分析诗词风格 - AI智能分析"""
    if request.method == 'OPTIONS':
        return handle_options()

    data = request.json
    title = data.get('title', '')
    content = data.get('content', '')
    author = data.get('author', '')

    if not content:
        return jsonify({"error": "请提供诗词内容"}), 400

    try:
        # 调用AI服务分析风格
        result = ai_service.analyze_poem_style(title, content, author)

        if result.get('success'):
            return jsonify(result)
        else:
            return jsonify(result), 500
    except Exception as e:
        logger.error(f"分析诗词风格失败: {e}")
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/ai/balance', methods=['GET', 'OPTIONS'])
def check_balance():
    """查询 Kimi 账户余额"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    return jsonify({
        "message": "余额查询请访问 https://platform.moonshot.cn/console/balance",
        "note": "新用户有15元免费额度"
    })

@ai_bp.route('/style/analyze_poet', methods=['POST'])
def analyze_poet_style():
    """分析诗人风格"""
    data = request.json
    poet_name = data.get('poet')
    poems = data.get('poems', [])  # 从数据库获取
    
    if not poet_name or not poems:
        return jsonify({"error": "缺少参数"}), 400
    
    result = style_analyzer.analyze_poet_style(poet_name, poems)
    
    return jsonify({
        "success": True,
        "data": result
    })

@ai_bp.route('/style/compare', methods=['POST'])
def compare_poets():
    """比较多位诗人风格"""
    data = request.json
    poets_data = data.get('poets_data', {})
    
    results = style_analyzer.compare_poets(poets_data)
    
    return jsonify({
        "success": True,
        "data": results
    })

@ai_bp.route('/style/find_similar', methods=['POST'])
def find_similar_sentences():
    """找相似诗句"""
    data = request.json
    query = data.get('query')
    candidates = data.get('candidates', [])
    
    results = style_analyzer.analyzer.find_similar_sentences(query, candidates)
    
    return jsonify({
        "success": True,
        "data": results
    })