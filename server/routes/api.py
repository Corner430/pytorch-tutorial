# server/routes/api.py
from flask import Blueprint, jsonify

api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/health')
def health():
    """健康检查接口"""
    return jsonify({'status': 'ok'})
