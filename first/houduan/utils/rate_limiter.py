"""
API请求限流模块
"""
import time
from flask import request, jsonify
import redis
import logging
import functools

logger = logging.getLogger(__name__)

class RateLimiter:
    """API请求限流器"""
    
    def __init__(self):
        try:
            # 连接Redis
            self.redis_client = redis.Redis(host='localhost', port=6379, db=0)
            self.redis_client.ping()
            self.enabled = True
            logger.info("[OK] Redis连接成功，限流功能已启用")
        except Exception as e:
            logger.warning(f"[FAIL] Redis连接失败，限流功能已禁用: {e}")
            self.redis_client = None
            self.enabled = False
    
    def limit(self, max_requests=60, window_seconds=60):
        """限流装饰器
        
        Args:
            max_requests: 时间窗口内最大请求数
            window_seconds: 时间窗口大小（秒）
        """
        def decorator(f):
            @functools.wraps(f)
            def wrapper(*args, **kwargs):
                if not self.enabled:
                    return f(*args, **kwargs)
                
                # 获取客户端IP
                client_ip = request.remote_addr
                
                # 生成限流键
                key = f"rate_limit:{client_ip}:{request.path}"
                
                try:
                    # 获取当前计数
                    current = self.redis_client.get(key)
                    
                    if current:
                        current = int(current)
                        if current >= max_requests:
                            return jsonify({
                                "success": False,
                                "error": "请求过于频繁，请稍后再试",
                                "error_code": "RATE_LIMIT_EXCEEDED"
                            }), 429
                        # 增加计数
                        self.redis_client.incr(key)
                    else:
                        # 首次请求，设置计数和过期时间
                        self.redis_client.setex(key, window_seconds, 1)
                except Exception as e:
                    logger.error(f"限流检查失败: {e}")
                    # 限流检查失败时，允许请求通过
                    pass
                
                return f(*args, **kwargs)
            return wrapper
        return decorator

# 创建全局限流器实例
rate_limiter = RateLimiter()