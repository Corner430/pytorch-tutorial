import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TUTORIALS_DIR = os.path.join(BASE_DIR, 'tutorials')
STATIC_FOLDER = os.path.join(BASE_DIR, 'web')
PORT = 5000
