## Why

当前 D2NN 研究代码会随数据、传播、调制、读出、损失与训练协议的频繁变化而失去可复现性，单靠修改 `train.py` 或 `model.py` 无法可靠回答某个 checkpoint 来自哪套代码与配置。现在需要先建立一个足够薄、可扩展且可验证的 v0.1 框架契约，让一次实验能够被完整描述、重新构造、运行、记录、比较和追溯。

## What Changes

- 建立 `Sample -> Field -> OpticalSystem -> OutputBundle -> LossBundle` 的核心数据流与模块职责边界。
- 定义轻量 `Field` 契约：复数张量 `[B, C, H, W]`、单波长、空间采样间隔，以及振幅、相位、强度、功率和设备迁移等派生行为。
- 将 Propagation 与 Modulation 作为平级、可替换的 `Field -> Field` 光学算子，由只负责顺序组合的 `OpticalSystem` 管理，并提供默认关闭的可选 trace。
- 定义 Dataset、Encoder、Readout、Objective、Metrics 与 TrainingRecipe 的最小接口，使任务语义、光学系统和训练协议彼此解耦。
- 使用 YAML 科研概念配置与显式 Registry 组合内置或项目自定义组件，不把 Python import path 固化为公共配置契约。
- 定义一次 Run 的已解析配置、指标、checkpoint、光学产物、Git/环境信息和配置哈希等可追溯目录与清单。
- 提供一个最小 MNIST 标量、单波长、相位型 D2NN 纵切示例与测试，以验证各契约能组成可运行系统。
- v0.1 明确不实现 D2NN Skill、旧项目自动迁移、完整多波长/部分相干支持、Jones 光场、Meta-atom 后端或重量级训练框架集成；这些能力在核心契约经真实项目验证后另行提案。

## Capabilities

### New Capabilities

- `field-contract`: 定义 v0.1 复数光场的数据、物理元数据、校验与派生量契约。
- `optical-system-composition`: 定义光学算子、传播与调制解耦、顺序组合以及按需 trace 行为。
- `task-pipeline-contracts`: 定义 Sample、Encoder、Readout、OutputBundle、Objective、LossBundle、Metrics 与 TrainingRecipe 的职责和互操作边界。
- `component-configuration`: 定义基于 YAML 与 Registry 的组件解析、自定义扩展和已解析配置行为。
- `experiment-run-provenance`: 定义不可变实验快照、指标、checkpoint、artifact 和代码/环境溯源规则。
- `mnist-reference-experiment`: 定义用于验证完整 v0.1 数据流的最小 MNIST D2NN 参考实验。

### Modified Capabilities

无。

## Impact

- 新增独立 Python 包骨架、公共契约/API、配置与 Registry、训练/运行基础设施、测试、文档和参考示例。
- 预计采用 Python、PyTorch 与轻量 YAML 配置依赖；不引入 Lightning 等强约束训练框架。
- 后续研究项目将把稳定通用能力依赖于该包，实验性组件默认保留在各项目本地并通过 Registry 接入。
- 本变更会定义 v0.1 的首个公共契约；实现前没有需要兼容的既有框架 API 或历史 spec。
