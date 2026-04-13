## ADDED Requirements

### Requirement: 支持 Figma 静态图和截图上传
系统 SHALL 支持用户上传 Figma 导出的静态图片（.png/.jpg）作为 UI 输入。

#### Scenario: 上传 UI 截图
- **WHEN** 用户上传 UI 截图文件
- **THEN** 系统将图片传递给 GPT-4o Vision 进行页面结构分析

#### Scenario: 上传多张 UI 图
- **WHEN** 用户上传多张 UI 截图
- **THEN** 系统逐张分析，合并为完整的页面元素清单

### Requirement: 识别页面元素和交互流程
系统 SHALL 从 UI 截图中识别页面元素（按钮、表单、导航等）、交互状态（正常/错误/加载/成功）和操作流程。

#### Scenario: 识别表单字段
- **WHEN** UI 截图包含表单
- **THEN** 系统提取字段名称、类型（文本/下拉/复选）、必填标记、校验规则

#### Scenario: 识别交互状态
- **WHEN** UI 截图包含多种状态设计（如错误提示页面）
- **THEN** 系统识别并记录各状态，生成对应的异常场景测试点

#### Scenario: 识别页面导航和流程
- **WHEN** UI 截图包含多个页面或流程图
- **THEN** 系统提取页面跳转逻辑，生成端到端操作路径

### Requirement: 输出结构化 UI 分析结果
系统 SHALL 将 UI 解析结果输出为结构化 JSON，包含页面名称、元素列表、交互流程。

#### Scenario: 输出 UI 结构化数据
- **WHEN** UI 截图解析完成
- **THEN** 系统输出包含页面名称（Suite映射）、元素列表、状态枚举的 JSON 结构
