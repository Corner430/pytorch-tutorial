# tests/routes/test_api.py
import os
from unittest import mock

from server.app import create_app


def test_health_endpoint_returns_ok():
    """测试健康检查接口返回正确响应"""
    app = create_app()
    client = app.test_client()
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.get_json() == {'status': 'ok'}


def test_tutorials_endpoint_returns_list():
    """测试教程列表接口返回列表结构"""
    app = create_app()
    client = app.test_client()
    response = client.get('/api/tutorials')
    assert response.status_code == 200
    data = response.get_json()
    assert 'tutorials' in data
    assert 'total' in data
    assert isinstance(data['tutorials'], list)


def test_tutorials_endpoint_returns_valid_structure():
    """测试教程列表接口返回有效的教程结构"""
    app = create_app()
    client = app.test_client()
    response = client.get('/api/tutorials')
    data = response.get_json()
    if data['tutorials']:
        tutorial = data['tutorials'][0]
        assert 'name' in tutorial
        assert 'path' in tutorial
        assert 'category' in tutorial


def test_tutorials_endpoint_handles_error():
    """测试教程列表接口错误处理 - scanner 抛出异常时返回 500"""
    with mock.patch('server.routes.api.TutorialScanner') as MockScanner:
        # 模拟 scanner 抛出异常
        mock_instance = MockScanner.return_value
        mock_instance.scan.side_effect = PermissionError('Permission denied')
        
        app = create_app()
        client = app.test_client()
        response = client.get('/api/tutorials')
        
        assert response.status_code == 500
        data = response.get_json()
        assert 'error' in data
        assert data['error'] == 'Failed to scan tutorials directory'
        assert 'message' in data


def test_tutorials_endpoint_returns_empty_for_nonexistent_dir():
    """测试教程目录不存在时返回空列表"""
    with mock.patch('server.routes.api.TUTORIALS_DIR', '/nonexistent/path/12345'):
        app = create_app()
        client = app.test_client()
        response = client.get('/api/tutorials')
        
        # 目录不存在时 scanner 返回空列表，不会抛出异常
        assert response.status_code == 200
        assert response.get_json() == {'tutorials': [], 'total': 0}


def test_root_returns_index_html():
    """测试根路径返回 index.html 页面"""
    app = create_app()
    client = app.test_client()
    response = client.get('/')
    assert response.status_code == 200
    assert b'<!DOCTYPE html>' in response.data or b'<html' in response.data
