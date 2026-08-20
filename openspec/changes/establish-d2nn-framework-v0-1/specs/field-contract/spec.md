## ADDED Requirements

### Requirement: Canonical complex field representation
框架 MUST 用轻量 `Field` 对象表示单个平面上的光场，其 `data` MUST 是 rank-4 复数 `torch.Tensor`，轴顺序为 `[B, C, H, W]`。v0.1 中一个 Field MUST 对应一个波长，内置光学算子 MUST 支持 `C=1` 的标量场。

#### Scenario: Construct a valid scalar field
- **WHEN** 调用方使用形状 `[B, 1, H, W]` 的复数 Tensor、正波长和正 spacing 创建 Field
- **THEN** Field 被创建且保持 batch、field-channel 与空间轴语义

#### Scenario: Reject invalid field data
- **WHEN** 调用方使用实数 Tensor、非 rank-4 Tensor 或非正空间尺寸创建 Field
- **THEN** 构造过程 MUST 失败并指出违反的 Field 契约

### Requirement: Physical metadata ownership
Field MUST 保存正的 `wavelength` 与 `spacing=(dy, dx)`，公共接口 MUST 规定二者使用 SI 单位。Field MUST NOT 把传播距离作为 v0.1 的固有元数据。

#### Scenario: Reject invalid physical metadata
- **WHEN** wavelength、dy 或 dx 为零、负数或非有限值
- **THEN** Field 构造过程 MUST 失败且不得生成部分有效对象

### Requirement: Derived optical quantities
Field MUST 提供 amplitude、phase 和 intensity，其中 intensity MUST 等于 `abs(data) ** 2`。`power()` MUST 对最后两个空间轴求和，并保留 batch 与 field-channel 轴。

#### Scenario: Derive quantities from a known complex field
- **WHEN** Field 包含数值已知的复数元素
- **THEN** amplitude、phase、intensity 与 power MUST 与 PyTorch 参考计算在容差内一致

### Requirement: Device and dtype transfer
Field MUST 提供 `to(...)` 行为，把底层 data 按 PyTorch 语义迁移到目标设备或复数 dtype，同时保留 wavelength 与 spacing。

#### Scenario: Move a field without losing metadata
- **WHEN** 调用方对 Field 执行支持的设备或 dtype 迁移
- **THEN** 返回的 Field MUST 使用迁移后的 data，并保持原物理元数据不变

### Requirement: Autograd preservation
Field 的派生属性和 `to(...)` MUST 保持 PyTorch autograd 链路，不得隐式 detach 或转换为 NumPy。

#### Scenario: Backpropagate through field intensity
- **WHEN** 由需要梯度的复数 Tensor 构造 Field 并对 intensity 的标量归约执行 backward
- **THEN** 梯度 MUST 回传到底层 Tensor
