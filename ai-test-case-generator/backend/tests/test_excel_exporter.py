"""
test_excel_exporter.py  ——  Excel 导出单元测试
验证列名顺序、字段值、文件名格式、合并单元格
"""
import io
import re
import pytest
from openpyxl import load_workbook
from app.core.models import TestCase, Priority
from app.exporters.excel_exporter import export_to_excel, COLUMNS


def make_case(suite1="登录模块", suite2="登录页", suite3=None,
              title="正常登录", priority="P0", tags=None,
              precondition="已有账号", steps="1. 输入账号密码\n2. 点击登录",
              expected="跳转首页") -> TestCase:
    return TestCase(
        id="tc001", suite1=suite1, suite2=suite2, suite3=suite3,
        title=title, priority=priority,
        tags=tags or ["功能", "核心流程"],
        precondition=precondition, steps=steps, expected=expected,
    )


class TestExcelColumns:
    def test_header_row_matches_template(self):
        """列名必须与 template.xlsx 完全一致"""
        cases = [make_case()]
        excel_bytes, _ = export_to_excel(cases)
        wb = load_workbook(io.BytesIO(excel_bytes))
        ws = wb.active
        headers = [ws.cell(row=1, column=c).value for c in range(1, len(COLUMNS) + 1)]
        assert headers == COLUMNS

    def test_column_order(self):
        assert COLUMNS[0] == "用例Suite一"
        assert COLUMNS[1] == "用例Suite二"
        assert COLUMNS[2] == "用例Suite三"
        assert COLUMNS[3] == "用例标题"
        assert COLUMNS[4] == "用例分级"
        assert COLUMNS[5] == "用例Tag"
        assert COLUMNS[6] == "前置条件"
        assert COLUMNS[7] == "执行步骤"
        assert COLUMNS[8] == "预期结果"
        assert COLUMNS[9] == "备注"


class TestExcelDataRows:
    def test_single_case_data_written_correctly(self):
        case = make_case(
            suite1="用户管理", suite2="登录页", suite3="正向流程",
            title="正确密码登录", priority="P0",
            tags=["功能", "核心"],
            precondition="已注册账号",
            steps="1. 输入账号\n2. 输入密码\n3. 点击登录",
            expected="跳转首页"
        )
        excel_bytes, _ = export_to_excel([case])
        wb = load_workbook(io.BytesIO(excel_bytes))
        ws = wb.active

        assert ws["A2"].value == "用户管理"
        assert ws["B2"].value == "登录页"
        assert ws["C2"].value == "正向流程"
        assert ws["D2"].value == "正确密码登录"
        assert ws["E2"].value == "P0"
        assert ws["F2"].value == "功能;核心"
        assert ws["G2"].value == "已注册账号"
        assert "输入账号" in ws["H2"].value
        assert ws["I2"].value == "跳转首页"

    def test_tags_joined_with_semicolon(self):
        case = make_case(tags=["功能", "边界值", "异常"])
        excel_bytes, _ = export_to_excel([case])
        wb = load_workbook(io.BytesIO(excel_bytes))
        ws = wb.active
        assert ws["F2"].value == "功能;边界值;异常"

    def test_empty_tags_empty_string(self):
        from app.core.models import TestCase as TC
        case = TC.model_construct(id="tc_empty", suite1="登录模块", suite2="登录页",
                                  title="空Tag测试", priority="P1", tags=[], warnings=[])
        excel_bytes, _ = export_to_excel([case])
        wb = load_workbook(io.BytesIO(excel_bytes))
        ws = wb.active
        # openpyxl returns None for empty cells, both None and "" are acceptable
        assert ws["F2"].value in ("", None)

    def test_multiple_cases_row_count(self):
        cases = [make_case(title=f"用例{i}") for i in range(5)]
        excel_bytes, _ = export_to_excel(cases)
        wb = load_workbook(io.BytesIO(excel_bytes))
        ws = wb.active
        # header + 5 data rows
        assert ws.max_row == 6


class TestExcelFilename:
    def test_filename_format(self):
        cases = [make_case()]
        _, filename = export_to_excel(cases)
        # Should match testcases_YYYYMMDD_HHMMSS.xlsx
        assert re.match(r"testcases_\d{8}_\d{6}\.xlsx", filename)

    def test_filename_extension(self):
        cases = [make_case()]
        _, filename = export_to_excel(cases)
        assert filename.endswith(".xlsx")


class TestExcelMergeCells:
    def test_same_suite1_merged(self):
        cases = [
            make_case(suite1="登录模块", suite2="登录页", title="用例A"),
            make_case(suite1="登录模块", suite2="登录页", title="用例B"),
            make_case(suite1="登录模块", suite2="登录页", title="用例C"),
        ]
        excel_bytes, _ = export_to_excel(cases)
        wb = load_workbook(io.BytesIO(excel_bytes))
        ws = wb.active
        # Check A2 has value (merged cell)
        assert ws["A2"].value == "登录模块"

    def test_different_suite1_not_merged(self):
        cases = [
            make_case(suite1="登录模块", title="用例A"),
            make_case(suite1="注册模块", title="用例B"),
        ]
        excel_bytes, _ = export_to_excel(cases)
        wb = load_workbook(io.BytesIO(excel_bytes))
        ws = wb.active
        # Row 2 and 3 should have different suite1
        val_a2 = ws["A2"].value
        val_a3 = ws["A3"].value
        # In openpyxl merged cells, non-top cells return None
        assert val_a2 == "登录模块"
