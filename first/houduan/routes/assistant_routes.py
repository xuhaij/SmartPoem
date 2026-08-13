"""
创作辅助接口
"""
from flask import Blueprint, jsonify, request
from services.poem_service import PoemService
import logging

logger = logging.getLogger(__name__)
assistant_bp = Blueprint('assistant', __name__)

poem_service = PoemService()

@assistant_bp.route('/couplet/recommend', methods=['GET'])
def recommend_couplet():
    """根据关键词推荐对仗句"""
    keyword = request.args.get('keyword', '')
    if not keyword:
        return jsonify({"error": "请提供关键词"}), 400
    
    try:
        result = poem_service.search_poems(keyword)
        recommendations = []
        for poem in result[:10]:
            content = poem.get('content', '')
            lines = content.split('。')
            for line in lines:
                if keyword in line and line.strip():
                    recommendations.append({
                        "poem_title": poem.get('title', ''),
                        "line": line.strip()
                    })
        
        return jsonify(recommendations[:10])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@assistant_bp.route('/images/recommend', methods=['GET'])
def recommend_images():
    """根据输入词推荐相关意象"""
    keyword = request.args.get('keyword', '')
    if not keyword:
        return jsonify({"error": "请提供关键词"}), 400
    
    try:
        result = poem_service.search_poems(keyword)
        image_count = {}
        
        for poem in result:
            content = poem.get('content', '')
            images = poem_service.get_related_images('')
            # 简化处理，实际应该从数据库查询
        
        return jsonify([])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@assistant_bp.route('/couplet/recommend_lines', methods=['GET'])
def recommend_couplets():
    """根据上句推荐下句"""
    line = request.args.get('line', '')
    if not line:
        return jsonify({"error": "请提供上句"}), 400
    
    try:
        result = poem_service.search_poems(line)
        couplets = []
        for poem in result:
            content = poem.get('content', '')
            lines = content.split('。')
            for i in range(len(lines)-1):
                if line in lines[i] and lines[i+1].strip():
                    couplets.append({
                        "上句": lines[i],
                        "下句": lines[i+1],
                        "出处": poem.get('title', '')
                    })
        
        return jsonify(couplets[:10])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@assistant_bp.route('/rhyme/<word>', methods=['GET'])
def find_rhyme(word):
    """查找押韵的字"""
    return jsonify({"message": "押韵功能开发中", "word": word})