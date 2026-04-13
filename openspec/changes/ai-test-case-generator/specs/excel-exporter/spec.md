## ADDED Requirements

### Requirement: 严格按 template.xlsx 格式导出 Excel
系统 SHALL 将测试用例导出为严格对齐 template.xlsx 格式的 Excel 文件，列名和顺序必须完全匹配。

#### Scenario: 导出标准格式 Excel
- **WHEN** 用户点击"下载 Excel"
- **THEN** 系统生成包含列：用例Suite一、用例Suite二、用例Suite三、用例标题、用例分级、用例Tag、前置条件、执行步骤、预期结果、备注的 Excel 文件

#### Scenario: Suite 列按需保留
- **WHEN** 所有用例最多使用 3 级 Suite
- **THEN** 导出文件仅保留 Suite一/二/三 列，删除 Suite四/五 列

### Requirement: 字段合规性校验
系统 SHALL 在导出前对所有字段进行合规性校验，不合规字段自动处理并警告。

#### Scenario: Suite 名称超长截断
- **WHEN** Suite 名称超过 30 个汉字
- **THEN** 系统自动截断至 30 字，并在界面标黄警告

#### Scenario: 用例标题超长截断
- **WHEN** 用例标题超过 100 个汉字
- **THEN** 系统自动截断至 100 字，并在界面标红警告

#### Scenario: 分级字段非法值处理
- **WHEN** 用例分级字段值不在 P0/P1/P2/P3 范围内
- **THEN** 系统拒绝导出该用例，并在界面提示错误行号

#### Scenario: Tag 多值分隔符处理
- **WHEN** 用例 Tag 包含多个标签
- **THEN** 系统使用半角分号（;）分隔，每个 Tag 不超过 30 个汉字

### Requirement: 合并单元格处理
系统 SHALL 对相同 Suite 的连续用例进行合并单元格处理。

#### Scenario: 相同 Suite 合并单元格
- **WHEN** 多条用例属于同一 Suite
- **THEN** Excel 中对应 Suite 列进行合并单元格，避免导入平台时的解析歧义
