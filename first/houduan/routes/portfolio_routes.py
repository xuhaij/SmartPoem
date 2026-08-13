"""
个人作品集接口
"""
from flask import Blueprint, jsonify, request
from services.portfolio_service import PortfolioService
from utils.logger import Logger
from utils.rate_limiter import rate_limiter

logger = Logger.get_logger(__name__)
portfolio_bp = Blueprint('portfolio', __name__)

# 创建服务实例
portfolio_service = PortfolioService()

# 处理 OPTIONS 预检请求的辅助函数
def handle_options():
    """处理 OPTIONS 请求"""
    return '', 200  # 只返回空响应，让 app.py 统一添加 CORS 头

@portfolio_bp.route('/portfolio', methods=['POST', 'OPTIONS'])
def create_portfolio():
    """创建作品集"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    # 记录请求信息
    Logger.log_request(logger, request)
    
    data = request.json
    if not data:
        Logger.log_error(logger, Exception("请求数据不能为空"), "创建作品集失败")
        return jsonify({"success": False, "error": "请求数据不能为空"}), 400
    
    try:
        # 获取用户ID（这里简化处理，实际应该从认证中获取）
        user_id = data.get('user_id', 'default_user')
        
        # 验证必要字段
        title = data.get('title', '')
        if not title:
            Logger.log_error(logger, Exception("作品集标题不能为空"), "创建作品集失败")
            return jsonify({"success": False, "error": "作品集标题不能为空"}), 400
        
        result = portfolio_service.create_portfolio(user_id, data)
        
        if result.get('success'):
            # 记录响应信息
            Logger.log_response(logger, result, 200)
            return jsonify({"success": True, "message": "作品集创建成功", "portfolio_id": result.get('portfolio_id')})
        else:
            Logger.log_error(logger, Exception(result.get('error')), "创建作品集失败")
            return jsonify({"success": False, "error": result.get('error')}), 500
            
    except Exception as e:
        Logger.log_error(logger, e, "创建作品集失败")
        return jsonify({"success": False, "error": str(e)}), 500

@portfolio_bp.route('/portfolio/<portfolio_id>/poems', methods=['POST', 'OPTIONS'])
def add_poem_to_portfolio(portfolio_id):
    """向作品集添加诗词"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    # 记录请求信息
    Logger.log_request(logger, request)
    
    data = request.json
    if not data:
        Logger.log_error(logger, Exception("请求数据不能为空"), "添加诗词失败")
        return jsonify({"success": False, "error": "请求数据不能为空"}), 400
    
    try:
        # 验证必要字段
        content = data.get('content', '')
        if not content:
            Logger.log_error(logger, Exception("诗词内容不能为空"), "添加诗词失败")
            return jsonify({"success": False, "error": "诗词内容不能为空"}), 400
        
        result = portfolio_service.add_poem_to_portfolio(portfolio_id, data)
        
        if result.get('success'):
            # 记录响应信息
            Logger.log_response(logger, result, 200)
            return jsonify({"success": True, "message": "诗词添加成功", "poem_item_id": result.get('poem_item_id')})
        else:
            Logger.log_error(logger, Exception(result.get('error')), "添加诗词失败")
            return jsonify({"success": False, "error": result.get('error')}), 500
            
    except Exception as e:
        Logger.log_error(logger, e, "添加诗词失败")
        return jsonify({"success": False, "error": str(e)}), 500

@portfolio_bp.route('/portfolios/<user_id>', methods=['GET', 'OPTIONS'])
@rate_limiter.limit(max_requests=30, window_seconds=60)  # 每分钟最多30次请求
def get_portfolios(user_id):
    """获取用户的所有作品集"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        result = portfolio_service.get_portfolios_by_user(user_id)
        
        # 记录响应信息
        Logger.log_response(logger, result, 200)
        return jsonify(result)
    except Exception as e:
        Logger.log_error(logger, e, "获取作品集列表失败")
        return jsonify([]), 500

@portfolio_bp.route('/portfolio/<portfolio_id>', methods=['GET', 'OPTIONS'])
@rate_limiter.limit(max_requests=60, window_seconds=60)  # 每分钟最多60次请求
def get_portfolio_detail(portfolio_id):
    """获取作品集详情"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        result = portfolio_service.get_portfolio_detail(portfolio_id)
        if result:
            # 记录响应信息
            Logger.log_response(logger, result, 200)
            return jsonify(result)
        else:
            Logger.log_error(logger, Exception("作品集不存在"), "获取作品集详情失败")
            return jsonify({"success": False, "error": "作品集不存在"}), 404
    except Exception as e:
        Logger.log_error(logger, e, "获取作品集详情失败")
        return jsonify({"success": False, "error": str(e)}), 500

@portfolio_bp.route('/portfolio/<portfolio_id>', methods=['PUT', 'OPTIONS'])
def update_portfolio(portfolio_id):
    """更新作品集信息"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    # 记录请求信息
    Logger.log_request(logger, request)
    
    data = request.json
    if not data:
        Logger.log_error(logger, Exception("请求数据不能为空"), "更新作品集失败")
        return jsonify({"success": False, "error": "请求数据不能为空"}), 400
    
    try:
        # 验证必要字段
        title = data.get('title', '')
        if not title:
            Logger.log_error(logger, Exception("作品集标题不能为空"), "更新作品集失败")
            return jsonify({"success": False, "error": "作品集标题不能为空"}), 400
        
        result = portfolio_service.update_portfolio(portfolio_id, data)
        
        if result.get('success'):
            # 记录响应信息
            Logger.log_response(logger, result, 200)
            return jsonify({"success": True, "message": "作品集更新成功"})
        else:
            Logger.log_error(logger, Exception(result.get('error')), "更新作品集失败")
            return jsonify({"success": False, "error": result.get('error')}), 500
            
    except Exception as e:
        Logger.log_error(logger, e, "更新作品集失败")
        return jsonify({"success": False, "error": str(e)}), 500

@portfolio_bp.route('/portfolio/<portfolio_id>', methods=['DELETE', 'OPTIONS'])
def delete_portfolio(portfolio_id):
    """删除作品集"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        result = portfolio_service.delete_portfolio(portfolio_id)
        
        if result.get('success'):
            # 记录响应信息
            Logger.log_response(logger, result, 200)
            return jsonify({"success": True, "message": "作品集删除成功"})
        else:
            Logger.log_error(logger, Exception(result.get('error')), "删除作品集失败")
            return jsonify({"success": False, "error": result.get('error')}), 500
            
    except Exception as e:
        Logger.log_error(logger, e, "删除作品集失败")
        return jsonify({"success": False, "error": str(e)}), 500

@portfolio_bp.route('/portfolio/poem/<poem_item_id>', methods=['DELETE', 'OPTIONS'])
def remove_poem_from_portfolio(poem_item_id):
    """从作品集移除诗词"""
    if request.method == 'OPTIONS':
        return handle_options()
    
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        result = portfolio_service.remove_poem_from_portfolio(poem_item_id)
        
        if result.get('success'):
            # 记录响应信息
            Logger.log_response(logger, result, 200)
            return jsonify({"success": True, "message": "诗词移除成功"})
        else:
            Logger.log_error(logger, Exception(result.get('error')), "移除诗词失败")
            return jsonify({"success": False, "error": result.get('error')}), 500
            
    except Exception as e:
        Logger.log_error(logger, e, "移除诗词失败")
        return jsonify({"success": False, "error": str(e)}), 500
