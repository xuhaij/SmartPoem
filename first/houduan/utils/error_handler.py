"""
全局错误处理模块
"""
from flask import jsonify
import logging

logger = logging.getLogger(__name__)

class APIError(Exception):
    """API错误基类"""
    def __init__(self, message, status_code=400, error_code=None):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(self.message)

class DatabaseError(APIError):
    """数据库错误"""
    def __init__(self, message, error_code="DATABASE_ERROR"):
        super().__init__(message, 500, error_code)

class APIKeyError(APIError):
    """API密钥错误"""
    def __init__(self, message, error_code="API_KEY_ERROR"):
        super().__init__(message, 401, error_code)

class ValidationError(APIError):
    """参数验证错误"""
    def __init__(self, message, error_code="VALIDATION_ERROR"):
        super().__init__(message, 400, error_code)

def register_error_handlers(app):
    """注册全局错误处理器"""
    
    @app.errorhandler(APIError)
    def handle_api_error(error):
        logger.error(f"API错误: {error.message}, 错误码: {error.error_code}")
        response = jsonify({
            "success": False,
            "error": error.message,
            "error_code": error.error_code
        })
        response.status_code = error.status_code
        return response
    
    @app.errorhandler(404)
    def handle_not_found(error):
        logger.error("404错误: 资源不存在")
        response = jsonify({
            "success": False,
            "error": "资源不存在",
            "error_code": "NOT_FOUND"
        })
        response.status_code = 404
        return response
    
    @app.errorhandler(500)
    def handle_internal_error(error):
        logger.error(f"500错误: {str(error)}")
        response = jsonify({
            "success": False,
            "error": "服务器内部错误",
            "error_code": "INTERNAL_ERROR"
        })
        response.status_code = 500
        return response
    
    @app.errorhandler(Exception)
    def handle_generic_error(error):
        logger.error(f"未处理的错误: {str(error)}")
        response = jsonify({
            "success": False,
            "error": "未知错误",
            "error_code": "UNKNOWN_ERROR"
        })
        response.status_code = 500
        return response