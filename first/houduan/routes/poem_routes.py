"""
诗词查询接口
"""
from flask import Blueprint, jsonify, request
from services.poem_service import PoemService
from utils.validation import Validator
from utils.logger import Logger
from utils.rate_limiter import rate_limiter

logger = Logger.get_logger(__name__)
poem_bp = Blueprint('poem', __name__)

# 创建服务实例
poem_service = PoemService()

@poem_bp.route('/test', methods=['GET'])
@rate_limiter.limit(max_requests=60, window_seconds=60)  # 每分钟最多60次请求
def test():
    """测试API是否正常"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        poets = poem_service.get_poets()
        result = {
            "status": "ok", 
            "message": "诗词API服务运行正常",
            "data_count": {
                "poets": len(poets),
                "poems": len(poem_service.search_poems("") or []),
                "images": len(poem_service.get_images())
            }
        }
        
        # 记录响应信息
        Logger.log_response(logger, result, 200)
        return jsonify(result)
    except Exception as e:
        Logger.log_error(logger, e, "测试接口失败")
        return jsonify({"success": False, "error": str(e)}), 500

@poem_bp.route('/poets', methods=['GET'])
@rate_limiter.limit(max_requests=60, window_seconds=60)  # 每分钟最多60次请求
def get_poets():
    """获取所有诗人列表"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        result = poem_service.get_poets()
        
        # 记录响应信息
        Logger.log_response(logger, result, 200)
        return jsonify(result)
    except Exception as e:
        Logger.log_error(logger, e, "获取诗人列表失败")
        return jsonify({"success": False, "error": str(e)}), 500

@poem_bp.route('/images', methods=['GET'])
@rate_limiter.limit(max_requests=60, window_seconds=60)  # 每分钟最多60次请求
def get_images():
    """获取所有意象列表"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        result = poem_service.get_images()
        
        # 记录响应信息
        Logger.log_response(logger, result, 200)
        return jsonify(result)
    except Exception as e:
        Logger.log_error(logger, e, "获取意象列表失败")
        return jsonify({"success": False, "error": str(e)}), 500

@poem_bp.route('/poems/by_poet', methods=['GET'])
@rate_limiter.limit(max_requests=60, window_seconds=60)  # 每分钟最多60次请求
def get_poems_by_poet():
    """根据诗人查询作品"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    poet = request.args.get('poet', '李白')
    try:
        poet = Validator.validate_poet_name(poet)
        result = poem_service.get_poems_by_poet(poet)
        
        # 记录响应信息
        Logger.log_response(logger, result, 200)
        return jsonify(result)
    except Exception as e:
        Logger.log_error(logger, e, "根据诗人查询作品失败")
        return jsonify({"success": False, "error": str(e)}), 400

@poem_bp.route('/poems/by_image', methods=['GET'])
@rate_limiter.limit(max_requests=60, window_seconds=60)  # 每分钟最多60次请求
def get_poems_by_image():
    """根据意象查询作品"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    image = request.args.get('image', '月')
    try:
        image = Validator.validate_image_name(image)
        result = poem_service.get_poems_by_image(image)
        
        # 记录响应信息
        Logger.log_response(logger, result, 200)
        return jsonify(result)
    except Exception as e:
        Logger.log_error(logger, e, "根据意象查询作品失败")
        return jsonify({"success": False, "error": str(e)}), 400

@poem_bp.route('/poems/search', methods=['GET'])
@rate_limiter.limit(max_requests=30, window_seconds=60)  # 每分钟最多30次请求
def search_poems():
    """搜索诗词"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    keyword = request.args.get('keyword', '')
    if not keyword:
        Logger.log_error(logger, Exception("请提供搜索关键词"), "搜索诗词失败")
        return jsonify({"success": False, "error": "请提供搜索关键词"}), 400
    if len(keyword) > 100:
        Logger.log_error(logger, Exception("搜索关键词长度不能超过100个字符"), "搜索诗词失败")
        return jsonify({"success": False, "error": "搜索关键词长度不能超过100个字符"}), 400
    try:
        result = poem_service.search_poems(keyword)
        
        # 记录响应信息
        Logger.log_response(logger, result, 200)
        return jsonify(result)
    except Exception as e:
        Logger.log_error(logger, e, "搜索诗词失败")
        return jsonify({"success": False, "error": str(e)}), 500

