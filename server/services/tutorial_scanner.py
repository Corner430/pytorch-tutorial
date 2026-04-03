# server/services/tutorial_scanner.py
"""Tutorial Scanner Service - 扫描文件系统获取教程列表"""

import os
from typing import List, Dict


class TutorialScanner:
    """扫描教程目录并返回教程列表"""
    
    def __init__(self, tutorials_dir: str) -> None:
        """
        初始化扫描器
        
        Args:
            tutorials_dir: 教程根目录路径
        """
        self.tutorials_dir = tutorials_dir

    def scan(self) -> List[Dict[str, str]]:
        """
        扫描教程目录并返回教程列表
        
        Returns:
            教程字典列表，每个字典包含 name、path、category 字段
        """
        tutorials: List[Dict[str, str]] = []
        if not os.path.exists(self.tutorials_dir):
            return tutorials
        
        for entry in sorted(os.listdir(self.tutorials_dir)):
            category_path = os.path.join(self.tutorials_dir, entry)
            if not os.path.isdir(category_path):
                continue
            
            # 解析分类名称 (如 01-basics -> basics)
            parts = entry.split('-', 1)
            category = parts[1] if len(parts) > 1 else entry
            
            for tutorial_entry in sorted(os.listdir(category_path)):
                tutorial_path = os.path.join(category_path, tutorial_entry)
                if os.path.isdir(tutorial_path):
                    name = tutorial_entry.replace('_', ' ').title()
                    tutorials.append({
                        'name': name,
                        'path': os.path.join('tutorials', entry, tutorial_entry),
                        'category': category
                    })
        
        return tutorials
