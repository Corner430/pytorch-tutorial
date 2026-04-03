# tests/services/test_tutorial_scanner.py
import os
import tempfile
from server.services.tutorial_scanner import TutorialScanner


def test_scan_tutorials_returns_list():
    """测试扫描返回教程列表"""
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建模拟教程目录
        basics_dir = os.path.join(tmpdir, '01-basics')
        os.makedirs(os.path.join(basics_dir, 'pytorch_basics'))
        os.makedirs(os.path.join(basics_dir, 'linear_regression'))
        
        scanner = TutorialScanner(tmpdir)
        tutorials = scanner.scan()
        
        assert len(tutorials) == 2
        assert tutorials[0]['category'] == 'basics'
        assert 'name' in tutorials[0]
        assert 'path' in tutorials[0]


def test_scan_empty_directory():
    """测试空目录返回空列表"""
    with tempfile.TemporaryDirectory() as tmpdir:
        scanner = TutorialScanner(tmpdir)
        tutorials = scanner.scan()
        assert tutorials == []
