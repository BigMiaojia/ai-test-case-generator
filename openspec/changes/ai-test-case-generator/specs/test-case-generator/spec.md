## ADDED Requirements

### Requirement: AI + 规则双引擎生成测试用例
系统 SHALL 使用规则引擎（等价类/边界值/判定表）和 AI 引擎（语义理解/异常推断）协同生成测试用例，合并去重后输出最终用例集。

#### Scenario: 规则引擎生成基础用例
- **WHEN** 解析结果包含输入字段和约束条件
- **THEN** 规则引擎自动生成等价类划分、边界值分析用例，确保覆盖基线

#### Scenario: AI 引擎补充语义场景
- **WHEN** 规则引擎生成基础用例后
- **THEN** AI 引擎基于业务语义补充异常场景、用户行为路径和边界创意用例

#### Scenario: 合并去重
- **WHEN** 规则引擎和 AI 引擎均生成用例
- **THEN** 系统合并两份用例，去除重复项，输出统一用例集

### Requirement: 支持 2~3 级 Suite 层级分类
系统 SHALL 将生成的测试用例按照功能模块自动归类为 2~3 级 Suite 层级结构。

#### Scenario: 自动 Suite 分层
- **WHEN** 测试用例生成完成
- **THEN** 系统自动将用例归类到 Suite一（业务域）、Suite二（功能模块/页面）、Suite三（场景类型，可选）

#### Scenario: Suite 名称长度合规
- **WHEN** 自动生成 Suite 名称
- **THEN** 每级 Suite 名称 SHALL 不超过 30 个汉字，超出时自动截断并警告

### Requirement: 用例分级自动评定
系统 SHALL 根据功能重要性自动评定用例优先级（P0/P1/P2/P3）。

#### Scenario: 核心流程评为 P0
- **WHEN** 用例对应系统核心业务流程（登录/下单/支付等）
- **THEN** 系统自动标记为 P0

#### Scenario: 边界值用例评为 P2
- **WHEN** 用例为边界值或非主流场景
- **THEN** 系统自动标记为 P2 或 P3

#### Scenario: 分级不合法时回退默认值
- **WHEN** AI 输出的分级不在 P0/P1/P2/P3 范围内
- **THEN** 系统自动回退为默认值 P1

### Requirement: 用例标题长度合规
系统 SHALL 确保每条测试用例标题不超过 100 个汉字。

#### Scenario: 标题超长自动截断
- **WHEN** AI 生成的用例标题超过 100 个汉字
- **THEN** 系统自动截断至 100 字并在界面标红警告
