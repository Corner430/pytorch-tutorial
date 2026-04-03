"""Flask Application Factory"""

from flask import Flask, send_from_directory

from server.config import STATIC_FOLDER, PORT
from server.routes.api import api_bp


def create_app() -> Flask:
    """
    Create and configure the Flask application.

    Returns:
        Flask: Configured Flask application instance
    """
    app = Flask(__name__, static_folder=STATIC_FOLDER, static_url_path='')
    app.register_blueprint(api_bp)

    @app.route('/')
    def index():
        return send_from_directory(STATIC_FOLDER, 'index.html')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=PORT, debug=False)
