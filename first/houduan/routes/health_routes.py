"""
系统健康检查接口
"""
from flask import Blueprint, jsonify, request
from models.neo4j_conn import test_connection
from utils.logger import Logger
from utils.rate_limiter import rate_limiter
import time
import os

logger = Logger.get_logger(__name__)
health_bp = Blueprint('health', __name__)

@health_bp.route('/health', methods=['GET'])
@rate_limiter.limit(max_requests=60, window_seconds=60)  # 每分钟最多60次请求
def health_check():
    """系统健康检查"""
    # 记录请求信息
    Logger.log_request(logger, request)
    
    try:
        # 检查数据库连接
        db_status = test_connection()
        
        # 检查系统状态
        system_status = {
            "timestamp": time.time(),
            "uptime": os.times().elapsed,
            "python_version": os.sys.version,
            "os": os.name
        }
        
        # 构建健康检查结果
        health_status = {
            "status": "healthy" if db_status else "unhealthy",
            "services": {
                "database": "healthy" if db_status else "unhealthy",
                "api": "healthy"
            },
            "system": system_status,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # 记录响应信息
        Logger.log_response(logger, health_status, 200)
        
        return jsonify(health_status)
    except Exception as e:
        Logger.log_error(logger, e, "健康检查失败")
        return jsonify({
            "status": "unhealthy",
            "services": {
                "database": "unhealthy",
                "api": "unhealthy"
            },
            "error": str(e),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }), 500