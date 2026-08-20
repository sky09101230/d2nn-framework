## ADDED Requirements

### Requirement: Unique immutable run directory
每次实验启动 MUST 创建唯一 Run 目录，Run ID MUST 包含时间信息和 canonical resolved-config hash 的短前缀。新 Run MUST NOT 覆盖已有 Run 的配置、checkpoint、metrics 或 artifact。

#### Scenario: Launch the same configuration twice
- **WHEN** 相同 resolved config 在不同时间启动两次
- **THEN** 两次运行 MUST 具有不同 Run ID 和目录，但共享相同配置哈希

### Requirement: Resolved configuration snapshot
Run MUST 在执行模型更新前保存完整 resolved config 及其 canonical hash。保存后的快照 MUST 被视为不可变；任何配置变更 MUST 创建新 Run。

#### Scenario: Change a resolved parameter
- **WHEN** 调用方把传播距离从一个值改为另一个值后再次运行
- **THEN** 系统 MUST 生成不同配置哈希并创建新 Run，而不是修改旧 Run 快照

### Requirement: Provenance manifest
Run manifest MUST 至少记录 run ID、配置哈希、框架版本、命令、开始/结束时间、状态、Git commit 与 dirty 状态、Python/PyTorch/关键依赖版本、设备和操作系统信息。无法获取的字段 MUST 显式记录为 unknown，不得猜测。

#### Scenario: Run from a dirty worktree
- **WHEN** 实验在存在未提交修改的工作树中启动
- **THEN** manifest MUST 把 dirty 状态记录为 true，且不得把该 Run 标记成来自干净 commit

### Requirement: Append-only metrics and explicit completion
训练指标 MUST 以追加式机器可读记录保存，每条记录 MUST 可定位到 step/epoch、split 和命名 metric。Run 仅在必需 summary 与最终状态已落盘后才能标记为 completed；异常退出 MUST 标记 failed 或保持可识别的 incomplete 状态。

#### Scenario: Training fails after writing metrics
- **WHEN** 训练在已有若干 metrics 记录后抛出异常
- **THEN** 已写记录 MUST 保留，且 Run 状态 MUST NOT 被标记为 completed

### Requirement: Checkpoint identity and safe resume
每个 checkpoint MUST 保存 run ID、配置哈希、框架版本、训练位置以及恢复所需模型/optimizer 状态。直接恢复 MUST 拒绝配置哈希不匹配；若用户要从旧 checkpoint 开始不同配置实验，系统 MUST 创建新 Run 并记录父 checkpoint。

#### Scenario: Reject incompatible in-place resume
- **WHEN** 调用方尝试用不同配置哈希原地恢复 checkpoint
- **THEN** 恢复 MUST 失败并提示创建派生 Run，而不得静默继续

### Requirement: Structured artifact locations
Run MUST 为 checkpoints、figures、fields、phase masks、predictions 和 provenance 提供稳定目录或 manifest 类型标记；不存在的 artifact 类别可以为空，但生成的 artifact MUST 能关联到 Run 与产生步骤。

#### Scenario: Save a phase visualization
- **WHEN** 可视化器在指定训练步骤保存 phase 图
- **THEN** artifact MUST 位于当前 Run 的受管位置，并包含可关联到步骤和生成器的信息
