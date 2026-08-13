"""
格律检查接口
"""
from flask import Blueprint, jsonify, request
from services.rhyme_service import RhymeService
from services.poem_service import PoemService
import logging

logger = logging.getLogger(__name__)
rhyme_bp = Blueprint('rhyme', __name__)

rhyme_service = RhymeService()
poem_service = PoemService()

# 处理 OPTIONS 预检请求的辅助函数
def handle_options():
    """处理 OPTIONS 请求"""
    return '', 200  # 只返回空响应，让 app.py 统一添加 CORS 头

@rhyme_bp.route('/rhyme/forms', methods=['GET', 'OPTIONS'])
def get_forms():
    """获取所有支持的诗体"""
    if request.method == 'OPTIONS':
        return handle_options()
    try:
        result = rhyme_service.get_forms()
        return jsonify(result)
    except Exception as e:
        logger.error(f"获取诗体列表失败: {e}")
        return jsonify({"error": str(e)}), 500

@rhyme_bp.route('/rhyme/systems', methods=['GET', 'OPTIONS'])
def get_rhyme_systems():
    """获取支持的韵部系统"""
    if request.method == 'OPTIONS':
        return handle_options()
    try:
        result = rhyme_service.get_rhyme_systems()
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@rhyme_bp.route('/rhyme/form/<form_name>', methods=['GET', 'OPTIONS'])
def get_form_detail(form_name):
    """获取诗体详情"""
    if request.method == 'OPTIONS':
        return handle_options()
    try:
        result = rhyme_service.get_form_detail(form_name)
        if result:
            return jsonify(result)
        return jsonify({"error": "诗体不存在"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@rhyme_bp.route('/rhyme/check', methods=['POST', 'OPTIONS'])
def check_rhyme():
    """检查押韵"""
    if request.method == 'OPTIONS':
        return handle_options()
    data = request.json
    poem_lines = data.get('lines', [])
    rhyme_positions = data.get('positions', [2, 4])
    rhyme_system = data.get('rhyme_system', '平水韵')
    
    if not poem_lines:
        return jsonify({"error": "请提供诗句"}), 400
    
    # 获取每句最后一个字
    last_chars = []
    valid_lines = []
    for line in poem_lines:
        # 去除空行
        if line.strip():
            valid_lines.append(line)
            # 去除标点取最后一个字
            clean_line = ''.join(c for c in line if c not in '，。、；：？！')
            if clean_line:
                last_chars.append(clean_line[-1])
    
    # 调整押韵位置索引（从0开始）
    adjusted_positions = [i-1 for i in rhyme_positions if i <= len(valid_lines)]
    
    rhyme_checker = rhyme_service.rhyme_checker
    rhyme_checker.rhyme_system = rhyme_system
    rhyme_checker.rhyme_dict = rhyme_service.rhyme_checker.rhyme_dict
    
    result = rhyme_checker.check_rhyme(last_chars, adjusted_positions)
    
    return jsonify(result)

@rhyme_bp.route('/pingze/check', methods=['POST', 'OPTIONS'])
def check_pingze():
    """检查平仄"""
    if request.method == 'OPTIONS':
        return handle_options()
    data = request.json
    poem_lines = data.get('lines', [])
    form = data.get('form', '七言绝句')
    
    if not poem_lines:
        return jsonify({"error": "请提供诗句"}), 400
    
    # 过滤空行
    valid_lines = [line for line in poem_lines if line.strip()]
    
    result = rhyme_service.pingze_checker.check_poem_pingze(valid_lines, form)
    
    return jsonify(result)

@rhyme_bp.route('/antithesis/check', methods=['POST', 'OPTIONS'])
def check_antithesis():
    """检查对仗"""
    if request.method == 'OPTIONS':
        return handle_options()
    data = request.json
    line1 = data.get('line1', '')
    line2 = data.get('line2', '')
    
    if not line1 or not line2:
        return jsonify({"error": "请提供两句诗"}), 400
    
    result = rhyme_service.antithesis_checker.check_antithesis(line1, line2)
    
    return jsonify(result)

@rhyme_bp.route('/rhyme/suggestions', methods=['GET', 'OPTIONS'])
def get_rhyme_suggestions():
    """获取同韵部字推荐"""
    if request.method == 'OPTIONS':
        return handle_options()
    char = request.args.get('char', '')
    count = int(request.args.get('count', 10))
    
    if not char or len(char) != 1:
        return jsonify({"error": "请提供一个汉字"}), 400
    
    result = rhyme_service.rhyme_checker.get_rhyme_suggestions(char, count)
    
    return jsonify({
        "char": char,
        "suggestions": result
    })

@rhyme_bp.route('/pingze/<char>', methods=['GET', 'OPTIONS'])
def get_pingze(char):
    """查询单字平仄"""
    if request.method == 'OPTIONS':
        return handle_options()
    if not char or len(char) != 1:
        return jsonify({"error": "请提供一个汉字"}), 400
    
    result = rhyme_service.pingze_checker.get_pingze(char)
    
    return jsonify({
        "char": char,
        "pingze": result
    })

@rhyme_bp.route('/suggest/fixes', methods=['POST', 'OPTIONS'])
def suggest_fixes():
    """提供拗救建议"""
    if request.method == 'OPTIONS':
        return handle_options()
    data = request.json
    poem_lines = data.get('lines', [])
    form = data.get('form', '七言绝句')
    
    if not poem_lines:
        return jsonify({"error": "请提供诗句"}), 400
    
    valid_lines = [line for line in poem_lines if line.strip()]
    suggestions = rhyme_service.tonality_suggester.suggest_fixes(valid_lines, form)
    
    return jsonify({
        "has_issues": len(suggestions) > 0,
        "suggestions": suggestions,
        "count": len(suggestions)
    })

@rhyme_bp.route('/antithesis/examples', methods=['GET', 'OPTIONS'])
def get_antithesis_examples():
    """获取对仗范例（基于知识图谱）"""
    if request.method == 'OPTIONS':
        return handle_options()
    keyword = request.args.get('keyword', '')
    
    try:
        # 从诗词库中搜索包含关键词的对仗句
        poems = poem_service.search_poems(keyword)
        examples = []
        
        for poem in poems[:10]:
            content = poem.get('content', '')
            lines = content.split('。')
            for i in range(len(lines)-1):
                if keyword in lines[i] and lines[i+1]:
                    clean1 = ''.join(c for c in lines[i] if '\u4e00' <= c <= '\u9fff')
                    clean2 = ''.join(c for c in lines[i+1] if '\u4e00' <= c <= '\u9fff')
                    if len(clean1) == len(clean2):
                        examples.append({
                            "上句": lines[i],
                            "下句": lines[i+1],
                            "出处": poem.get('title', ''),
                            "作者": poem.get('author', '')
                        })
        
        return jsonify(examples[:10])
    except Exception as e:
        logger.error(f"获取对仗范例失败: {e}")
        return jsonify({"error": str(e)}), 500

@rhyme_bp.route('/rhyme/meter/check', methods=['POST', 'OPTIONS'])
def check_meter():
    """完整的格律检测 - 增强版，提供详细修改建议"""
    if request.method == 'OPTIONS':
        return handle_options()
    data = request.json
    poem = data.get('poem', '')
    form = data.get('form', '')

    if not poem:
        return jsonify({"error": "请提供诗词内容"}), 400

    try:
        # 使用增强的综合检查功能
        result = rhyme_service.comprehensive_check(poem, form)
        return jsonify(result)
    except Exception as e:
        logger.error(f"格律检测失败: {e}")
        return jsonify({"error": str(e)}), 500


@rhyme_bp.route('/meter/comprehensive', methods=['POST', 'OPTIONS'])
def comprehensive_meter_check():
    """综合格律检测 - 新版接口，提供更详细的分析"""
    if request.method == 'OPTIONS':
        return handle_options()

    data = request.json
    poem = data.get('poem', '')
    form = data.get('form', '')

    if not poem:
        return jsonify({"error": "请提供诗词内容"}), 400

    try:
        # 使用增强的综合检查功能
        result = rhyme_service.comprehensive_check(poem, form)
        return jsonify(result)
    except Exception as e:
        logger.error(f"综合格律检测失败: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({"error": str(e)}), 500