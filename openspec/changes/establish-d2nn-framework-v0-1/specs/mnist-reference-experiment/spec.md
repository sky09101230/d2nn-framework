## ADDED Requirements

### Requirement: Complete reference configuration
框架 MUST 提供一个 MNIST 标量、单波长 D2NN 参考配置，覆盖 Dataset、Encoder、交替的 ASM/相位型 OpticalSystem、十区域 Readout、Objective、Metrics、单阶段 TrainingRecipe 和 Run 输出。

#### Scenario: Resolve the reference experiment
- **WHEN** 用户解析 MNIST 参考配置且不提供覆盖项
- **THEN** 所有组件 MUST 成功解析，resolved config MUST 包含完整默认值且不得依赖未注册的项目组件

### Requirement: Offline vertical-slice smoke test
自动化测试 MUST 使用无需网络下载的内存小数据执行参考管线的 CPU forward、loss、backward 和至少一次 optimizer step。

#### Scenario: Execute one training step offline
- **WHEN** 测试环境没有 MNIST 文件或网络连接
- **THEN** vertical-slice smoke test MUST 仍能验证输出 shape、有限 loss、非空梯度和参数更新

### Requirement: Checkpoint round-trip
参考实验 MUST 能保存并重载 checkpoint；在相同输入、模型状态和确定性设置下，重载后的 prediction MUST 与保存前在声明容差内一致。

#### Scenario: Reload a reference checkpoint
- **WHEN** 一步训练后的模型保存到 Run 并由新进程语义的对象重载
- **THEN** checkpoint 身份校验 MUST 通过，且相同 batch 的 prediction MUST 与保存前一致

### Requirement: Reproducible run artifacts
参考实验完成 smoke run 后 MUST 产生 resolved config、manifest、metrics、summary 和 checkpoint，并能由 run ID 查询。测试 MUST 验证这些文件与配置哈希相互一致。

#### Scenario: Inspect a completed smoke run
- **WHEN** reference smoke run 正常完成
- **THEN** Run MUST 标记 completed，必需文件 MUST 存在，且 manifest 与 checkpoint 中的 run ID 和配置哈希 MUST 匹配

### Requirement: No benchmark claim in v0.1
v0.1 自动验收 MUST NOT 以固定 MNIST accuracy 阈值作为框架正确性的必要条件；文档 MUST 区分 contract smoke 结果与经过调参的科研基准。

#### Scenario: Smoke run has low accuracy
- **WHEN** 小数据一步训练的 accuracy 很低但所有契约、梯度和 artifact 验证通过
- **THEN** 集成测试 MUST 通过，且输出不得被表述为模型性能基准
