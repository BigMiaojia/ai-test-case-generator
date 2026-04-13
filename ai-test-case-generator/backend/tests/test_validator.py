"""
test_validator.py  ——  字段合规性校验单元测试（Suite长度/标题长度/P级/Tag）
这是最容易出错的模块，必须严格测试。
"""
import pytest
from app.core.models import TestCase, Priority
from app.generators.test_case_generator import validate_and_fix_case


def make_case(**kwargs) -> TestCase:
    defaults = dict(id="t1", suite1="模块", title="测试")
    defaults.update(kwargs)
    return TestCase(**defaults)


def make_case_raw(**kwargs) -> TestCase:
    """bypass pydantic validation for testing truncation logic"""
    defaults = dict(id="t1", suite1="模块", title="测试", priority="P1", tags=[], warnings=[])
    defaults.update(kwargs)
    return TestCase.model_construct(**defaults)


class TestSuite1Validation:
    def test_suite1_within_30_no_warning(self):
        case = make_case(suite1="用户登录")
        result = validate_and_fix_case(case)
        assert result.suite1 == "用户登录"
        assert len(result.warnings) == 0

    def test_suite1_exactly_30_no_truncation(self):
        name = "A" * 30
        case = make_case_raw(suite1=name)
        result = validate_and_fix_case(case)
        assert len(result.suite1) == 30
        assert len(result.warnings) == 0

    def test_suite1_over_30_truncated_with_warning(self):
        name = "A" * 31
        case = make_case_raw(suite1=name)
        result = validate_and_fix_case(case)
        assert len(result.suite1) == 30
        assert any("Suite一" in w for w in result.warnings)

    def test_suite2_over_30_truncated(self):
        case = make_case_raw(suite2="B" * 35)
        result = validate_and_fix_case(case)
        assert len(result.suite2) == 30

    def test_suite3_over_30_truncated(self):
        case = make_case_raw(suite3="C" * 40)
        result = validate_and_fix_case(case)
        assert len(result.suite3) == 30


class TestTitleValidation:
    def test_title_within_100_no_warning(self):
        case = make_case(title="正常用例标题")
        result = validate_and_fix_case(case)
        assert result.title == "正常用例标题"
        assert len(result.warnings) == 0

    def test_title_exactly_100_no_truncation(self):
        title = "测" * 100
        case = make_case_raw(title=title)
        result = validate_and_fix_case(case)
        assert len(result.title) == 100
        assert len(result.warnings) == 0

    def test_title_over_100_truncated_with_warning(self):
        title = "测" * 101
        case = make_case_raw(title=title)
        result = validate_and_fix_case(case)
        assert len(result.title) == 100
        assert any("标题" in w for w in result.warnings)


class TestPriorityValidation:
    @pytest.mark.parametrize("p", ["P0", "P1", "P2", "P3"])
    def test_valid_priorities_unchanged(self, p):
        case = make_case(priority=p)
        result = validate_and_fix_case(case)
        assert result.priority == p
        assert not any("分级" in w for w in result.warnings)

    def test_invalid_priority_reset_to_p1(self):
        # Must use model_construct to bypass pydantic validation
        case = TestCase.model_construct(
            id="t1", suite1="模块", title="测试",
            priority="P5", tags=[], warnings=[]
        )
        result = validate_and_fix_case(case)
        assert result.priority == Priority.P1
        assert any("分级" in w for w in result.warnings)


class TestTagValidation:
    def test_tags_within_30_no_warning(self):
        case = make_case(tags=["功能", "登录"])
        result = validate_and_fix_case(case)
        assert result.tags == ["功能", "登录"]

    def test_tag_over_30_truncated(self):
        long_tag = "X" * 35
        case = make_case(tags=[long_tag])
        result = validate_and_fix_case(case)
        assert len(result.tags[0]) == 30
        assert any("Tag" in w for w in result.warnings)

    def test_multiple_tags_all_checked(self):
        case = make_case(tags=["正常", "Y" * 31, "Z" * 31])
        result = validate_and_fix_case(case)
        assert result.tags[0] == "正常"
        assert len(result.tags[1]) == 30
        assert len(result.tags[2]) == 30
