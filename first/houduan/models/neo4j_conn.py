"""
Neo4j 数据库连接管理
"""
from neo4j import GraphDatabase
import logging
import time
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD
from utils.error_handler import DatabaseError

logger = logging.getLogger(__name__)

class Neo4jConnection:
    """Neo4j 连接类"""
    
    def __init__(self, uri=None, user=None, password=None):
        self.uri = uri or NEO4J_URI
        self.user = user or NEO4J_USER
        self.password = password or NEO4J_PASSWORD
        self.driver = None
        self._connect()
    
    def _connect(self):
        """建立连接"""
        max_retries = 3
        retry_delay = 2
        
        for attempt in range(max_retries):
            try:
                # 配置连接池
                self.driver = GraphDatabase.driver(
                    self.uri, 
                    auth=(self.user, self.password),
                    max_connection_pool_size=10,
                    connection_acquisition_timeout=30,
                    max_connection_lifetime=3600
                )
                # 测试连接
                with self.driver.session() as session:
                    session.run("RETURN 1")
                logger.info("[OK] Neo4j 连接成功")
                return
            except Exception as e:
                logger.warning(f"[FAIL] Neo4j 连接尝试 {attempt + 1} 失败: {e}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    retry_delay *= 2  # 指数退避
                else:
                    logger.error(f"[FAIL] Neo4j 连接失败: {e}")
                    self.driver = None
    
    def close(self):
        """关闭连接"""
        if self.driver:
            self.driver.close()
            logger.info("Neo4j 连接已关闭")
    
    def query(self, query, parameters=None):
        """执行查询并返回结果"""
        if not self.driver:
            # 尝试重新连接
            self._connect()
            if not self.driver:
                raise DatabaseError("数据库连接失败")
        
        max_retries = 2
        retry_delay = 1
        
        for attempt in range(max_retries):
            try:
                # 直接使用默认会话，不使用SessionConfig
                with self.driver.session() as session:
                    result = session.run(query, parameters or {})
                    return [record.data() for record in result]
            except Exception as e:
                logger.error(f"查询执行失败 (尝试 {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    retry_delay *= 2
                else:
                    raise DatabaseError(f"数据库查询失败: {str(e)}")

# 全局连接实例
_db_instance = None

def get_db():
    """获取数据库连接实例（单例模式）"""
    global _db_instance
    if _db_instance is None:
        _db_instance = Neo4jConnection()
    return _db_instance

def test_connection():
    """测试数据库连接"""
    db = get_db()
    if db and db.driver:
        try:
            db.query("RETURN 1")
            return True
        except:
            return False
    return False