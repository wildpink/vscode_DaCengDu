"""
项目根级 conftest - pytest-django 配置入口
"""
import os
import sys
from pathlib import Path

# 确保项目根目录在 Python 路径中
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

# 使用测试专用配置
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'course_achievement.test_settings')
