"""
个人作品集服务
"""
import logging
from models.neo4j_conn import get_db
from datetime import datetime

logger = logging.getLogger(__name__)

class PortfolioService:
    """个人作品集服务"""
    
    def __init__(self):
        self.db = get_db()
    
    def create_portfolio(self, user_id, portfolio_data):
        """创建作品集"""
        try:
            # 生成唯一ID
            portfolio_id = f"portfolio_{datetime.now().timestamp()}_{hash(str(portfolio_data))}"
            
            query = """
            CREATE (p:Portfolio {
                id: $id,
                user_id: $user_id,
                title: $title,
                description: $description,
                created_at: $created_at
            })
            RETURN p.id AS id
            """
            
            parameters = {
                "id": portfolio_id,
                "user_id": user_id,
                "title": portfolio_data.get('title', '我的作品集'),
                "description": portfolio_data.get('description', ''),
                "created_at": datetime.now().isoformat()
            }
            
            result = self.db.query(query, parameters)
            if result:
                return {"success": True, "portfolio_id": result[0]["id"]}
            return {"success": False, "error": "创建作品集失败"}
        except Exception as e:
            logger.error(f"创建作品集失败: {e}")
            return {"success": False, "error": str(e)}
    
    def add_poem_to_portfolio(self, portfolio_id, poem_data):
        """向作品集添加诗词"""
        try:
            # 生成唯一ID
            poem_item_id = f"poem_item_{datetime.now().timestamp()}_{hash(str(poem_data))}"
            
            query = """
            MATCH (p:Portfolio {id: $portfolio_id})
            CREATE (pi:PoemItem {
                id: $item_id,
                title: $title,
                content: $content,
                author: $author,
                created_at: $created_at
            })
            CREATE (p)-[:CONTAINS]->(pi)
            RETURN pi.id AS id
            """
            
            parameters = {
                "portfolio_id": portfolio_id,
                "item_id": poem_item_id,
                "title": poem_data.get('title', '无题'),
                "content": poem_data.get('content', ''),
                "author": poem_data.get('author', '匿名'),
                "created_at": datetime.now().isoformat()
            }
            
            result = self.db.query(query, parameters)
            if result:
                return {"success": True, "poem_item_id": result[0]["id"]}
            return {"success": False, "error": "添加诗词失败"}
        except Exception as e:
            logger.error(f"添加诗词失败: {e}")
            return {"success": False, "error": str(e)}
    
    def get_portfolios_by_user(self, user_id):
        """获取用户的所有作品集"""
        try:
            query = """
            MATCH (p:Portfolio {user_id: $user_id})
            RETURN p.id AS id,
                   p.title AS title,
                   p.description AS description,
                   p.created_at AS created_at
            ORDER BY p.created_at DESC
            """
            
            result = self.db.query(query, {"user_id": user_id})
            return [{
                "id": r["id"],
                "title": r["title"],
                "description": r["description"],
                "created_at": r["created_at"]
            } for r in result]
        except Exception as e:
            logger.error(f"获取作品集列表失败: {e}")
            return []
    
    def get_portfolio_detail(self, portfolio_id):
        """获取作品集详情"""
        try:
            # 获取作品集基本信息
            portfolio_query = """
            MATCH (p:Portfolio {id: $id})
            RETURN p.id AS id,
                   p.title AS title,
                   p.description AS description,
                   p.user_id AS user_id,
                   p.created_at AS created_at
            """
            
            portfolio_result = self.db.query(portfolio_query, {"id": portfolio_id})
            if not portfolio_result:
                return None
            
            portfolio_info = {
                "id": portfolio_result[0]["id"],
                "title": portfolio_result[0]["title"],
                "description": portfolio_result[0]["description"],
                "user_id": portfolio_result[0]["user_id"],
                "created_at": portfolio_result[0]["created_at"]
            }
            
            # 获取作品集中的诗词
            poems_query = """
            MATCH (p:Portfolio {id: $id})-[:CONTAINS]->(pi:PoemItem)
            RETURN pi.id AS id,
                   pi.title AS title,
                   pi.content AS content,
                   pi.author AS author,
                   pi.created_at AS created_at
            ORDER BY pi.created_at DESC
            """
            
            poems_result = self.db.query(poems_query, {"id": portfolio_id})
            poems = [{
                "id": r["id"],
                "title": r["title"],
                "content": r["content"],
                "author": r["author"],
                "created_at": r["created_at"]
            } for r in poems_result]
            
            portfolio_info["poems"] = poems
            return portfolio_info
        except Exception as e:
            logger.error(f"获取作品集详情失败: {e}")
            return None
    
    def update_portfolio(self, portfolio_id, update_data):
        """更新作品集信息"""
        try:
            query = """
            MATCH (p:Portfolio {id: $id})
            SET p.title = $title,
                p.description = $description
            RETURN p.id AS id
            """
            
            parameters = {
                "id": portfolio_id,
                "title": update_data.get('title', '我的作品集'),
                "description": update_data.get('description', '')
            }
            
            result = self.db.query(query, parameters)
            if result:
                return {"success": True, "message": "作品集更新成功"}
            return {"success": False, "error": "更新作品集失败"}
        except Exception as e:
            logger.error(f"更新作品集失败: {e}")
            return {"success": False, "error": str(e)}
    
    def delete_portfolio(self, portfolio_id):
        """删除作品集"""
        try:
            # 先删除作品集中的所有诗词
            delete_poems_query = """
            MATCH (p:Portfolio {id: $id})-[:CONTAINS]->(pi:PoemItem)
            DETACH DELETE pi
            """
            self.db.query(delete_poems_query, {"id": portfolio_id})
            
            # 再删除作品集本身
            delete_portfolio_query = """
            MATCH (p:Portfolio {id: $id})
            DETACH DELETE p
            RETURN count(*) AS deleted
            """
            
            result = self.db.query(delete_portfolio_query, {"id": portfolio_id})
            if result and result[0]["deleted"] > 0:
                return {"success": True, "message": "作品集删除成功"}
            return {"success": False, "error": "删除作品集失败"}
        except Exception as e:
            logger.error(f"删除作品集失败: {e}")
            return {"success": False, "error": str(e)}
    
    def remove_poem_from_portfolio(self, poem_item_id):
        """从作品集移除诗词"""
        try:
            query = """
            MATCH (pi:PoemItem {id: $id})
            DETACH DELETE pi
            RETURN count(*) AS deleted
            """
            
            result = self.db.query(query, {"id": poem_item_id})
            if result and result[0]["deleted"] > 0:
                return {"success": True, "message": "诗词移除成功"}
            return {"success": False, "error": "移除诗词失败"}
        except Exception as e:
            logger.error(f"移除诗词失败: {e}")
            return {"success": False, "error": str(e)}
