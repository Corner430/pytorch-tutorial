"""后端 API 单元测试完整覆盖"""
import pytest
from server.app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


class TestHealthEndpoint:
    def test_returns_ok_status(self, client):
        """测试健康检查返回 ok"""
        response = client.get('/api/health')
        assert response.status_code == 200
        assert response.get_json() == {'status': 'ok'}

    def test_returns_json_content_type(self, client):
        """测试返回 JSON 格式"""
        response = client.get('/api/health')
        assert response.content_type == 'application/json'


class TestTutorialsEndpoint:
    def test_returns_tutorials_list(self, client):
        """测试返回教程列表"""
        response = client.get('/api/tutorials')
        assert response.status_code == 200
        data = response.get_json()
        assert 'tutorials' in data
        assert 'total' in data

    def test_tutorials_have_required_fields(self, client):
        """测试教程条目包含必要字段"""
        response = client.get('/api/tutorials')
        data = response.get_json()
        if data['tutorials']:
            tutorial = data['tutorials'][0]
            assert 'name' in tutorial
            assert 'path' in tutorial
            assert 'category' in tutorial

    def test_returns_json_content_type(self, client):
        """测试返回 JSON 格式"""
        response = client.get('/api/tutorials')
        assert response.content_type == 'application/json'


class TestStaticFiles:
    def test_root_returns_html(self, client):
        """测试根路径返回 HTML"""
        response = client.get('/')
        assert response.status_code == 200
        assert b'<html' in response.data or b'<!DOCTYPE' in response.data