@poem_bp.route('/poems/random', methods=['GET'])
@rate_limiter.limit(max_requests=60, window_seconds=60)  # 每分钟最多60次请求
def random_poem():
    """随机推荐一首诗"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        result = poem_service.get_random_poem()
        
        # 记录响应信息
        Logger.log_response(logger, result, 200)
        return jsonify(result)
    except Exception as e:
        Logger.log_error(logger, e, "随机推荐诗词失败")
        return jsonify({"success": False, "error": str(e)}), 500

@poem_bp.route('/poem/<title>', methods=['GET'])
@rate_limiter.limit(max_requests=60, window_seconds=60)  # 每分钟最多60次请求
def get_poem_detail(title):
    """获取诗词详情"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        title = Validator.validate_poem_title(title)
        result = poem_service.get_poem_detail(title)
        if result:
            # 记录响应信息
            Logger.log_response(logger, result, 200)
            return jsonify(result)
        Logger.log_error(logger, Exception("诗词不存在"), "获取诗词详情失败")
        return jsonify({"success": False, "error": "诗词不存在", "title": title}), 404
    except Exception as e:
        Logger.log_error(logger, e, "获取诗词详情失败")
        return jsonify({"success": False, "error": str(e)}), 500
    
@poem_bp.route('/poems/list', methods=['GET'])   
@rate_limiter.limit(max_requests=30, window_seconds=60)  # 每分钟最多30次请求
def get_poems_list():
    """获取诗词列表（用于分析页面）"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        # 获取热门诗人
        poets = ['李白', '杜甫', '王维', '白居易', '苏轼', '李清照']
        all_poems = []
        
        for poet in poets:
            result = poem_service.get_poems_by_poet(poet)
            if result:
                # 每个诗人取前2首
                for poem in result[:2]:
                    all_poems.append({
                        "title": poem.get('title', ''),
                        "author": poet,
                        "content": poem.get('content', '')
                    })
        
        # 记录响应信息
        Logger.log_response(logger, all_poems, 200)
        return jsonify(all_poems)
    except Exception as e:
        Logger.log_error(logger, e, "获取诗词列表失败")
        return jsonify([]), 500
    
@poem_bp.route('/poems/by_tag', methods=['GET'])
@rate_limiter.limit(max_requests=30, window_seconds=60)  # 每分钟最多30次请求
def get_poems_by_tag():
    """根据标签查询诗词（支持诗人、意象、朝代、情感）"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    tag_type = request.args.get('type', '')  # poet, image, dynasty, emotion
    tag_value = request.args.get('value', '')
    
    if not tag_type or not tag_value:
        Logger.log_error(logger, Exception("请提供标签类型和值"), "按标签查询失败")
        return jsonify({"success": False, "error": "请提供标签类型和值"}), 400
    
    valid_tag_types = ['poet', 'image', 'dynasty', 'emotion']
    if tag_type not in valid_tag_types:
        Logger.log_error(logger, Exception(f"无效的标签类型，支持的类型有: {', '.join(valid_tag_types)}"), "按标签查询失败")
        return jsonify({"success": False, "error": f"无效的标签类型，支持的类型有: {', '.join(valid_tag_types)}"}), 400
    
    try:
        result = []
        
        if tag_type == 'poet':
            # 查询该诗人的所有作品
            tag_value = Validator.validate_poet_name(tag_value)
            result = poem_service.get_poems_by_poet(tag_value)
            
        elif tag_type == 'image':
            # 查询包含该意象的所有作品
            tag_value = Validator.validate_image_name(tag_value)
            result = poem_service.get_poems_by_image(tag_value)
            
        elif tag_type == 'dynasty':
            # 查询该朝代的所有作品
            if len(tag_value) > 50:
                Logger.log_error(logger, Exception("朝代名称长度不能超过50个字符"), "按标签查询失败")
                return jsonify({"success": False, "error": "朝代名称长度不能超过50个字符"}), 400
            result = poem_service.get_poems_by_dynasty(tag_value)
            
        elif tag_type == 'emotion':
            # 查询包含该情感的所有作品
            if len(tag_value) > 50:
                Logger.log_error(logger, Exception("情感标签长度不能超过50个字符"), "按标签查询失败")
                return jsonify({"success": False, "error": "情感标签长度不能超过50个字符"}), 400
            result = poem_service.get_poems_by_emotion(tag_value)
            
        # 格式化返回数据
        formatted_result = []
        for item in result:
            formatted_result.append({
                "title": item.get('title', '无题'),
                "author": item.get('author', '佚名'),
                "content": item.get('content', ''),
                "images": item.get('images', []),
                "emotions": item.get('emotions', []),
                "dynasty": item.get('dynasty', '未知')
            })
        
        # 记录响应信息
        Logger.log_response(logger, formatted_result, 200)
        return jsonify(formatted_result)
        
    except Exception as e:
        Logger.log_error(logger, e, "按标签查询失败")
        return jsonify({"success": False, "error": str(e)}), 500

