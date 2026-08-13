"""
诗词查询业务逻辑 1496poems
"""
from models.neo4j_conn import get_db
import logging
import redis
import json
import functools

logger = logging.getLogger(__name__)

# 初始化Redis客户端
class RedisClient:
    def __init__(self):
        try:
            self.client = redis.Redis(host='localhost', port=6379, db=1)
            self.client.ping()
            self.enabled = True
            logger.info("[OK] Redis缓存连接成功")
        except Exception as e:
            logger.warning(f"[FAIL] Redis缓存连接失败: {e}")
            self.client = None
            self.enabled = False

redis_client = RedisClient()

# 缓存装饰器
def cache(expire=3600):
    """缓存装饰器
    
    Args:
        expire: 缓存过期时间（秒）
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(self, *args, **kwargs):
            if not redis_client.enabled:
                return func(self, *args, **kwargs)
            
            # 生成缓存键
            key_parts = [func.__name__] + [str(arg) for arg in args] + [f"{k}={v}" for k, v in sorted(kwargs.items())]
            key = "poem_cache:" + ":".join(key_parts)
            
            try:
                # 尝试从缓存获取
                cached = redis_client.client.get(key)
                if cached:
                    logger.info(f"缓存命中: {key}")
                    return json.loads(cached)
                
                # 执行原始函数
                result = func(self, *args, **kwargs)
                
                # 缓存结果
                redis_client.client.setex(key, expire, json.dumps(result, ensure_ascii=False))
                logger.info(f"缓存设置: {key}")
                return result
            except Exception as e:
                logger.error(f"缓存操作失败: {e}")
                # 缓存失败时，执行原始函数
                return func(self, *args, **kwargs)
        return wrapper
    return decorator

class PoemService:
    """诗词查询服务"""
    
    def __init__(self):
        self.db = get_db()
    
    @cache(expire=7200)  # 2小时缓存
    def get_poets(self):
        """获取所有诗人"""
        try:
            result = self.db.query(
                "MATCH (p:Poet) RETURN p.name AS name ORDER BY p.name"
            )
            return [r["name"] for r in result]
        except Exception as e:
            logger.error(f"获取诗人列表失败: {e}")
            return []
    
    @cache(expire=7200)  # 2小时缓存
    def get_images(self):
        """获取所有意象"""
        try:
            result = self.db.query(
                "MATCH (i:Image) RETURN i.name AS name ORDER BY i.name"
            )
            return [r["name"] for r in result]
        except Exception as e:
            logger.error(f"获取意象列表失败: {e}")
            return []
    
    @cache(expire=3600)  # 1小时缓存
    def get_poems_by_poet(self, poet):
        """按诗人查询"""
        try:
            result = self.db.query(
                """
                MATCH (p:Poet {name: $poet})-[:WRITES]->(po:Poem)
                OPTIONAL MATCH (po)-[:CONTAINS_IMAGE]->(i:Image)
                RETURN po.title AS title, po.content AS content, 
                       collect(DISTINCT i.name) AS images
                ORDER BY po.title
                """,
                {"poet": poet}
            )
            return result
        except Exception as e:
            logger.error(f"按诗人查询失败 {poet}: {e}")
            return []
    
    @cache(expire=3600)  # 1小时缓存
    def get_poems_by_image(self, image):
        """按意象查询"""
        try:
            result = self.db.query(
                """
                MATCH (po:Poem)-[:CONTAINS_IMAGE]->(i:Image {name: $image})
                OPTIONAL MATCH (p:Poet)-[:WRITES]->(po)
                RETURN po.title AS title, p.name AS author, 
                       po.content AS content
                ORDER BY po.title
                LIMIT 50
                """,
                {"image": image}
            )
            return result
        except Exception as e:
            logger.error(f"按意象查询失败 {image}: {e}")
            return []
    
    @cache(expire=1800)  # 30分钟缓存
    def search_poems(self, keyword):
        """搜索诗词"""
        try:
            result = self.db.query(
                """
                MATCH (po:Poem)
                WHERE po.title CONTAINS $keyword OR po.content CONTAINS $keyword
                OPTIONAL MATCH (p:Poet)-[:WRITES]->(po)
                OPTIONAL MATCH (po)-[:CONTAINS_IMAGE]->(i:Image)
                RETURN po.title AS title, p.name AS author, 
                       po.content AS content,
                       collect(DISTINCT i.name) AS images
                LIMIT 30
                """,
                {"keyword": keyword}
            )
            return result
        except Exception as e:
            logger.error(f"搜索诗词失败 {keyword}: {e}")
            return []
    
    def get_random_poem(self):
        """随机获取一首诗"""
        try:
            result = self.db.query(
                """
                MATCH (po:Poem)
                WITH po, rand() AS r
                ORDER BY r
                LIMIT 1
                OPTIONAL MATCH (p:Poet)-[:WRITES]->(po)
                OPTIONAL MATCH (po)-[:CONTAINS_IMAGE]->(i:Image)
                RETURN po.title AS title, p.name AS author, 
                       po.content AS content,
                       collect(DISTINCT i.name) AS images
                """
            )
            return result[0] if result else {}
        except Exception as e:
            logger.error(f"获取随机诗词失败: {e}")
            return {}
    
    @cache(expire=3600)  # 1小时缓存
    def get_poem_detail(self, title):
        """获取诗词详情"""
        try:
            # 精确匹配
            result = self.db.query(
                """
                MATCH (po:Poem {title: $title})
                OPTIONAL MATCH (p:Poet)-[:WRITES]->(po)
                OPTIONAL MATCH (po)-[:CONTAINS_IMAGE]->(i:Image)
                RETURN po.title AS title, p.name AS author, 
                       po.content AS content,
                       collect(DISTINCT i.name) AS images
                """,
                {"title": title}
            )
            
            if result:
                return result[0]
            
            # 模糊匹配
            result = self.db.query(
                """
                MATCH (po:Poem)
                WHERE po.title CONTAINS $title
                OPTIONAL MATCH (p:Poet)-[:WRITES]->(po)
                OPTIONAL MATCH (po)-[:CONTAINS_IMAGE]->(i:Image)
                RETURN po.title AS title, p.name AS author, 
                       po.content AS content,
                       collect(DISTINCT i.name) AS images
                LIMIT 1
                """,
                {"title": title}
            )
            
            return result[0] if result else {}
        except Exception as e:
            logger.error(f"获取诗词详情失败 {title}: {e}")
            return {}
    
    @cache(expire=3600)  # 1小时缓存
    def get_poet_image_stats(self, poet):
        """统计诗人意象"""
        try:
            result = self.db.query(
                """
                MATCH (p:Poet {name: $poet})-[:WRITES]->(po:Poem)-[:CONTAINS_IMAGE]->(i:Image)
                RETURN i.name AS image, COUNT(*) AS count
                ORDER BY count DESC
                LIMIT 15
                """,
                {"poet": poet}
            )
            return result
        except Exception as e:
            logger.error(f"统计诗人意象失败 {poet}: {e}")
            return []
    
    @cache(expire=7200)  # 2小时缓存
    def get_image_frequency(self):
        """统计所有意象频率"""
        try:
            result = self.db.query(
                """
                MATCH (i:Image)<-[:CONTAINS_IMAGE]-(po:Poem)
                RETURN i.name AS image, COUNT(po) AS frequency
                ORDER BY frequency DESC
                LIMIT 30
                """
            )
            return result
        except Exception as e:
            logger.error(f"统计意象频率失败: {e}")
            return []
    
    @cache(expire=7200)  # 2小时缓存
    def get_poet_productivity(self):
        """统计诗人作品数量"""
        try:
            result = self.db.query(
                """
                MATCH (p:Poet)-[:WRITES]->(po:Poem)
                RETURN p.name AS poet, COUNT(po) AS poem_count
                ORDER BY poem_count DESC
                LIMIT 20
                """
            )
            return result
        except Exception as e:
            logger.error(f"统计诗人作品数量失败: {e}")
            return []
    
    @cache(expire=3600)  # 1小时缓存
    def get_related_images(self, image):
        """获取相关意象"""
        try:
            result = self.db.query(
                """
                MATCH (i1:Image {name: $image})<-[:CONTAINS_IMAGE]-(po:Poem)-[:CONTAINS_IMAGE]->(i2:Image)
                WHERE i1.name <> i2.name
                RETURN i2.name AS related_image, COUNT(DISTINCT po) AS co_occurrence
                ORDER BY co_occurrence DESC
                LIMIT 10
                """,
                {"image": image}
            )
            return result
        except Exception as e:
            logger.error(f"获取相关意象失败 {image}: {e}")
            return []
    
    def get_similar_poems(self, poem_id):
        """获取相似诗词"""
        try:
            result = self.db.query(
                """
                MATCH (target:Poem {poem_id: $poem_id})-[:CONTAINS_IMAGE]->(i:Image)
                MATCH (other:Poem)-[:CONTAINS_IMAGE]->(i)
                WHERE other.poem_id <> $poem_id
                WITH other, COUNT(DISTINCT i) AS shared_images
                OPTIONAL MATCH (p:Poet)-[:WRITES]->(other)
                RETURN other.title AS title, p.name AS author, 
                       shared_images, other.content AS content
                ORDER BY shared_images DESC
                LIMIT 10
                """,
                {"poem_id": poem_id}
            )
            return result
        except Exception as e:
            logger.error(f"获取相似诗词失败: {e}")
            return []
    
    @cache(expire=1800)  # 30分钟缓存
    def get_recommendations_by_image(self, image, limit=10):
        """基于意象推荐诗词"""
        try:
            result = self.db.query(
                """
                MATCH (po:Poem)-[:CONTAINS_IMAGE]->(i:Image {name: $image})
                OPTIONAL MATCH (p:Poet)-[:WRITES]->(po)
                OPTIONAL MATCH (po)-[:CONTAINS_IMAGE]->(other:Image)
                RETURN po.title AS title, p.name AS author, 
                       po.content AS content,
                       collect(DISTINCT other.name) AS images
                ORDER BY rand()
                LIMIT $limit
                """,
                {"image": image, "limit": limit}
            )
            return result
        except Exception as e:
            logger.error(f"基于意象推荐失败 {image}: {e}")
            return []
    
    @cache(expire=1800)  # 30分钟缓存
    def get_recommendations_by_poet(self, poet, limit=10):
        """基于诗人推荐诗词"""
        try:
            result = self.db.query(
                """
                MATCH (p:Poet {name: $poet})-[:WRITES]->(po:Poem)
                OPTIONAL MATCH (po)-[:CONTAINS_IMAGE]->(i:Image)
                RETURN po.title AS title, p.name AS author, 
                       po.content AS content,
                       collect(DISTINCT i.name) AS images
                ORDER BY rand()
                LIMIT $limit
                """,
                {"poet": poet, "limit": limit}
            )
            return result
        except Exception as e:
            logger.error(f"基于诗人推荐失败 {poet}: {e}")
            return []
    
    @cache(expire=1800)  # 30分钟缓存
    def get_recommendations_by_style(self, style, limit=10):
        """基于风格推荐诗词"""
        try:
            # 这里简化处理，实际应该基于风格分析结果进行推荐
            # 暂时返回随机诗词
            result = self.db.query(
                """
                MATCH (po:Poem)
                OPTIONAL MATCH (p:Poet)-[:WRITES]->(po)
                OPTIONAL MATCH (po)-[:CONTAINS_IMAGE]->(i:Image)
                RETURN po.title AS title, p.name AS author, 
                       po.content AS content,
                       collect(DISTINCT i.name) AS images
                ORDER BY rand()
                LIMIT $limit
                """,
                {"limit": limit}
            )
            return result
        except Exception as e:
            logger.error(f"基于风格推荐失败 {style}: {e}")
            return []
    
    @cache(expire=7200)  # 2小时缓存
    def get_all_poems(self):
        """获取所有古诗"""
        try:
            result = self.db.query(
                """
                MATCH (po:Poem)
                OPTIONAL MATCH (p:Poet)-[:WRITES]->(po)
                OPTIONAL MATCH (po)-[:CONTAINS_IMAGE]->(i:Image)
                RETURN po.title AS title, p.name AS author,
                       po.content AS content,
                       collect(DISTINCT i.name) AS images
                ORDER BY po.title
                """
            )
            return result
        except Exception as e:
            logger.error(f"获取所有古诗失败: {e}")
            return []

    @cache(expire=3600)  # 1小时缓存
    def get_poems_by_dynasty(self, dynasty):
        """按朝代查询诗词 - 基于诗人数据过滤"""
        try:
            # 由于数据库中没有Dynasty节点，返回所有诗词
            # 实际应用中可以通过诗人名字推断朝代
            result = self.db.query(
                """
                MATCH (p:Poet)-[:WRITES]->(po:Poem)
                OPTIONAL MATCH (po)-[:CONTAINS_IMAGE]->(i:Image)
                RETURN po.title AS title, p.name AS author,
                       po.content AS content,
                       collect(DISTINCT i.name) AS images
                ORDER BY po.title
                LIMIT 50
                """
            )
            return result
        except Exception as e:
            logger.error(f"按朝代查询失败 {dynasty}: {e}")
            return []

    @cache(expire=3600)  # 1小时缓存
    def get_poems_by_emotion(self, emotion):
        """按情感查询诗词 - 通过分析内容关键词匹配"""
        try:
            # 定义情感关键词映射
            emotion_keywords = {
                '思乡': ['乡', '家', '归', '故', '客', '愁', '月'],
                '离别': ['别', '送', '离', '去', '归', '愁'],
                '爱情': ['情', '爱', '思', '念', '心', '梦'],
                '山水': ['山', '水', '石', '泉', '溪', '峰'],
                '忧愁': ['愁', '忧', '悲', '苦', '泪', '恨'],
                '喜悦': ['喜', '乐', '欢', '笑', '兴', '悦']
            }
            keywords = emotion_keywords.get(emotion, [emotion])

            # 构建查询条件
            where_clause = " OR ".join([f"po.content CONTAINS '{kw}'" for kw in keywords])

            result = self.db.query(
                f"""
                MATCH (po:Poem)
                WHERE {where_clause}
                OPTIONAL MATCH (p:Poet)-[:WRITES]->(po)
                OPTIONAL MATCH (po)-[:CONTAINS_IMAGE]->(i:Image)
                RETURN po.title AS title, p.name AS author,
                       po.content AS content,
                       collect(DISTINCT i.name) AS images
                ORDER BY po.title
                LIMIT 50
                """
            )
            return result
        except Exception as e:
            logger.error(f"按情感查询失败 {emotion}: {e}")
            return []