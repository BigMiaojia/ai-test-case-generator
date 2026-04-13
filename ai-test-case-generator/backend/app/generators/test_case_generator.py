"""
Test Case Generator: Rule Engine + AI Engine
Tasks 4.1 ~ 4.8
"""
import json
import uuid
from typing import Optional

from openai import AsyncOpenAI

from app.core.config import get_settings
from app.core.models import ParsedFeature, Priority, TestCase

# ─────────────────────────────────────────
# Task 4.8: Field compliance validation
# ─────────────────────────────────────────

VALID_PRIORITIES = {"P0", "P1", "P2", "P3"}


def _truncate(s: str, max_len: int) -> tuple[str, bool]:
    """Returns (truncated_string, was_truncated)."""
    if len(s) > max_len:
        return s[:max_len], True
    return s, False


def validate_and_fix_case(case: TestCase) -> TestCase:
    """Task 4.8: Validate fields and auto-fix with warnings."""
    warnings = []

    s1, truncated = _truncate(case.suite1, 30)
    if truncated:
        warnings.append(f"Suite一超过30字已截断：{case.suite1[:35]}...")
    case.suite1 = s1

    if case.suite2:
        s2, truncated = _truncate(case.suite2, 30)
        if truncated:
            warnings.append(f"Suite二超过30字已截断")
        case.suite2 = s2

    if case.suite3:
        s3, truncated = _truncate(case.suite3, 30)
        if truncated:
            warnings.append(f"Suite三超过30字已截断")
        case.suite3 = s3

    title, truncated = _truncate(case.title, 100)
    if truncated:
        warnings.append(f"用例标题超过100字已截断")
    case.title = title

    if case.priority not in [p.value for p in Priority]:
        warnings.append(f"用例分级 '{case.priority}' 非法，已重置为 P1")
        case.priority = Priority.P1

    for i, tag in enumerate(case.tags):
        t, truncated = _truncate(tag, 30)
        if truncated:
            warnings.append(f"Tag '{tag[:15]}...' 超过30字已截断")
        case.tags[i] = t

    case.warnings = warnings
    return case


# ─────────────────────────────────────────
# Task 4.1: Equivalence class partitioning
# ─────────────────────────────────────────

def _generate_equivalence_cases(feature: ParsedFeature, suite1: str, suite2: str) -> list[TestCase]:
    cases = []
    for constraint in feature.input_constraints:
        field = constraint.get("field", "输入字段")
        required = constraint.get("required", False)
        field_type = constraint.get("type", "text")

        # Valid class
        cases.append(TestCase(
            id=str(uuid.uuid4())[:8],
            suite1=suite1, suite2=suite2, suite3="等价类测试",
            title=f"{field} 输入合法值",
            priority=Priority.P1, tags=["功能", "等价类"],
            precondition=f"页面正常显示",
            steps=f"1. 在{field}输入合法值\n2. 提交表单",
            expected="操作成功，系统正常响应",
        ))

        # Invalid class
        if required:
            cases.append(TestCase(
                id=str(uuid.uuid4())[:8],
                suite1=suite1, suite2=suite2, suite3="等价类测试",
                title=f"{field} 为空提交",
                priority=Priority.P1, tags=["功能", "等价类", "异常"],
                precondition="页面正常显示",
                steps=f"1. {field}留空\n2. 提交表单",
                expected=f'提示"{field}不能为空"',
            ))

        if field_type in ("text", "string"):
            cases.append(TestCase(
                id=str(uuid.uuid4())[:8],
                suite1=suite1, suite2=suite2, suite3="等价类测试",
                title=f"{field} 输入特殊字符",
                priority=Priority.P2, tags=["功能", "等价类", "异常"],
                precondition="页面正常显示",
                steps=f"1. 在{field}输入特殊字符如 !@#$%\n2. 提交",
                expected="系统正确处理，不崩溃",
            ))

    return cases


# ─────────────────────────────────────────
# Task 4.2: Boundary value analysis
# ─────────────────────────────────────────

