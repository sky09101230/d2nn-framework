## ADDED Requirements

### Requirement: Uniform optical operator contract
每个 `OpticalOperator` MUST 是 `torch.nn.Module`，其公共 forward 契约 MUST 接收一个有效 Field 并返回一个有效 Field。算子 MUST 显式校验其所需的 shape、channel 与物理元数据。

#### Scenario: Execute a compatible operator
- **WHEN** 有效 Field 被传入与其 shape 和元数据兼容的 OpticalOperator
- **THEN** 算子 MUST 返回可继续传给下一个 OpticalOperator 的有效 Field

#### Scenario: Reject an incompatible field
- **WHEN** Field 缺少算子所需语义或 shape 不兼容
- **THEN** 算子 MUST 在数值计算产生误导性结果前失败并描述不兼容项

### Requirement: Propagation and modulation separation
传播与调制 MUST 是独立的 OpticalOperator；框架 MUST NOT 要求使用把二者绑定在一起的 DiffractiveLayer 才能构造系统。

#### Scenario: Replace propagation independently
- **WHEN** 两个系统只在传播算子类型上不同而调制器配置相同
- **THEN** 两个系统 MUST 能由配置分别构造，且无需修改调制器或定义新的模型类

### Requirement: Minimal propagation operator
v0.1 MUST 提供角谱传播算子。该算子 MUST 从输入 Field 读取 wavelength 与 spacing，并从自身配置读取 distance；它 MUST NOT 维护一份会与 Field 静默冲突的波长或像素间距。

#### Scenario: Propagate using field metadata
- **WHEN** 有效标量 Field 通过已配置 distance 的角谱传播算子
- **THEN** 输出 MUST 保持 batch/channel 结构和物理元数据，并能对输入与可训练上游参数反向传播

### Requirement: Minimal phase-only modulator
v0.1 MUST 提供相位型调制算子，将输入复场乘以单位幅值复透射 `exp(i * phase)`；phase MUST 能作为可训练参数或显式固定值提供。

#### Scenario: Apply a zero phase mask
- **WHEN** 输入 Field 通过全零 phase 的相位型调制器
- **THEN** 输出 data MUST 在数值容差内等于输入 data，且物理元数据保持不变

### Requirement: Ordered optical system composition
`OpticalSystem` MUST 使用注册为子模块的有序算子集合依次执行 Field 变换。它 MUST NOT 负责 Dataset、Encoder、Readout、Objective、Optimizer 或 TrainingRecipe。

#### Scenario: Execute operators in declared order
- **WHEN** 系统由可区分效果的三个算子按顺序构造
- **THEN** forward 结果 MUST 与手工按相同顺序调用三个算子的结果一致

### Requirement: Opt-in execution trace
OpticalSystem MUST 默认只返回最终 Field；仅当调用方显式启用 trace 时，才 MUST 返回包含 input、每个算子输出和 final output 的有序、稳定命名记录。

#### Scenario: Run without trace
- **WHEN** 调用方使用默认 forward
- **THEN** 系统 MUST 返回最终 Field，且 MUST NOT 构造可访问的中间场集合

#### Scenario: Run with trace
- **WHEN** 调用方显式请求 trace
- **THEN** 系统 MUST 返回最终 Field 和按执行顺序命名的中间 Field 记录
