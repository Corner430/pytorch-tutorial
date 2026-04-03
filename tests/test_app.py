"""Tests for Flask application factory"""

from server.app import create_app


def test_create_app_returns_flask_app():
    """Test that create_app returns a Flask application instance"""
    app = create_app()
    assert app is not None
    assert app.name == 'server.app'


def test_app_has_static_folder():
    """Test that the app is configured with a static folder"""
    app = create_app()
    assert app.static_folder is not None
