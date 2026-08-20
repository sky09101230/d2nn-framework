## ADDED Requirements

### Requirement: Sample separates data from optical semantics
Dataset MUST 输出至少包含 `input`、可选 `target` 和 `metadata` 的 Sample。Dataset MUST NOT 决定输入数值被解释为振幅、强度、相位或复场；该解释属于 Encoder。

#### Scenario: Reuse one sample with different encoders
- **WHEN** 同一 Sample 分别传给振幅解释和强度开方解释的 Encoder
- **THEN** Dataset 输出保持不变，而两个 Encoder MUST 能产生各自配置所定义的 Field

### Requirement: Encoder creates a validated field
Encoder MUST 实现 `Sample -> Field`，并负责空间排布、数值到光场的映射、复数 dtype、wavelength 与 spacing。内置幅度 Encoder MUST 显式配置 `E=I` 或 `E=sqrt(I)`，不得隐式猜测输入含义。

#### Scenario: Encode normalized intensity
- **WHEN** Sample input 为非负归一化强度且 Encoder 配置为 `sqrt_intensity`
- **THEN** 输出 Field 的 amplitude MUST 等于输入强度的平方根，并包含配置指定的物理元数据

### Requirement: Task model composes task stages
TaskModel MUST 只按 `Encoder -> OpticalSystem -> Readout` 组合执行，并返回 OutputBundle。更换 Readout 或 Objective MUST NOT 要求修改 OpticalSystem 类。

#### Scenario: Reuse an optical system across tasks
- **WHEN** 同一 OpticalSystem 分别与两个兼容 Readout 组合
- **THEN** 两个 TaskModel MUST 能独立构造并复用同一光学算子契约

### Requirement: Structured readout output
Readout MUST 接收 Field 并返回 OutputBundle。OutputBundle MUST 提供稳定的 `prediction`、`field`、`measurement` 与 `aux` 槽位，并允许与当前任务无关的槽位为空。

#### Scenario: Produce a classification output
- **WHEN** 区域读出处理包含十个检测区域的输出 Field
- **THEN** OutputBundle MUST 在 prediction 或 measurement 中提供 batch 对齐的十类读出值，并保留来源 Field

### Requirement: Structured objective output
Objective MUST 接收 Sample、OutputBundle 与显式 context，并返回 LossBundle。LossBundle MUST 包含可反向传播的标量 `total` 和命名分量映射；记录用分量不得改变 total 的梯度语义。

#### Scenario: Compute a composite loss
- **WHEN** Objective 组合任务损失和功率正则项
- **THEN** LossBundle MUST 提供 `total`、`task` 与 `power`，且对 total backward MUST 更新所有相关可训练参数

### Requirement: Metrics are separate from optimization
Metrics MUST 从 Sample 与 OutputBundle 计算可记录值，并 MUST NOT 隐式调用 backward、更新模型参数或改变 optimizer 状态。

#### Scenario: Evaluate classification accuracy
- **WHEN** accuracy metric 处理 prediction 与 target
- **THEN** 它 MUST 返回 batch 对应的准确率统计且不产生参数更新

### Requirement: Training recipe owns update protocol
TrainingRecipe MUST 描述训练阶段、参与参数、冻结策略、optimizer/scheduler 与更新顺序；Trainer MUST 执行 Recipe，而不是把这些策略硬编码进 TaskModel。v0.1 MUST 提供单阶段监督训练 Recipe，并允许后续 Recipe 管理多个 optimizer。

#### Scenario: Execute one supervised update
- **WHEN** 单阶段 Recipe 收到一个 batch、TaskModel、Objective 与 optimizer
- **THEN** 它 MUST 完成 forward、loss、backward 和一次参数更新，并返回可记录的 LossBundle 与 metrics
