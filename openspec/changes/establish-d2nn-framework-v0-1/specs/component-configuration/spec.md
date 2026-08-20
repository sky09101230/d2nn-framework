## ADDED Requirements

### Requirement: Concept-oriented YAML configuration
公共实验配置 MUST 使用稳定的科研类型名和参数描述组件，例如 `type: asm`，并 MUST NOT 要求用户把 Python import path 或 Hydra `_target_` 作为公共契约。

#### Scenario: Configure an optical sequence
- **WHEN** YAML 按顺序声明 `asm`、`phase_only`、`asm`
- **THEN** 配置解析 MUST 构造相同顺序的 OpticalSystem，且 resolved config 仍使用稳定类型名

### Requirement: Category-scoped component registries
框架 MUST 为 Encoder、OpticalOperator、Readout、Objective、Metric 与 TrainingRecipe 提供类别隔离的 Registry。Registry MUST 将类型名解析为构造器，并 MUST 在同类别重复注册时默认失败。

#### Scenario: Reject an accidental duplicate registration
- **WHEN** 两个组件尝试在同一类别使用相同类型名注册且未显式请求覆盖
- **THEN** Registry MUST 失败并指出冲突类型名与类别

### Requirement: Project-local extension
研究项目 MUST 能在配置解析前显式注册本地组件，并通过与内置组件相同的 `type` 机制引用它，而无需修改 Framework core。

#### Scenario: Resolve a project-local propagation
- **WHEN** 项目注册 `padded_crop_asm` 并在 YAML 中引用该类型
- **THEN** 解析器 MUST 构造项目组件，并在 resolved config 或 manifest 中记录其解析来源

### Requirement: Fail-fast configuration validation
配置解析 MUST 在训练开始前拒绝未知类型、缺少必需参数、无效参数值和不兼容组件组合。错误 MUST 指向配置路径和失败原因。

#### Scenario: Reject an unknown component type
- **WHEN** YAML 引用未注册的传播类型
- **THEN** 解析 MUST 在创建 Run 或执行模型前失败，并报告完整配置路径与可用类型

### Requirement: Deterministic resolved configuration
相同输入配置、覆盖项与 Registry 状态 MUST 生成语义相同且可 canonicalize 的 resolved config；运行时默认值 MUST 被展开后再计算配置哈希。

#### Scenario: Resolve the same experiment twice
- **WHEN** 两次解析使用相同配置、覆盖项和组件注册
- **THEN** 两个 resolved config MUST 产生相同 canonical hash