def _generate_boundary_cases(feature: ParsedFeature, suite1: str, suite2: str) -> list[TestCase]:
    cases = []
    for constraint in feature.input_constraints:
        field = constraint.get("field", "输入字段")
        min_val = constraint.get("min")
        max_val = constraint.get("max")

        if min_val is not None:
            cases.append(TestCase(
                id=str(uuid.uuid4())[:8],
                suite1=suite1, suite2=suite2, suite3="边界值测试",
                title=f"{field} 输入最小值 {min_val}",
                priority=Priority.P2, tags=["功能", "边界值"],
                steps=f"1. 在{field}输入最小值 {min_val}\n2. 提交",
                expected="系统正常接受并处理",
            ))
            cases.append(TestCase(
                id=str(uuid.uuid4())[:8],
                suite1=suite1, suite2=suite2, suite3="边界值测试",
                title=f"{field} 输入小于最小值",
                priority=Priority.P2, tags=["功能", "边界值", "异常"],
                steps=f"1. 在{field}输入小于 {min_val} 的值\n2. 提交",
                expected="系统提示输入值不合法",
            ))

        if max_val is not None:
            cases.append(TestCase(
                id=str(uuid.uuid4())[:8],
                suite1=suite1, suite2=suite2, suite3="边界值测试",
                title=f"{field} 输入最大值 {max_val}",
                priority=Priority.P2, tags=["功能", "边界值"],
                steps=f"1. 在{field}输入最大值 {max_val}\n2. 提交",
                expected="系统正常接受并处理",
            ))
            cases.append(TestCase(
                id=str(uuid.uuid4())[:8],
                suite1=suite1, suite2=suite2, suite3="边界值测试",
                title=f"{field} 输入超过最大值",
                priority=Priority.P2, tags=["功能", "边界值", "异常"],
                steps=f"1. 在{field}输入超过 {max_val} 的值\n2. 提交",
                expected="系统提示输入值超出限制",
            ))

    return cases


# ─────────────────────────────────────────
# Task 4.3: Decision table
# ─────────────────────────────────────────

def _generate_decision_cases(feature: ParsedFeature, suite1: str, suite2: str) -> list[TestCase]:
    cases = []
    if len(feature.acceptance_criteria) >= 2:
        # Main flow
        cases.append(TestCase(
            id=str(uuid.uuid4())[:8],
            suite1=suite1, suite2=suite2, suite3="正向流程",
            title=f"{feature.description[:50]} 正向流程",
            priority=Priority.P0, tags=["功能", "核心流程"],
            precondition="满足所有前置条件",
            steps="\n".join(f"{i+1}. {step}" for i, step in enumerate(feature.interaction_flows[:5])) or "按正常流程操作",
            expected=feature.acceptance_criteria[0] if feature.acceptance_criteria else "操作成功",
        ))
        # Conditional flows from acceptance criteria
        for i, criteria in enumerate(feature.acceptance_criteria[1:3], 1):
            cases.append(TestCase(
                id=str(uuid.uuid4())[:8],
                suite1=suite1, suite2=suite2, suite3="条件分支",
                title=f"验收条件{i}：{criteria[:40]}",
                priority=Priority.P1, tags=["功能", "判定表"],
                steps="按对应条件操作",
                expected=criteria,
            ))
    return cases


# ─────────────────────────────────────────
# Task 4.4: AI engine
# ─────────────────────────────────────────

AI_CASE_PROMPT = """你是一个资深 QA 工程师，基于以下功能描述生成补充测试用例。

重点关注：
1. 异常场景（网络错误、超时、权限不足、数据异常）
2. 用户真实使用路径（快速操作、重复操作、并发）
3. UI 交互细节（加载状态、错误提示、空数据状态）
4. 业务规则边界（状态流转、数据一致性）

请以 JSON 数组格式输出，每条用例结构：
{
  "title": "用例标题（不超过50字）",
  "suite3": "场景分类（异常场景/UI交互/业务规则/性能边界）",
  "priority": "P0|P1|P2|P3",
  "tags": ["标签1", "标签2"],
  "precondition": "前置条件",
  "steps": "1. 步骤1\\n2. 步骤2",
  "expected": "预期结果"
}

生成 5~10 条有价值的补充用例，只输出 JSON 数组。"""


