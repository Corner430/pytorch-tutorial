# tests/routes/test_api.py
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
