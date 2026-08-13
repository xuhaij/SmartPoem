"""
诗词创作辅助系统 - 主入口
"""
from flask import Flask
from flask_cors import CORS
import logging
import sys
import os


# 添加当前目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def create_app():
    app = Flask(__name__)
    
    # 只保留这一份 CORS 配置
    CORS(app, resources={
        r"/api/*": {
            "origins": ["http://localhost:7000", "http://127.0.0.1:7000", "http://localhost:8080", "http://127.0.0.1:8080", "http://localhost:8081", "http://127.0.0.1:8081"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization", "X-Requested-With"],
            "supports_credentials": True
        }
    })
    
    # 注册错误处理器
    from utils.error_handler import register_error_handlers
    register_error_handlers(app)
    
    register_blueprints(app)
    return app

def register_blueprints(app):
    """注册所有路由蓝图"""
    from routes.poem_routes import poem_bp
    from routes.stats_routes import stats_bp
    from routes.assistant_routes import assistant_bp
    from routes.ai_routes import ai_bp
    from routes.rhyme_routes import rhyme_bp
    from routes.feedback_routes import feedback_bp
    from routes.portfolio_routes import portfolio_bp
    from routes.health_routes import health_bp
    
    app.register_blueprint(poem_bp, url_prefix='/api')
    app.register_blueprint(stats_bp, url_prefix='/api')
    app.register_blueprint(assistant_bp, url_prefix='/api')
    app.register_blueprint(ai_bp, url_prefix='/api')
    app.register_blueprint(rhyme_bp, url_prefix='/api')
    app.register_blueprint(feedback_bp, url_prefix='/api')
    app.register_blueprint(portfolio_bp, url_prefix='/api')
    app.register_blueprint(health_bp)  # 健康检查不需要前缀
    
    logger.info("[OK] 所有蓝图注册完成")

def test_connections(app):
    """测试各种连接"""
    from models.neo4j_conn import test_connection
    from models.neo4j_conn import get_db
    
    with app.app_context():
        if test_connection():
            logger.info("[OK] Neo4j 连接成功")
            
            # 显示统计数据
            db = get_db()
            try:
                stats = db.query("""
                    MATCH (p:Poet) WITH COUNT(p) AS poet_count
                    MATCH (po:Poem) WITH poet_count, COUNT(po) AS poem_count
                    MATCH (i:Image) WITH poet_count, poem_count, COUNT(i) AS image_count
                    RETURN poet_count, poem_count, image_count
                """)
                if stats:
                    logger.info(f"[STATS] 数据库统计：{stats[0]['poet_count']} 位诗人，"
                                f"{stats[0]['poem_count']} 首诗，"
                                f"{stats[0]['image_count']} 个意象")
            except Exception as e:
                logger.warning(f"⚠️ 无法获取数据库统计: {e}")
        else:
            logger.warning("⚠️ Neo4j 连接失败，请检查配置")

if __name__ == '__main__':
    app = create_app()
    
    # 测试连接
    test_connections(app)
    
    print("\n" + "="*50)
    print("[START] 诗词创作辅助系统 API 服务")
    print("="*50)
    print("\n[API] 可用的接口：")
    print("  GET /health                        - 系统健康检查")
    print("  GET /api/test                    - 测试连接")
    print("  GET /api/poets                    - 获取诗人列表")
    print("  GET /api/images                    - 获取意象列表")
    print("  GET /api/poems/by_poet?poet=李白    - 按诗人查询")
    print("  GET /api/poems/by_image?image=月    - 按意象查询")
    print("  GET /api/poems/random               - 随机推荐")
    print("  GET /api/poem/<title>               - 诗词详情")
    print("  POST /api/ai/generate               - AI生成诗词")
    print("  POST /api/ai/complete                - 诗句续写")
    print("  POST /api/ai/acrostic                 - 藏头诗")
    print("  POST /api/ai/analyze/poem           - AI分析诗词")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5001)