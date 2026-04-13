"""
test_models.py  ——  数据模型 & 字段校验单元测试
"""
import pytest
from app.core.models import TestCase, Priority, TaskStatus, GenerationTask


class TestTestCase:
    def test_default_priority_is_p1(self):
        case = TestCase(id="001", suite1="登录", title="正常登录")
        assert case.priority == Priority.P1

    def test_tags_default_empty(self):
        case = TestCase(id="002", suite1="登录", title="登录失败")
        assert case.tags == []

    def test_warnings_default_empty(self):
        case = TestCase(id="003", suite1="模块", title="测试")
        assert case.warnings == []

    def test_optional_fields_none(self):
        case = TestCase(id="004", suite1="模块", title="测试")
        assert case.suite2 is None
        assert case.suite3 is None
        assert case.precondition is None
        assert case.steps is None
        assert case.expected is None


class TestGenerationTask:
    def test_initial_status_pending(self):
        task = GenerationTask(task_id="abc123")
        assert task.status == TaskStatus.PENDING
        assert task.progress == 0
        assert task.test_cases == []
        assert task.scripts == {}
        assert task.error is None
