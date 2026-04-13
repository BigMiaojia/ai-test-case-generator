"""
UI Parser: Figma static exports / screenshots
Tasks 3.1 ~ 3.5
"""
import base64
import json
from pathlib import Path

from PIL import Image, ImageEnhance
from openai import AsyncOpenAI

from app.core.config import get_settings
from app.core.models import ParsedFeature

UI_EXTRACTION_PROMPT = """你是一个资深 QA 工程师，请分析这张 UI 截图，提取测试所需的信息。

请以 JSON 格式输出，结构如下：
{
  "page_name": "页面名称",
  "elements": [
    {
      "name": "元素名称",
      "type": "button|input|select|checkbox|link|table|form|nav",
      "label": "显示文本",
      "required": false,
      "validation_rules": ["规则描述"],
      "states": ["normal", "error", "disabled", "loading"]
    }
  ],
  "interaction_flows": ["步骤1: 用户点击...", "步骤2: 页面跳转到..."],
  "page_states": ["正常显示", "加载中", "空数据", "错误提示"],
  "suite_level1": "业务域（如：用户管理、订单管理）",
  "suite_level2": "页面/功能（如：登录页、注册页）"
}

只输出 JSON，不要其他内容。"""


def _enhance_image(file_path: str) -> str:
    """Task 3.1: Preprocess image - enhance contrast and upscale if needed."""
    img = Image.open(file_path)
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(1.5)
    if img.width < 800:
        ratio = 800 / img.width
        img = img.resize((int(img.width * ratio), int(img.height * ratio)), Image.LANCZOS)
    temp_path = file_path + "_enhanced.png"
    img.save(temp_path, "PNG")
    return temp_path


def _image_to_base64(file_path: str) -> str:
    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


async def _analyze_single_image(client: AsyncOpenAI, model: str, file_path: str) -> dict:
    """Task 3.2: Call GPT-4o Vision to analyze a single UI screenshot."""
    enhanced_path = _enhance_image(file_path)
    b64 = _image_to_base64(enhanced_path)
    response = await client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": UI_EXTRACTION_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "请分析这张 UI 截图："},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{b64}"},
                    },
                ],
            },
        ],
    )
    raw = response.choices[0].message.content
    try:
        return json.loads(raw)
    except Exception:
        return {"page_name": "未知页面", "elements": [], "interaction_flows": [],
                "page_states": [], "suite_level1": "未分类", "suite_level2": "未知页面"}


def _merge_ui_results(results: list[dict]) -> list[dict]:
    """Task 3.3: Merge multiple UI screenshot analysis results."""
    merged: dict[str, dict] = {}
    for r in results:
        page = r.get("page_name", "未知页面")
        if page not in merged:
            merged[page] = r
        else:
            # Merge elements
            existing_names = {e["name"] for e in merged[page].get("elements", [])}
            for elem in r.get("elements", []):
                if elem["name"] not in existing_names:
                    merged[page]["elements"].append(elem)
            # Merge flows
            merged[page]["interaction_flows"].extend(r.get("interaction_flows", []))
            # Merge states
            merged[page]["page_states"] = list(set(
                merged[page].get("page_states", []) + r.get("page_states", [])
            ))
    return list(merged.values())


def _map_suite(ui_data: dict) -> tuple[str, str]:
    """Task 3.5: Map page name to Suite hierarchy."""
    suite1 = ui_data.get("suite_level1") or ui_data.get("page_name", "未分类")
    suite2 = ui_data.get("suite_level2") or ui_data.get("page_name", "页面")
    # Truncate to 30 chars
    suite1 = suite1[:30]
    suite2 = suite2[:30]
    return suite1, suite2


async def parse_ui_screenshots(file_paths: list[str]) -> list[dict]:
    """
    Task 3.4: Parse multiple UI screenshots and return structured JSON list.
    Each item: {page_name, elements, interaction_flows, page_states, suite1, suite2}
    """
    settings = get_settings()
    client = AsyncOpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
    )

    results = []
    for fp in file_paths:
        result = await _analyze_single_image(client, settings.openai_model, fp)
        results.append(result)

    merged = _merge_ui_results(results)

    # Add suite mapping
    for item in merged:
        s1, s2 = _map_suite(item)
        item["suite1"] = s1
        item["suite2"] = s2

    return merged
