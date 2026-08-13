"""
输入验证模块
"""
import re
from utils.error_handler import ValidationError

class Validator:
    """输入验证器"""
    
    @staticmethod
    def validate_poet_name(poet_name):
        """验证诗人姓名"""
        if not poet_name or not isinstance(poet_name, str):
            raise ValidationError("诗人姓名不能为空")
        if len(poet_name) > 50:
            raise ValidationError("诗人姓名长度不能超过50个字符")
        # 只允许中文、英文和常见标点
        if not re.match(r'^[\u4e00-\u9fa5a-zA-Z\s·]+$', poet_name):
            raise ValidationError("诗人姓名只能包含中文、英文和空格")
        return poet_name
    
    @staticmethod
    def validate_image_name(image_name):
        """验证意象名称"""
        if not image_name or not isinstance(image_name, str):
            raise ValidationError("意象名称不能为空")
        if len(image_name) > 50:
            raise ValidationError("意象名称长度不能超过50个字符")
        # 只允许中文、英文和常见标点
        if not re.match(r'^[\u4e00-\u9fa5a-zA-Z\s]+$', image_name):
            raise ValidationError("意象名称只能包含中文、英文和空格")
        return image_name
    
    @staticmethod
    def validate_poem_theme(theme):
        """验证诗词主题"""
        if not theme or not isinstance(theme, str):
            raise ValidationError("主题不能为空")
        if len(theme) > 100:
            raise ValidationError("主题长度不能超过100个字符")
        return theme
    
    @staticmethod
    def validate_poem_form(poem_form):
        """验证诗词体裁"""
        valid_forms = ["七言绝句", "五言绝句", "七言律诗", "五言律诗", "浣溪沙", "蝶恋花", "满江红"]
        if not poem_form or poem_form not in valid_forms:
            raise ValidationError(f"无效的诗词体裁，支持的体裁有: {', '.join(valid_forms)}")
        return poem_form
    
    @staticmethod
    def validate_keywords(keywords):
        """验证关键词列表"""
        if not keywords:
            return []
        if isinstance(keywords, str):
            keywords = [k.strip() for k in keywords.split(',') if k.strip()]
        elif not isinstance(keywords, list):
            raise ValidationError("关键词必须是字符串或列表")
        
        # 验证每个关键词
        for keyword in keywords:
            if not isinstance(keyword, str):
                raise ValidationError("关键词必须是字符串")
            if len(keyword) > 50:
                raise ValidationError("关键词长度不能超过50个字符")
        
        return keywords[:10]  # 限制最多10个关键词
    
    @staticmethod
    def validate_first_line(first_line):
        """验证诗句首句"""
        if not first_line or not isinstance(first_line, str):
            raise ValidationError("首句不能为空")
        if len(first_line) > 50:
            raise ValidationError("首句长度不能超过50个字符")
        return first_line
    
    @staticmethod
    def validate_acrostic_head(head):
        """验证藏头诗藏头字"""
        if not head or not isinstance(head, str):
            raise ValidationError("藏头字不能为空")
        if len(head) < 2 or len(head) > 8:
            raise ValidationError("藏头字长度必须在2-8个字符之间")
        # 只允许中文、英文
        if not re.match(r'^[\u4e00-\u9fa5a-zA-Z]+$', head):
            raise ValidationError("藏头字只能包含中文和英文")
        return head
    
    @staticmethod
    def validate_poem_title(title):
        """验证诗词标题"""
        if not title or not isinstance(title, str):
            raise ValidationError("标题不能为空")
        if len(title) > 100:
            raise ValidationError("标题长度不能超过100个字符")
        return title
    
    @staticmethod
    def validate_poem_content(content):
        """验证诗词内容"""
        if not content or not isinstance(content, str):
            raise ValidationError("内容不能为空")
        if len(content) > 1000:
            raise ValidationError("内容长度不能超过1000个字符")
        return content
    
    @staticmethod
    def validate_poem_author(author):
        """验证诗词作者"""
        if not author or not isinstance(author, str):
            raise ValidationError("作者不能为空")
        if len(author) > 50:
            raise ValidationError("作者长度不能超过50个字符")
        return author