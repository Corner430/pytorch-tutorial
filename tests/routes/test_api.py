# tests/routes/test_api.py
from server.app import create_app


def test_health_endpoint_returns_ok():
    """测试健康检查接口返回正确响应"""
    app = create_app()
    client = app.test_client()
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.get_json() == {'status': 'ok'}
