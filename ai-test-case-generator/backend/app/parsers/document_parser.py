"""
Document Parser: Word / PDF / Image screenshot
Tasks 2.1, 2.2, 2.3, 2.4, 2.5
"""
import base64
import json
from pathlib import Path
from typing import Any

import docx
import pdfplumber
from PIL import Image, ImageEnhance
from openai import AsyncOpenAI

from app.core.config import get_settings
from app.core.models import ParsedFeature

SUPPORTED_EXTENSIONS = {".docx", ".pdf", ".png", ".jpg", ".jpeg"}


def validate_file_format(filename: str) -> None:
    """Task 2.5: Validate file format, raise ValueError if unsupported."""
    ext = Path(filename).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"不支持的文件格式：{ext}。支持的格式：{', '.join(SUPPORTED_EXTENSIONS)}"
        )


def _parse_word(file_path: str) -> str:
    """Task 2.1: Extract text from .docx using python-docx."""
    doc = docx.Document(file_path)
    parts = []
    for para in doc.paragraphs:
        if para.text.strip():
            parts.append(para.text.strip())
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                parts.append(row_text)
    return "\n".join(parts)


def _parse_pdf(file_path: str) -> str:
    """Task 2.2: Extract text and tables from .pdf using pdfplumber."""
    parts = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                parts.append(text.strip())
            tables = page.extract_tables()
            for table in tables:
                for row in table:
                    row_text = " | ".join(str(cell or "").strip() for cell in row if cell)
                    if row_text:
                        parts.append(row_text)
    return "\n".join(parts)


def _enhance_image(file_path: str) -> str:
    """Task 3.1 (shared): Enhance image quality before sending to Vision API."""
    img = Image.open(file_path)
    # Enhance contrast
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(1.5)
    # Upscale if too small
    if img.width < 800:
        ratio = 800 / img.width
        img = img.resize((int(img.width * ratio), int(img.height * ratio)), Image.LANCZOS)
    # Save to temp path
    temp_path = file_path + "_enhanced.png"
    img.save(temp_path, "PNG")
    return temp_path


def _image_to_base64(file_path: str) -> str:
    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


PRD_EXTRACTION_PROMPT = """你是一个资深 QA 工程师，请从以下 PRD 文档内容中提取测试所需的结构化信息。

请以 JSON 格式输出，结构如下：
[
  {
    "module": "功能模块名称",
    "sub_module": "子模块名称（可选）",
    "description": "功能描述",
    "acceptance_criteria": ["验收标准1", "验收标准2"],
    "input_constraints": [
      {"field": "字段名", "type": "类型", "min": "最小值", "max": "最大值", "required": true}
    ],
    "ui_elements": [],
    "interaction_flows": ["操作步骤1", "操作步骤2"],
    "states": ["正常状态", "异常状态"]
  }
]

只输出 JSON，不要其他内容。"""


async def parse_prd_document(file_path: str, filename: str) -> list[ParsedFeature]:
    """
    Task 2.4: Unified document parsing interface.
    Dispatches to Word/PDF/Image parser, then calls GPT-4o for structured extraction.
    """
    settings = get_settings()
    client = AsyncOpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
    )

    ext = Path(filename).suffix.lower()

    if ext == ".docx":
        text_content = _parse_word(file_path)
        messages = [
            {"role": "system", "content": PRD_EXTRACTION_PROMPT},
            {"role": "user", "content": f"PRD 文档内容：\n\n{text_content}"},
        ]
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            response_format={"type": "json_object"},
        )
        raw = response.choices[0].message.content

    elif ext == ".pdf":
        text_content = _parse_pdf(file_path)
        messages = [
            {"role": "system", "content": PRD_EXTRACTION_PROMPT},
            {"role": "user", "content": f"PRD 文档内容：\n\n{text_content}"},
        ]
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            response_format={"type": "json_object"},
        )
        raw = response.choices[0].message.content

    else:
        # Task 2.3: Image screenshot via GPT-4o Vision
        enhanced_path = _enhance_image(file_path)
        b64 = _image_to_base64(enhanced_path)
        messages = [
            {"role": "system", "content": PRD_EXTRACTION_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "请分析这张 PRD 截图，提取功能点和验收标准："},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{b64}"},
                    },
                ],
            },
        ]
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
        )
        raw = response.choices[0].message.content

    # Parse JSON response
    try:
        data = json.loads(raw)
        if isinstance(data, dict):
            # Handle wrapped response like {"features": [...]}
            data = next(iter(data.values())) if data else []
        return [ParsedFeature(**item) for item in data]
    except Exception:
        # Fallback: return minimal feature
        return [ParsedFeature(module="未知模块", description=raw[:200])]
