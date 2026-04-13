"""
Script Generator: Generate Playwright Python test scripts from test cases
Tasks 6.1 ~ 6.6
"""
import json
import re
from collections import defaultdict

from openai import AsyncOpenAI

from app.core.config import get_settings
from app.core.models import TestCase

# ─────────────────────────────────────────────────────────────
# Task 6.1: Playwright script generation prompt template
# ─────────────────────────────────────────────────────────────

SCRIPT_GENERATION_PROMPT = """你是一个资深自动化测试工程师，请根据以下测试用例生成 Playwright Python 测试脚本。

要求：
1. 使用 pytest + playwright 框架
2. 每条用例生成一个独立的 `test_` 函数
3. 函数结构遵循 Arrange / Act / Assert 三段式注释
4. 对于不确定的 URL 和元素选择器，使用 `# TODO: 填写实际URL` 注释
5. 在关键操作步骤后插入 `page.screenshot(path=f"screenshots/{用例ID}_{步骤序号}.png")`
6. 如果有前置条件，在 Arrange 段实现
7. 不要使用 sleep，改用 expect 等待

输出纯 Python 代码，不要 markdown 代码块标记。"""


def _sanitize_func_name(title: str) -> str:
    """Convert Chinese title to valid Python function name."""
    # Remove special chars, replace spaces/Chinese with underscore
    result = re.sub(r'[^\w]', '_', title)
    result = re.sub(r'_+', '_', result).strip('_')
    # Limit length
    return result[:60].lower() or "test_case"


async def _generate_script_for_cases(
    cases: list[TestCase], suite_name: str
) -> str:
    """Task 6.1~6.6: Generate Playwright script for a group of test cases."""
    settings = get_settings()
    client = AsyncOpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
    )

    cases_desc = []
    for case in cases:
        cases_desc.append({
            "id": case.id,
            "title": case.title,
            "priority": case.priority if isinstance(case.priority, str) else case.priority.value,
            "precondition": case.precondition or "",
            "steps": case.steps or "",
            "expected": case.expected or "",
        })

    prompt_user = f"""Suite: {suite_name}

测试用例列表：
{json.dumps(cases_desc, ensure_ascii=False, indent=2)}

请生成完整的 pytest + playwright 测试脚本文件。"""

    response = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": SCRIPT_GENERATION_PROMPT},
            {"role": "user", "content": prompt_user},
        ],
    )

    raw = response.choices[0].message.content
    # Strip markdown code fences if present
    raw = re.sub(r"^```python\n?", "", raw, flags=re.MULTILINE)
    raw = re.sub(r"^```\n?", "", raw, flags=re.MULTILINE)
    return raw.strip()


def _build_script_header(suite_name: str) -> str:
    """Task 6.2: Build script file header."""
    return f'''"""
Auto-generated Playwright test script
Suite: {suite_name}

IMPORTANT: Search for "# TODO" comments and fill in:
- Actual application URLs
- Actual element selectors (CSS/XPath/aria)
"""
import pytest
from playwright.sync_api import Page, expect
import os

# Create screenshots directory
os.makedirs("screenshots", exist_ok=True)

BASE_URL = "# TODO: 填写被测系统 URL，例如 http://localhost:3000"

'''


def _build_fallback_script(case: TestCase, func_name: str) -> str:
    """Task 6.3~6.6: Fallback template when AI generation fails."""
    steps_lines = ""
    if case.steps:
        for i, step in enumerate(case.steps.split("\n"), start=1):
            step = step.strip()
            if step:
                steps_lines += f'    # {step}\n'
                steps_lines += f'    # TODO: 实现步骤 {i}\n'
                steps_lines += f'    page.screenshot(path=f"screenshots/{case.id}_{i:02d}.png")\n'

    precondition_code = ""
    if case.precondition:
        precondition_code = f'    # 前置条件: {case.precondition}\n    # TODO: 实现前置条件\n'

    return f'''
def {func_name}(page: Page):
    """
    [{case.priority if isinstance(case.priority, str) else case.priority.value}] {case.title}
    Tags: {", ".join(case.tags)}
    """
    # ── Arrange ──────────────────────────────────────
{precondition_code}    page.goto(BASE_URL)  # TODO: 填写实际页面 URL

    # ── Act ──────────────────────────────────────────
{steps_lines if steps_lines else "    # TODO: 实现测试步骤\n"}
    # ── Assert ───────────────────────────────────────
    # 预期结果: {case.expected or "无"}
    # TODO: 添加断言
    pass

'''


async def generate_scripts(cases: list[TestCase]) -> dict[str, str]:
    """
    Task 6.2: Organize scripts by Suite, generate one file per Suite.
    Returns dict: {suite_filename: script_content}
    """
    # Group by suite1 + suite2
    groups: dict[str, list[TestCase]] = defaultdict(list)
    for case in cases:
        key = f"{case.suite1}__{case.suite2 or 'general'}"
        groups[key].append(case)

    scripts: dict[str, str] = {}

    for suite_key, suite_cases in groups.items():
        suite_name = suite_key.replace("__", " - ")
        # Sanitize for filename
        filename = re.sub(r'[^\w]', '_', suite_key) + ".py"

        try:
            ai_script = await _generate_script_for_cases(suite_cases, suite_name)
            header = _build_script_header(suite_name)
            # If AI script already has imports, don't double-add header
            if "import pytest" in ai_script:
                content = ai_script
            else:
                content = header + ai_script
        except Exception:
            # Fallback: generate template scripts
            header = _build_script_header(suite_name)
            body = ""
            for case in suite_cases:
                func_name = "test_" + _sanitize_func_name(case.title)
                body += _build_fallback_script(case, func_name)
            content = header + body

        scripts[filename] = content

    return scripts
