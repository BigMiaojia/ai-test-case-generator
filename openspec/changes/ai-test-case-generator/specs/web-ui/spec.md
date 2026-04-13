## ADDED Requirements

### Requirement: 文件上传界面
系统 SHALL 提供直观的文件上传界面，支持 PRD 文档和 UI 截图的拖拽上传。

#### Scenario: 拖拽上传文件
- **WHEN** 用户将文件拖入上传区域
- **THEN** 系统展示文件预览信息（名称、大小、类型）并开始解析

#### Scenario: 多文件同时上传
- **WHEN** 用户上传多个文件（如多张 UI 截图）
- **THEN** 系统支持批量上传，并显示各文件的解析进度

#### Scenario: 上传进度展示
- **WHEN** 文件上传和 AI 解析过程中
- **THEN** 界面显示进度条和当前处理状态（上传中/解析中/生成中）

### Requirement: 测试用例预览与编辑
系统 SHALL 提供测试用例预览表格，支持 QA 在导出前进行手动调整。

#### Scenario: 表格预览用例
- **WHEN** 测试用例生成完成
- **THEN** 界面以表格形式展示所有用例，列对应 Excel 字段，支持排序和筛选

#### Scenario: 在线编辑用例
- **WHEN** QA 发现某条用例需要修改
- **THEN** 支持点击单元格直接编辑内容，修改实时保存

#### Scenario: 字段违规高亮
- **WHEN** 某用例字段不符合规范（超长/分级非法）
- **THEN** 对应单元格标红高亮，鼠标悬停显示具体违规原因

### Requirement: Excel 下载
系统 SHALL 提供一键下载 Excel 的功能，文件命名包含生成时间戳。

#### Scenario: 下载 Excel 文件
- **WHEN** 用户点击"下载 Excel"按钮
- **THEN** 系统生成并下载文件，文件名格式为 `testcases_YYYYMMDD_HHMMSS.xlsx`

### Requirement: 脚本审核界面
系统 SHALL 提供代码高亮的脚本审核界面，支持在线编辑和批准执行。

#### Scenario: 代码高亮展示
- **WHEN** 脚本生成完成进入审核界面
- **THEN** 界面使用代码高亮展示 Python Playwright 脚本，支持按 Suite 切换查看

#### Scenario: 批准并触发执行
- **WHEN** QA 完成审核点击"批准执行"
- **THEN** 系统切换到执行日志界面，实时展示执行进度

### Requirement: 执行日志与报告界面
系统 SHALL 提供实时执行日志界面和测试报告入口。

#### Scenario: 实时日志展示
- **WHEN** 脚本执行中
- **THEN** 界面实时滚动展示执行日志，每条用例显示通过/失败状态标记

#### Scenario: 查看测试报告
- **WHEN** 执行完成
- **THEN** 界面提供"查看报告"按钮，点击在新标签页打开 Allure 报告
