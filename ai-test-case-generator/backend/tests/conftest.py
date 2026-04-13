# tests/conftest.py
import os
import sys
import pytest

# 确保 backend 目录在 path 里
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# 设置测试用环境变量（不需要真实 API Key）
os.environ.setdefault("OPENAI_API_KEY", "sk-test-fake-key")
os.environ.setdefault("UPLOAD_DIR", "./test_uploads")
os.environ.setdefault("REPORTS_DIR", "./test_reports")
