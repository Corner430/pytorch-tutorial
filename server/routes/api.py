# server/routes/api.py
from flask import Blueprint, jsonify

from server.config import TUTORIALS_DIR
from server.services.tutorial_scanner import TutorialScanner

api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/health')
def health():
    """健康检查接口"""
    return jsonify({'status': 'ok'})


@api_bp.route('/tutorials')
def tutorials():
    """教程列表接口"""
    try:
        scanner = TutorialScanner(TUTORIALS_DIR)
        tutorial_list = scanner.scan()
        return jsonify({
            'tutorials': tutorial_list,
            'total': len(tutorial_list)
        })
    except Exception as e:
        return jsonify({
            'error': 'Failed to scan tutorials directory',
            'message': str(e)
        }), 500
