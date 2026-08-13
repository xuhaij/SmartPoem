"""
AI 生成和分析服务336074
"""
import openai
import logging
from config import KIMI_API_KEY, KIMI_BASE_URL, KIMI_MODELS
from services.poem_service import PoemService
from utils.helpers import extract_json_from_text
import json

logger = logging.getLogger(__name__)

class AIService:
    """AI 服务类"""
    
    def __init__(self):
        self.poem_service = PoemService()
        self.models = KIMI_MODELS
        self.client = None
        # 配置 Kimi API（新版写法）
        try:
            import openai
            logger.info(f"OpenAI 版本: {openai.__version__}")
            self.client = openai.OpenAI(
                api_key=KIMI_API_KEY,
                base_url=KIMI_BASE_URL
            )
            logger.info("[OK] Kimi API 客户端初始化成功")
        except Exception as e:
            logger.error(f"[FAIL] Kimi API 客户端初始化失败: {e}")
            logger.warning("AI 功能将不可用，请检查 API 配置")
    
    def get_poet_style(self, poet):
        """获取诗人风格特征"""
        try:
            style_data = self.poem_service.get_poet_image_stats(poet)
            top_images = [item['image'] for item in style_data[:8]]
            
            examples = self.poem_service.search_poems(poet)
            example_texts = [ex['content'][:50] + "..." for ex in examples[:3] if ex.get('content')]
            
            return top_images, example_texts
        except Exception as e:
            logger.error(f"获取诗人风格失败: {e}")
            return [], []
    
    def generate_poem(self, poet, theme, form, keywords=None):
        """生成诗词"""
        if not self.client:
            return {"success": False, "error": "AI 服务未初始化，请检查 API 配置"}
        
        top_images, example_texts = self.get_poet_style(poet)
        
        keyword_str = f"，可以融入以下意象：{', '.join(keywords)}" if keywords else ""
        style_str = f"\n{poet}的常用意象：{', '.join(top_images)}" if top_images else ""
        example_str = f"\n参考风格：{example_texts[0]}" if example_texts else ""
        
        system_prompt = "你是一位精通中国古典诗词的诗人，擅长模仿历代诗人的风格进行创作。"
        
        user_prompt = f"""
        请以{poet}的风格创作一首{form}，主题是“{theme}”。{keyword_str}{style_str}{example_str}
        
        要求：
        1. 严格符合{form}的格律（平仄、押韵）
        2. 意境深远，用词精炼
        3. 直接输出诗词正文，不要有任何解释
        4. 每句用换行分隔
        
        请开始创作：
        """
        
        try:
            # 新版 API 调用方式
            response = self.client.chat.completions.create(
                model=self.models['32k'],
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.8,
                max_tokens=300,
                top_p=0.9
            )
            
            poem_text = response.choices[0].message.content.strip()
            
            return {
                "success": True,
                "poem": poem_text,
                "style_reference": {
                    "poet": poet,
                    "images": top_images
                },
                "usage": {
                    "total_tokens": response.usage.total_tokens
                }
            }
        except Exception as e:
            logger.error(f"生成诗词失败: {e}")
            return {"success": False, "error": str(e)}
    
    def complete_line(self, first_line, poet, lines_to_generate=2):
        """续写诗句"""
        if not self.client:
            return {"success": False, "error": "AI 服务未初始化，请检查 API 配置"}
        
        system_prompt = "你是一位精通古典诗词的诗人，擅长诗词续写和对仗。"
        
        user_prompt = f"""
        请以{poet}的风格，为下面的诗句续写{lines_to_generate}句：
        
        上句：{first_line}
        
        要求：
        1. 严格符合平仄和对仗规则
        2. 意境与上句协调一致
        3. 直接输出续写的诗句，每句一行，不要解释
        
        续写：
        """
        
        try:
            # 新版 API 调用方式
            response = self.client.chat.completions.create(
                model=self.models['32k'],
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=200
            )
            
            continuation = response.choices[0].message.content.strip()
            
            return {
                "success": True,
                "first_line": first_line,
                "continuation": continuation,
                "style": poet,
                "usage": {
                    "total_tokens": response.usage.total_tokens
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def generate_acrostic(self, head, poet, form):
        """生成藏头诗"""
        if not self.client:
            return {"success": False, "error": "AI 服务未初始化，请检查 API 配置"}
        
        system_prompt = "你是一位精通古典诗词的诗人，擅长创作藏头诗。"
        
        user_prompt = f"""
        请以{poet}的风格创作一首{form}藏头诗，藏头字为：“{head}”。
        
        要求：
        1. 每句第一个字依次组成“{head}”
        2. 诗句连贯，意境统一
        3. 符合{form}的格律
        4. 直接输出诗句，每句一行，不要解释
        
        请开始创作：
        """
        
        try:
            # 新版 API 调用方式
            response = self.client.chat.completions.create(
                model=self.models['32k'],
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.8,
                max_tokens=300
            )
            
            poem = response.choices[0].message.content.strip()
            
            return {
                "success": True,
                "head": head,
                "poem": poem,
                "style": poet,
                "usage": {
                    "total_tokens": response.usage.total_tokens
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def analyze_poem(self, title, content, author):
        """分析诗词"""
        if not self.client:
            return {"success": False, "error": "AI 服务未初始化，请检查 API 配置"}
        
        prompt = f"""
        请分析下面这首诗词的文学特征：

        标题：《{title}》
        作者：{author}
        内容：{content}

        请按以下 JSON 格式输出分析结果（只输出 JSON，不要其他文字）：
        {{
            "意象分析": [
                {{"意象": "月", "解释": "代表思乡、怀人", "诗句": "床前明月光"}}
            ],
            "情感分析": {{
                "主要情感": "哀愁",
                "情感强度": 80,
                "情感变化": "从孤寂到豁达"
            }},
            "艺术手法": [
                "比喻",
                "拟人",
                "夸张"
            ],
            "风格特征": {{
                "用词特点": "清新自然",
                "句式特点": "对仗工整",
                "意境特点": "空灵悠远"
            }},
            "摘要": "50字以内的简要赏析"
        }}
        """
        
        try:
            # 新版 API 调用方式
            response = self.client.chat.completions.create(
                model=self.models['32k'],
                messages=[
                    {"role": "system", "content": "你是一位精通古典诗词的文学专家，擅长诗词分析和意象解读。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )
            
            result_text = response.choices[0].message.content
            json_str = extract_json_from_text(result_text)
            
            if json_str:
                analysis = json.loads(json_str)
            else:
                analysis = {"error": "无法解析分析结果"}
            
            return {
                "success": True,
                "analysis": analysis,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                }
            }
        except Exception as e:
            logger.error(f"分析诗词失败: {e}")
            return {"success": False, "error": str(e)}
    
    def analyze_poet(self, poet_name, poems):
        """分析诗人风格"""
        if not self.client:
            return {"success": False, "error": "AI 服务未初始化，请检查 API 配置"}
        
        examples = "\n\n".join([
            f"《{p.get('title', '')}》\n{p.get('content', '')}" 
            for p in poems
        ])
        
        prompt = f"""
        请分析诗人 {poet_name} 的创作风格：

        代表作品：
        {examples}

        请按以下格式分析：
        1. 总体风格特征（50字以内）
        2. 常用意象（列出5个最典型的）
        3. 情感基调（哀愁/豪迈/闲适等）
        4. 艺术手法偏好
        5. 与其他诗人的对比（如李白vs杜甫）

        请用自然语言描述，不需要 JSON。
        """
        
        try:
            # 新版 API 调用方式
            response = self.client.chat.completions.create(
                model=self.models['32k'],
                messages=[
                    {"role": "system", "content": "你是一位精通古典诗词的文学评论家。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.4,
                max_tokens=800
            )
            
            return {
                "success": True,
                "poet": poet_name,
                "analysis": response.choices[0].message.content
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def analyze_poem_style(self, title, content, author):
        """分析诗词风格 - 返回结构化数据供可视化"""
        if not self.client:
            return {"success": False, "error": "AI 服务未初始化，请检查 API 配置"}

        prompt = f"""
        请分析下面这首诗词的风格特征，并以JSON格式返回分析结果：

        诗词信息：
        标题：《{title}》
        作者：{author}
        内容：{content}

        请按以下JSON格式输出（只输出JSON，不要有其他文字）：
        {{
            "style_tags": ["风格标签1", "风格标签2", "风格标签3"],
            "emotion": {{
                "primary": "主要情感",
                "intensity": 80,
                "description": "情感描述"
            }},
            "imagery": {{
                "main_images": ["意象1", "意象2", "意象3"],
                "description": "意象运用特点"
            }},
            "techniques": ["手法1", "手法2", "手法3"],
            "evaluation": "总体评价（100字以内）"
        }}
        """

        try:
            response = self.client.chat.completions.create(
                model=self.models['32k'],
                messages=[
                    {"role": "system", "content": "你是一位精通古典诗词的文学专家，擅长诗词风格分析。请严格按照要求的JSON格式输出。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=800
            )

            result_text = response.choices[0].message.content

            # 尝试解析JSON
            import json
            import re

            # 提取JSON部分
            json_match = re.search(r'\{[\s\S]*\}', result_text)
            if json_match:
                analysis = json.loads(json_match.group())
            else:
                analysis = {"raw": result_text}

            return {
                "success": True,
                "title": title,
                "author": author,
                "analysis": analysis,
                "usage": {
                    "total_tokens": response.usage.total_tokens
                }
            }
        except Exception as e:
            logger.error(f"分析诗词风格失败: {e}")
            return {"success": False, "error": str(e)}
