## ADDED Requirements

### Requirement: 人工审核脚本工作流
系统 SHALL 在脚本执行前提供人工审核界面，QA 确认后方可触发执行。

#### Scenario: 展示待审核脚本
- **WHEN** 脚本生成完成
- **THEN** 系统在 Web 界面展示所有生成的脚本内容，支持代码高亮查看

#### Scenario: QA 修改脚本
- **WHEN** QA 在审核界面发现脚本需要调整
- **THEN** 系统支持在线编辑，修改后保存

#### Scenario: QA 批准执行
- **WHEN** QA 点击"批准并执行"按钮
- **THEN** 系统开始异步执行 Playwright 测试脚本

### Requirement: 异步执行与实时日志
系统 SHALL 异步执行测试脚本，并通过 WebSocket 实时推送执行日志到前端界面。

#### Scenario: 实时日志推送
- **WHEN** 脚本执行过程中
- **THEN** 系统通过 WebSocket 实时推送每条用例的执行状态（运行中/通过/失败）和日志

#### Scenario: 执行完成通知
- **WHEN** 所有脚本执行完成
- **THEN** 系统展示执行摘要（通过数/失败数/跳过数）并提供报告入口

### Requirement: 生成 Allure 测试报告
系统 SHALL 在脚本执行完成后自动生成 Allure 测试报告，并在 Web 界面内嵌展示。

#### Scenario: 生成报告
- **WHEN** 测试执行完成
- **THEN** 系统自动运行 `allure generate` 生成 HTML 报告

#### Scenario: 报告包含截图
- **WHEN** 测试执行过程中有截图
- **THEN** Allure 报告中每条失败用例附带对应截图

#### Scenario: 历史报告保留
- **WHEN** 用户多次执行测试
- **THEN** 系统保留最近 10 次执行报告，支持历史对比查看