@poem_bp.route('/recommendations/image/<image>', methods=['GET'])
@rate_limiter.limit(max_requests=30, window_seconds=60)  # 每分钟最多30次请求
def get_recommendations_by_image(image):
    """基于意象推荐诗词"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        image = Validator.validate_image_name(image)
        limit = int(request.args.get('limit', 10))
        if limit < 1 or limit > 50:
            limit = 10
        
        result = poem_service.get_recommendations_by_image(image, limit)
        
        # 格式化返回数据
        formatted_result = []
        for item in result:
            formatted_result.append({
                "title": item.get('title', '无题'),
                "author": item.get('author', '佚名'),
                "content": item.get('content', ''),
                "images": item.get('images', [])
            })
        
        # 记录响应信息
        Logger.log_response(logger, formatted_result, 200)
        return jsonify(formatted_result)
    except Exception as e:
        Logger.log_error(logger, e, "基于意象推荐失败")
        return jsonify({"success": False, "error": str(e)}), 500

@poem_bp.route('/recommendations/poet/<poet>', methods=['GET'])
@rate_limiter.limit(max_requests=30, window_seconds=60)  # 每分钟最多30次请求
def get_recommendations_by_poet(poet):
    """基于诗人推荐诗词"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        poet = Validator.validate_poet_name(poet)
        limit = int(request.args.get('limit', 10))
        if limit < 1 or limit > 50:
            limit = 10
        
        result = poem_service.get_recommendations_by_poet(poet, limit)
        
        # 格式化返回数据
        formatted_result = []
        for item in result:
            formatted_result.append({
                "title": item.get('title', '无题'),
                "author": item.get('author', '佚名'),
                "content": item.get('content', ''),
                "images": item.get('images', [])
            })
        
        # 记录响应信息
        Logger.log_response(logger, formatted_result, 200)
        return jsonify(formatted_result)
    except Exception as e:
        Logger.log_error(logger, e, "基于诗人推荐失败")
        return jsonify({"success": False, "error": str(e)}), 500

@poem_bp.route('/recommendations/style/<style>', methods=['GET'])
@rate_limiter.limit(max_requests=30, window_seconds=60)  # 每分钟最多30次请求
def get_recommendations_by_style(style):
    """基于风格推荐诗词"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        limit = int(request.args.get('limit', 10))
        if limit < 1 or limit > 50:
            limit = 10
        
        result = poem_service.get_recommendations_by_style(style, limit)
        
        # 格式化返回数据
        formatted_result = []
        for item in result:
            formatted_result.append({
                "title": item.get('title', '无题'),
                "author": item.get('author', '佚名'),
                "content": item.get('content', ''),
                "images": item.get('images', [])
            })
        
        # 记录响应信息
        Logger.log_response(logger, formatted_result, 200)
        return jsonify(formatted_result)
    except Exception as e:
        Logger.log_error(logger, e, "基于风格推荐失败")
        return jsonify({"success": False, "error": str(e)}), 500

@poem_bp.route('/poems/all', methods=['GET'])
@rate_limiter.limit(max_requests=10, window_seconds=60)  # 每分钟最多10次请求
def get_all_poems():
    """获取所有古诗"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        result = poem_service.get_all_poems()
        
        # 格式化返回数据
        formatted_result = []
        for item in result:
            formatted_result.append({
                "title": item.get('title', '无题'),
                "author": item.get('author', '佚名'),
                "content": item.get('content', ''),
                "images": item.get('images', [])
            })
        
        # 记录响应信息
        Logger.log_response(logger, formatted_result, 200)
        return jsonify(formatted_result)
    except Exception as e:
        Logger.log_error(logger, e, "获取所有古诗失败")
        return jsonify({"success": False, "error": str(e)}), 500