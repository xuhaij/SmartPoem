"""
统计分析接口
"""
from flask import Blueprint, jsonify, request
from services.poem_service import PoemService
import logging

logger = logging.getLogger(__name__)
stats_bp = Blueprint('stats', __name__)

poem_service = PoemService()

@stats_bp.route('/stats/poet_images', methods=['GET'])
def poet_image_stats():
    """统计诗人常用意象"""
    poet = request.args.get('poet', '李白')
    try:
        result = poem_service.get_poet_image_stats(poet)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@stats_bp.route('/stats/image_frequency', methods=['GET'])
def image_frequency():
    """统计所有意象出现频率"""
    try:
        result = poem_service.get_image_frequency()
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@stats_bp.route('/stats/poet_productivity', methods=['GET'])
def poet_productivity():
    """统计诗人作品数量"""
    try:
        result = poem_service.get_poet_productivity()
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@stats_bp.route('/images/related', methods=['GET'])
def related_images():
    """获取与给定意象相关的其他意象"""
    image = request.args.get('image', '月')
    try:
        result = poem_service.get_related_images(image)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@stats_bp.route('/poems/similar', methods=['GET'])
def find_similar_poems():
    """根据诗词ID查找相似作品"""
    poem_id = request.args.get('poem_id', '')
    if not poem_id:
        return jsonify({"error": "请提供诗词ID"}), 400
    try:
        result = poem_service.get_similar_poems(poem_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500