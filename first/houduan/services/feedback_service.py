"""
用户反馈服务
"""
import logging
from models.neo4j_conn import get_db
from datetime import datetime

logger = logging.getLogger(__name__)

class FeedbackService:
    """用户反馈服务"""
    
    def __init__(self):
        self.db = get_db()
    
    def create_feedback(self, feedback_data):
        """创建反馈"""
        try:
            # 生成唯一ID
            feedback_id = f"feedback_{datetime.now().timestamp()}_{hash(str(feedback_data))}"
            
            query = """
            CREATE (f:Feedback {
                id: $id,
                type: $type,
                content: $content,
                rating: $rating,
                contact: $contact,
                poem_title: $poem_title,
                created_at: $created_at
            })
            RETURN f.id AS id
            """
            
            parameters = {
                "id": feedback_id,
                "type": feedback_data.get('type', 'general'),
                "content": feedback_data.get('content', ''),
                "rating": feedback_data.get('rating', 5),
                "contact": feedback_data.get('contact', ''),
                "poem_title": feedback_data.get('poem_title', ''),
                "created_at": datetime.now().isoformat()
            }
            
            result = self.db.query(query, parameters)
            if result:
                return {"success": True, "feedback_id": result[0]["id"]}
            return {"success": False, "error": "创建反馈失败"}
        except Exception as e:
            logger.error(f"创建反馈失败: {e}")
            return {"success": False, "error": str(e)}
    
    def get_feedbacks(self, limit=50):
        """获取反馈列表"""
        try:
            query = """
            MATCH (f:Feedback)
            RETURN f.id AS id,
                   f.type AS type,
                   f.content AS content,
                   f.rating AS rating,
                   f.contact AS contact,
                   f.poem_title AS poem_title,
                   f.created_at AS created_at
            ORDER BY f.created_at DESC
            LIMIT $limit
            """
            
            result = self.db.query(query, {"limit": limit})
            return [{
                "id": r["id"],
                "type": r["type"],
                "content": r["content"],
                "rating": r["rating"],
                "contact": r["contact"],
                "poem_title": r["poem_title"],
                "created_at": r["created_at"]
            } for r in result]
        except Exception as e:
            logger.error(f"获取反馈列表失败: {e}")
            return []
    
    def get_feedback_by_id(self, feedback_id):
        """根据ID获取反馈"""
        try:
            query = """
            MATCH (f:Feedback {id: $id})
            RETURN f.id AS id,
                   f.type AS type,
                   f.content AS content,
                   f.rating AS rating,
                   f.contact AS contact,
                   f.poem_title AS poem_title,
                   f.created_at AS created_at
            """
            
            result = self.db.query(query, {"id": feedback_id})
            if result:
                return {
                    "id": result[0]["id"],
                    "type": result[0]["type"],
                    "content": result[0]["content"],
                    "rating": result[0]["rating"],
                    "contact": result[0]["contact"],
                    "poem_title": result[0]["poem_title"],
                    "created_at": result[0]["created_at"]
                }
            return None
        except Exception as e:
            logger.error(f"获取反馈失败: {e}")
            return None
    
    def get_feedback_stats(self):
        """获取反馈统计信息"""
        try:
            query = """
            MATCH (f:Feedback)
            RETURN COUNT(*) AS total,
                   AVG(f.rating) AS avg_rating,
                   COUNT(CASE WHEN f.type = 'bug' THEN 1 END) AS bug_count,
                   COUNT(CASE WHEN f.type = 'suggestion' THEN 1 END) AS suggestion_count,
                   COUNT(CASE WHEN f.type = 'praise' THEN 1 END) AS praise_count
            """
            
            result = self.db.query(query)
            if result:
                return {
                    "total": result[0]["total"],
                    "avg_rating": float(result[0]["avg_rating"]) if result[0]["avg_rating"] else 0,
                    "bug_count": result[0]["bug_count"],
                    "suggestion_count": result[0]["suggestion_count"],
                    "praise_count": result[0]["praise_count"]
                }
            return {
                "total": 0,
                "avg_rating": 0,
                "bug_count": 0,
                "suggestion_count": 0,
                "praise_count": 0
            }
        except Exception as e:
            logger.error(f"获取反馈统计失败: {e}")
            return {
                "total": 0,
                "avg_rating": 0,
                "bug_count": 0,
                "suggestion_count": 0,
                "praise_count": 0
            }
