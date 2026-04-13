## 1. 项目初始化

- [x] 1.1 创建项目目录结构（backend/frontend/scripts）
- [x] 1.2 初始化 Python FastAPI 后端项目，配置 requirements.txt
- [x] 1.3 初始化 Next.js 前端项目，配置 package.json
- [x] 1.4 配置环境变量文件（.env.example），包含 OpenAI API Key 等
- [x] 1.5 编写 README.md，说明项目启动方式和环境配置

## 2. 文档解析模块（document-parser）

- [x] 2.1 实现 Word（.docx）文件解析，使用 python-docx 提取段落和表格内容
- [x] 2.2 实现 PDF（.pdf）文件解析，使用 pdfplumber 提取文本和表格
- [x] 2.3 实现图片截图解析，调用 GPT-4o Vision API 提取 PRD 语义内容
- [x] 2.4 实现统一的文档解析接口，输出结构化 JSON（功能点/验收标准/业务规则）
- [x] 2.5 实现文件格式校验，不支持格式返回错误提示

## 3. UI 解析模块（ui-parser）

- [x] 3.1 实现 UI 截图上传和预处理（图像增强/分辨率优化）
- [x] 3.2 调用 GPT-4o Vision API 分析 UI 截图，提取页面元素和交互流程
- [x] 3.3 实现多张 UI 截图批量处理，合并为完整页面元素清单
- [x] 3.4 实现 UI 解析结构化输出 JSON（页面名称/元素列表/状态枚举）
- [x] 3.5 实现页面 Suite 映射逻辑（页面名称 → Suite 分层）

## 4. 测试用例生成模块（test-case-generator）

- [x] 4.1 实现规则引擎：等价类划分算法
- [x] 4.2 实现规则引擎：边界值分析算法
- [x] 4.3 实现规则引擎：判定表生成算法
- [x] 4.4 实现 AI 引擎：基于解析结果调用 GPT-4o 生成补充用例的 Prompt 模板
- [x] 4.5 实现用例合并去重逻辑
- [x] 4.6 实现 Suite 自动分层（2~3 级）和命名逻辑
- [x] 4.7 实现用例分级（P0~P3）自动评定逻辑
- [x] 4.8 实现字段合规性校验（Suite≤30字、标题≤100字、P级合法性）

## 5. Excel 导出模块（excel-exporter）

- [x] 5.1 实现 openpyxl 写入逻辑，严格对齐 template.xlsx 列名和顺序
- [x] 5.2 实现相同 Suite 连续用例的合并单元格处理
- [x] 5.3 实现导出前字段合规性自动截断和警告标记
- [x] 5.4 实现 Excel 文件命名（testcases_YYYYMMDD_HHMMSS.xlsx）和下载接口

## 6. Playwright 脚本生成模块（script-generator）

- [x] 6.1 设计 Playwright 脚本生成 Prompt 模板，输出 Python 测试函数
- [x] 6.2 实现脚本按 Suite 组织为独立测试文件的逻辑
- [x] 6.3 实现 Arrange/Act/Assert 三段结构的脚本框架生成
- [x] 6.4 实现 TODO 占位符注入（URL/元素选择器）
- [x] 6.5 实现关键步骤截图代码自动插入（page.screenshot()）
- [x] 6.6 实现前置条件对应的 setup 代码生成

## 7. 测试执行模块（test-executor）

- [x] 7.1 实现 Playwright 脚本异步执行接口（FastAPI BackgroundTasks）
- [x] 7.2 实现 WebSocket 实时日志推送（执行状态/每条用例结果）
- [x] 7.3 集成 Allure 报告生成（allure-python-commons）
- [x] 7.4 实现截图附件与 Allure 报告关联
- [x] 7.5 实现历史报告存储和查询接口（保留最近 10 次）
- [x] 7.6 安装并配置 Playwright 浏览器驱动（Chromium）

## 8. 后端 API 层（FastAPI）

- [x] 8.1 实现文件上传 API（POST /api/upload），支持 PRD + UI 多文件
- [x] 8.2 实现解析任务状态查询 API（GET /api/task/{task_id}/status）
- [x] 8.3 实现测试用例查询 API（GET /api/task/{task_id}/cases）
- [x] 8.4 实现测试用例更新 API（PUT /api/task/{task_id}/cases）
- [x] 8.5 实现 Excel 下载 API（GET /api/task/{task_id}/export）
- [x] 8.6 实现脚本查询 API（GET /api/task/{task_id}/scripts）
- [x] 8.7 实现脚本更新 API（PUT /api/task/{task_id}/scripts）
- [x] 8.8 实现执行触发 API（POST /api/task/{task_id}/execute）
- [x] 8.9 实现 WebSocket 执行日志推送端点（WS /ws/task/{task_id}/logs）
- [x] 8.10 实现报告列表和查询 API（GET /api/task/{task_id}/reports）

## 9. 前端界面（web-ui / Next.js）

- [x] 9.1 实现文件上传页（拖拽上传，支持 PRD + UI 分区上传，进度条展示）
- [x] 9.2 实现解析进度页（轮询任务状态，展示各阶段进度）
- [x] 9.3 实现测试用例预览表格（可编辑单元格，字段违规高亮，支持排序筛选）
- [x] 9.4 实现 Excel 下载按钮和下载逻辑
- [x] 9.5 实现脚本审核界面（代码高亮展示，按 Suite 切换，在线编辑）
- [x] 9.6 实现"批准执行"按钮和执行确认弹窗
- [x] 9.7 实现实时执行日志界面（WebSocket 连接，滚动日志，用例状态标记）
- [x] 9.8 实现测试报告入口（查看报告按钮，历史报告列表）
- [x] 9.9 实现整体导航和页面流转（步骤进度条：上传→生成→审核→执行→报告）

## 10. 集成测试与收尾

- [ ] 10.1 端到端流程测试：Word PRD + UI 截图 → Excel 下载全流程
- [ ] 10.2 端到端流程测试：PDF PRD + UI 截图 → Playwright 脚本执行全流程
- [ ] 10.3 Excel 字段合规性测试（超长截断/非法P级/Tag分隔符）
- [ ] 10.4 异常场景测试（上传不支持格式/AI 超时/执行失败）
- [ ] 10.5 完善 README.md，补充使用说明和截图
