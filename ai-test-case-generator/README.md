# AI Test Case Generator

AI 驱动的测试用例生成与自动化执行工具，面向 QA 团队。

输入 PRD 文档（Word/PDF/截图）+ UI 原型（Figma 静态图/截图），自动生成：
- 📊 符合内部平台格式的测试用例 Excel（可直接导入）
- 🤖 Playwright 自动化测试脚本（人工审核后执行）
- 📈 Allure 测试执行报告

## 功能特性

- **多格式文档解析**：Word、PDF、图片截图
- **UI 截图理解**：Figma 导出图 / 任意截图
- **AI + 规则双引擎**：等价类/边界值/判定表 + GPT-4o 语义补充
- **2~3 级 Suite 分层**：自动归类，符合平台导入规范
- **严格 Excel 格式**：字段合规校验、自动截断、合并单元格
- **Playwright 脚本生成**：可执行脚本，含 TODO 占位符提示
- **人工审核工作流**：审核通过后一键执行
- **实时执行日志**：WebSocket 推送，失败截图，Allure 报告

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python 3.11 + FastAPI + WebSocket |
| AI | OpenAI GPT-4o (Vision) |
| 自动化 | Playwright (Python) |
| 报告 | Allure |
| 前端 | Next.js 14 + React + TailwindCSS |
| Excel | openpyxl |

## 快速开始

### 1. 环境要求

- Python 3.11+
- Node.js 18+
- （可选）Redis（用于任务队列）

### 2. 后端启动

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器
playwright install chromium

# 配置环境变量
cp .env.example .env
# 编辑 .env，填写 OPENAI_API_KEY

# 启动服务
uvicorn main:app --reload --port 8000
```

### 3. 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

访问 http://localhost:3000 开始使用。

## 使用流程

```
1. 上传 PRD 文档（Word/PDF/截图）
        ↓
2. 上传 UI 截图（Figma 导出图/截图）
        ↓
3. 等待 AI 解析和用例生成（约 30~120 秒）
        ↓
4. 预览并编辑生成的测试用例
        ↓
5. 下载 Excel → 导入内部测试平台
        ↓
6. 审核生成的 Playwright 脚本
        ↓
7. 批准执行 → 查看 Allure 测试报告
```

## 项目结构

```
ai-test-case-generator/
├── backend/
│   ├── main.py                 # FastAPI 入口
│   ├── requirements.txt
│   ├── .env.example
│   └── app/
│       ├── api/                # API 路由
│       ├── core/               # 配置、模型、存储
│       ├── parsers/            # 文档/UI 解析器
│       ├── generators/         # 用例生成引擎
│       ├── exporters/          # Excel 导出
│       └── executor/           # 脚本执行、报告
├── frontend/
│   ├── package.json
│   ├── next.config.js
│   └── src/
│       ├── app/                # Next.js App Router
│       ├── components/         # UI 组件
│       └── lib/                # API 客户端、工具函数
└── scripts/                    # 辅助脚本
```

## 注意事项

- **OpenAI API Key**：需要有效的 GPT-4o 访问权限，如需代理配置 `OPENAI_BASE_URL`
- **Playwright 脚本**：生成的脚本含 `# TODO` 占位符，需 QA 填写实际 URL 和元素选择器
- **Excel 格式**：严格对齐 template.xlsx，Suite≤30字、标题≤100字、分级只能是 P0~P3
