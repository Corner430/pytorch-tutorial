"""Flask Application Factory"""

from flask import Flask

from server.config import STATIC_FOLDER


def create_app() -> Flask:
    """
    Create and configure the Flask application.

    Returns:
        Flask: Configured Flask application instance
    """
    app = Flask(__name__, static_folder=STATIC_FOLDER, static_url_path='')
    return app
