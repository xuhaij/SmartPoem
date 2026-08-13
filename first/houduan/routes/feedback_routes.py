"""
用户反馈接口
"""
from flask import Blueprint, jsonify, request
from services.feedback_service import FeedbackService
from utils.logger import Logger
from utils.rate_limiter import rate_limiter

logger = Logger.get_logger(__name__)
feedback_bp = Blueprint('feedback', __name__)

# 创建服务实例
feedback_service = FeedbackService()

# 处理 OPTIONS 预检请求的辅助函数
def handle_options():
    """处理 OPTIONS 请求"""
    return '', 200  # 只返回空响应，让 app.py 统一添加 CORS 头

@feedback_bp.route('/feedback', methods=['POST', 'OPTIONS'])
def create_feedback():
    """创建反馈"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    # 记录请求信息
    Logger.log_request(logger, request)
    
    data = request.json
    if not data:
        Logger.log_error(logger, Exception("请求数据不能为空"), "创建反馈失败")
        return jsonify({"success": False, "error": "请求数据不能为空"}), 400
    
    try:
        # 验证必要字段
        content = data.get('content', '')
        if not content:
            Logger.log_error(logger, Exception("反馈内容不能为空"), "创建反馈失败")
            return jsonify({"success": False, "error": "反馈内容不能为空"}), 400
        
        # 验证反馈类型
        feedback_type = data.get('type', 'general')
        valid_types = ['bug', 'suggestion', 'praise', 'general']
        if feedback_type not in valid_types:
            Logger.log_error(logger, Exception(f"无效的反馈类型，支持的类型有: {', '.join(valid_types)}"), "创建反馈失败")
            return jsonify({"success": False, "error": f"无效的反馈类型，支持的类型有: {', '.join(valid_types)}"}), 400
        
        # 验证评分
        rating = data.get('rating', 5)
        if not isinstance(rating, int) or rating < 1 or rating > 5:
            Logger.log_error(logger, Exception("评分必须是1-5之间的整数"), "创建反馈失败")
            return jsonify({"success": False, "error": "评分必须是1-5之间的整数"}), 400
        
        result = feedback_service.create_feedback(data)
        
        if result.get('success'):
            # 记录响应信息
            Logger.log_response(logger, result, 200)
            return jsonify({"success": True, "message": "反馈提交成功", "feedback_id": result.get('feedback_id')})
        else:
            Logger.log_error(logger, Exception(result.get('error')), "创建反馈失败")
            return jsonify({"success": False, "error": result.get('error')}), 500
            
    except Exception as e:
        Logger.log_error(logger, e, "创建反馈失败")
        return jsonify({"success": False, "error": str(e)}), 500

@feedback_bp.route('/feedback/list', methods=['GET', 'OPTIONS'])
@rate_limiter.limit(max_requests=30, window_seconds=60)  # 每分钟最多30次请求
def get_feedbacks():
    """获取反馈列表"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        limit = int(request.args.get('limit', 50))
        if limit < 1 or limit > 100:
            limit = 50
        
        result = feedback_service.get_feedbacks(limit)
        
        # 记录响应信息
        Logger.log_response(logger, result, 200)
        return jsonify(result)
    except Exception as e:
        Logger.log_error(logger, e, "获取反馈列表失败")
        return jsonify([]), 500

@feedback_bp.route('/feedback/<feedback_id>', methods=['GET', 'OPTIONS'])
@rate_limiter.limit(max_requests=60, window_seconds=60)  # 每分钟最多60次请求
def get_feedback(feedback_id):
    """根据ID获取反馈"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        result = feedback_service.get_feedback_by_id(feedback_id)
        if result:
            # 记录响应信息
            Logger.log_response(logger, result, 200)
            return jsonify(result)
        else:
            Logger.log_error(logger, Exception("反馈不存在"), "获取反馈失败")
            return jsonify({"success": False, "error": "反馈不存在"}), 404
    except Exception as e:
        Logger.log_error(logger, e, "获取反馈失败")
        return jsonify({"success": False, "error": str(e)}), 500

@feedback_bp.route('/feedback/stats', methods=['GET', 'OPTIONS'])
@rate_limiter.limit(max_requests=30, window_seconds=60)  # 每分钟最多30次请求
def get_feedback_stats():
    """获取反馈统计信息"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        result = feedback_service.get_feedback_stats()
        
        # 记录响应信息
        Logger.log_response(logger, result, 200)
        return jsonify(result)
    except Exception as e:
        Logger.log_error(logger, e, "获取反馈统计失败")
        return jsonify({"success": False, "error": str(e)}), 500
