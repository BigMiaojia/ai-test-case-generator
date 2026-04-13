"""
Excel Exporter: Strict alignment with template.xlsx format
Tasks 5.1 ~ 5.4
"""
import io
from datetime import datetime
from itertools import groupby

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from app.core.models import TestCase

# Column definitions matching template.xlsx exactly
COLUMNS = [
    "用例Suite一",
    "用例Suite二",
    "用例Suite三",
    "用例标题",
    "用例分级",
    "用例Tag",
    "前置条件",
    "执行步骤",
    "预期结果",
    "备注",
]

HEADER_FILL = PatternFill("solid", fgColor="4472C4")
HEADER_FONT = Font(bold=True, color="FFFFFF")
WARNING_FILL = PatternFill("solid", fgColor="FFD700")  # Yellow warning
ERROR_FILL = PatternFill("solid", fgColor="FF6B6B")    # Red error
THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)


def _row_data(case: TestCase) -> list[str]:
    """Convert a TestCase to a row matching COLUMNS order."""
    return [
        case.suite1 or "",
        case.suite2 or "",
        case.suite3 or "",
        case.title or "",
        case.priority.value if hasattr(case.priority, 'value') else str(case.priority),
        ";".join(case.tags) if case.tags else "",
        case.precondition or "",
        case.steps or "",
        case.expected or "",
        case.remark or "",
    ]


def export_to_excel(cases: list[TestCase]) -> tuple[bytes, str]:
    """
    Tasks 5.1~5.4: Export test cases to Excel bytes.
    Returns (excel_bytes, filename).
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "测试用例"

    # ── Header row ──────────────────────────────────────────
    for col_idx, col_name in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=1, column=col_idx, value=col_name)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN_BORDER

    # ── Data rows ────────────────────────────────────────────
    for row_idx, case in enumerate(cases, start=2):
        row = _row_data(case)
        for col_idx, value in enumerate(row, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            cell.border = THIN_BORDER
            # Highlight warning cells
            if case.warnings:
                col_name = COLUMNS[col_idx - 1]
                if "Suite一" in col_name or "Suite二" in col_name or "Suite三" in col_name:
                    if any("Suite" in w for w in case.warnings):
                        cell.fill = WARNING_FILL
                if "用例标题" in col_name and any("标题" in w for w in case.warnings):
                    cell.fill = ERROR_FILL

    # ── Task 5.2: Merge cells for same Suite values ───────────
    _merge_suite_cells(ws, cases)

    # ── Column widths ─────────────────────────────────────────
    col_widths = [20, 20, 20, 50, 8, 20, 30, 50, 50, 20]
    for col_idx, width in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    ws.row_dimensions[1].height = 25

    # ── Task 5.4: Generate filename ───────────────────────────
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"testcases_{timestamp}.xlsx"

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.read(), filename


def _merge_suite_cells(ws, cases: list[TestCase]):
    """Task 5.2: Merge cells for consecutive rows with same Suite values."""
    if not cases:
        return

    # Merge Suite一 (col 1)
    _merge_column(ws, cases, col=1, key_fn=lambda c: c.suite1)
    # Merge Suite二 (col 2) within same Suite一
    _merge_column(ws, cases, col=2, key_fn=lambda c: (c.suite1, c.suite2 or ""))
    # Merge Suite三 (col 3) within same Suite一+二
    _merge_column(ws, cases, col=3, key_fn=lambda c: (c.suite1, c.suite2 or "", c.suite3 or ""))


def _merge_column(ws, cases: list[TestCase], col: int, key_fn):
    """Merge consecutive cells in a column with same key."""
    start_row = 2
    current_key = key_fn(cases[0])
    current_start = start_row

    for i, case in enumerate(cases[1:], start=1):
        row = start_row + i
        key = key_fn(case)
        if key != current_key:
            if row - 1 > current_start:
                ws.merge_cells(
                    start_row=current_start, start_column=col,
                    end_row=row - 1, end_column=col
                )
                merged_cell = ws.cell(row=current_start, column=col)
                merged_cell.alignment = Alignment(
                    horizontal="center", vertical="center", wrap_text=True
                )
            current_key = key
            current_start = row

    # Last group
    last_row = start_row + len(cases) - 1
    if last_row > current_start:
        ws.merge_cells(
            start_row=current_start, start_column=col,
            end_row=last_row, end_column=col
        )
        merged_cell = ws.cell(row=current_start, column=col)
        merged_cell.alignment = Alignment(
            horizontal="center", vertical="center", wrap_text=True
        )
