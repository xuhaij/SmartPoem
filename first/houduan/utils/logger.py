"""
日志工具模块
"""
import logging
import os
from datetime import datetime

class Logger:
    """日志工具类"""
    
    @staticmethod
    def get_logger(name):
        """获取日志记录器"""
        logger = logging.getLogger(name)
        
        # 如果已经有处理器，直接返回
        if logger.handlers:
            return logger
        
        # 配置日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # 文件处理器
        log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(log_dir, f'{datetime.now().strftime("%Y-%m-%d")}.log')
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
        # 设置日志级别
        logger.setLevel(logging.INFO)
        
        return logger
    
    @staticmethod
    def log_request(logger, request):
        """记录请求信息"""
        logger.info(f"请求: {request.method} {request.path}")
        logger.info(f"客户端IP: {request.remote_addr}")
        # 只在POST、PUT、PATCH请求中尝试获取JSON请求体
        if request.method in ['POST', 'PUT', 'PATCH']:
            try:
                if request.json:
                    logger.info(f"请求体: {request.json}")
            except Exception:
                # 忽略JSON解析错误
                pass
        if request.args:
            logger.info(f"查询参数: {request.args}")
    
    @staticmethod
    def log_response(logger, response, status_code):
        """记录响应信息"""
        logger.info(f"响应状态码: {status_code}")
        if isinstance(response, dict):
            # 只记录成功状态，避免记录敏感信息
            if response.get('success') or 'success' not in response:
                logger.info(f"响应体: {response}")
        else:
            # 对于非字典类型的响应，只记录类型
            logger.info(f"响应类型: {type(response)}")
    
    @staticmethod
    def log_error(logger, error, context=None):
        """记录错误信息"""
        if context:
            logger.error(f"错误上下文: {context}")
        logger.error(f"错误: {str(error)}")
        import traceback
        logger.error(f"堆栈信息: {traceback.format_exc()}")