async def _generate_ai_cases(
    feature: ParsedFeature, ui_data: Optional[dict], suite1: str, suite2: str
) -> list[TestCase]:
    """Task 4.4: Use GPT-4o to generate supplementary test cases."""
    settings = get_settings()
    client = AsyncOpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
    )

    context = f"""
功能模块：{feature.module}
功能描述：{feature.description}
验收标准：{json.dumps(feature.acceptance_criteria, ensure_ascii=False)}
交互流程：{json.dumps(feature.interaction_flows, ensure_ascii=False)}
"""
    if ui_data:
        context += f"\nUI 元素：{json.dumps(ui_data.get('elements', []), ensure_ascii=False)}"
        context += f"\n页面状态：{json.dumps(ui_data.get('page_states', []), ensure_ascii=False)}"

    response = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": AI_CASE_PROMPT},
            {"role": "user", "content": context},
        ],
    )

    raw = response.choices[0].message.content
    try:
        data = json.loads(raw)
        if isinstance(data, dict):
            data = next(iter(data.values()), [])
        cases = []
        for item in data:
            cases.append(TestCase(
                id=str(uuid.uuid4())[:8],
                suite1=suite1,
                suite2=suite2,
                suite3=item.get("suite3"),
                title=item.get("title", "AI生成用例"),
                priority=item.get("priority", "P1"),
                tags=item.get("tags", []),
                precondition=item.get("precondition"),
                steps=item.get("steps"),
                expected=item.get("expected"),
            ))
        return cases
    except Exception:
        return []


# ─────────────────────────────────────────
# Task 4.5: Merge and dedup
# ─────────────────────────────────────────

def _dedup_cases(cases: list[TestCase]) -> list[TestCase]:
    """Task 4.5: Remove duplicate cases by title similarity."""
    seen_titles = set()
    result = []
    for case in cases:
        normalized = case.title.strip().lower()
        if normalized not in seen_titles:
            seen_titles.add(normalized)
            result.append(case)
    return result


# ─────────────────────────────────────────
# Task 4.6: Suite auto-hierarchy
# Task 4.7: Priority auto-assignment
# ─────────────────────────────────────────

def _assign_priority(feature: ParsedFeature, case: TestCase) -> TestCase:
    """Task 4.7: Auto-assign priority based on case characteristics."""
    title_lower = case.title.lower()
    # P0: core business keywords
    core_keywords = ["登录", "注册", "支付", "下单", "核心", "主流程", "正向"]
    if any(kw in title_lower for kw in core_keywords):
        case.priority = Priority.P0
    # P2/P3: boundary/edge case keywords
    boundary_keywords = ["边界", "最大", "最小", "特殊字符", "超长", "超出"]
    if any(kw in title_lower for kw in boundary_keywords):
        case.priority = Priority.P2
    return case


# ─────────────────────────────────────────
# Main entry: generate all test cases
# ─────────────────────────────────────────

async def generate_test_cases(
    features: list[ParsedFeature],
    ui_data_list: list[dict],
) -> list[TestCase]:
    """
    Full generation pipeline:
    Rule engine (4.1~4.3) + AI engine (4.4) → merge/dedup (4.5) → validate (4.8)
    """
    all_cases: list[TestCase] = []

    # Build UI lookup by suite
    ui_by_suite: dict[str, dict] = {}
    for ui in ui_data_list:
        key = ui.get("suite2") or ui.get("page_name", "")
        ui_by_suite[key] = ui

    for feature in features:
        # Task 4.6: Determine suite hierarchy
        suite1 = feature.module[:30]
        suite2 = (feature.sub_module or feature.module)[:30]

        # Get matching UI data
        ui_data = ui_by_suite.get(suite2) or (ui_data_list[0] if ui_data_list else None)

        # Rule engine
        rule_cases = (
            _generate_equivalence_cases(feature, suite1, suite2)
            + _generate_boundary_cases(feature, suite1, suite2)
            + _generate_decision_cases(feature, suite1, suite2)
        )

        # AI engine
        ai_cases = await _generate_ai_cases(feature, ui_data, suite1, suite2)

        # Merge
        combined = rule_cases + ai_cases

        # Priority auto-assign
        combined = [_assign_priority(feature, c) for c in combined]

        all_cases.extend(combined)

    # Dedup
    all_cases = _dedup_cases(all_cases)

    # Validate and fix fields
    all_cases = [validate_and_fix_case(c) for c in all_cases]

    return all_cases
