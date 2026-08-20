## Context

仓库目前只有 OpenSpec 与 CodeGraph 初始化骨架，没有需要兼容的实现。目标用户会频繁改变数据、编码、传播、调制、读出、目标函数和训练协议；框架因此必须优先保证物理语义明确、组件可替换和实验可追溯，而不是一次覆盖所有光学模型。

v0.1 采用三层边界：本仓库提供稳定的 Framework；具体研究项目依赖 Framework 并保留本地实验组件；未来独立的 Skill 只负责初始化、审计、迁移和验证。该变更只实现第一层，并用一个 MNIST 纵切实验检验契约。

## Goals / Non-Goals

**Goals:**

- 提供一个可安装、可测试的 Python 包，其公共契约覆盖从样本到损失与 Run 产物的完整最小链路。
- 防止波长、空间采样等物理元数据在模块间静默不一致。
- 让传播和调制成为可独立替换、配置、测试和追踪的光学算子。
- 让配置描述科研概念，并能稳定解析到内置或项目自定义组件。
- 让 checkpoint、指标和图像产物能够追溯到已解析配置、代码与运行环境。
- 用小规模、可重复的 MNIST 实验验证架构，而不把模型精度当作 v0.1 的科研结论。

**Non-Goals:**

- 不在本变更中创建或发布 D2NN Skill，也不自动迁移旧项目。
- 不承诺多波长、部分相干、Jones 矢量场、Meta-atom/RCWA/FDTD 或制造约束的完整语义。
- 不提供分布式训练、远程调度、实验 WebUI 或云端 artifact store。
- 不把第三方光学库的 System API 或 Lightning 的训练生命周期设为框架核心契约。
- 不把单个研究项目中的实验性传播、调制或损失默认提升到 Framework core。

## Decisions

### 1. 使用 `src/d2nn` 的薄分层 Python 包

包按 `fields`、`optics`、`encoders`、`readouts`、`objectives`、`metrics`、`training`、`config`、`experiment` 和 `visualization` 分层，测试与示例在包外。公共 API 只导出已承诺的契约和最小内置组件。

选择该结构是为了让每个变更点对应清晰的职责边界。直接从某个现有 D2NN 仓库 fork 会继承传播与调制耦合或任务逻辑混入模型的问题；复制框架代码到每个研究项目则会让公共基础设施与实验修改再次混杂。

### 2. `Field` 是 dataclass 语义容器，不继承 `torch.Tensor`

`Field.data` 使用复数 `[B, C, H, W]` 张量；`wavelength` 和 `spacing=(dy, dx)` 使用 SI 单位的正标量。v0.1 中每个 Field 只表示一个波长，内置算子只承诺标量场 `C=1`，但数据布局保留 field-channel 维度以避免未来扩展时破坏批处理与空间轴。

`Field` 提供 amplitude、phase、intensity、power 和 `to()`，但不保存传播距离。继承 Tensor 虽然调用更短，却会引入 PyTorch subclass dispatch、序列化和 autograd 边界的额外复杂度；轻量容器更符合“物理语义在外，数值计算仍由 Tensor 完成”的目标。

### 3. 采用 operator-centric 光学系统

所有 `OpticalOperator` 都是 `nn.Module`，并遵循 `Field -> Field`。`AngularSpectrumPropagation(distance=...)` 从 Field 读取波长与采样间隔；`PhaseOnlyModulator` 只负责复数透射调制。`OpticalSystem` 使用 `nn.ModuleList` 按配置顺序执行，不自动根据绝对 z 插入传播，也不拥有 Dataset、Readout、Objective 或 Optimizer。

这比把传播与相位掩模封成一个 DiffractiveLayer 更适合研究变量隔离，也比按绝对位置自动传播的 System 更容易把传播算法本身作为实验因素。

### 4. Trace 是显式、默认关闭的观察通道

普通 forward 只返回最终 Field，不分配保存中间场的容器。显式启用 trace 时，系统返回稳定命名、保持执行顺序的中间 Field；v0.1 支持全量 trace，选择器过滤可作为兼容扩展但不是首版阻塞项。

该选择把可视化和传播调试纳入初始契约，同时避免训练默认保存每层复场造成显存增长。

### 5. 任务语义通过小型 Bundle 和组合对象连接

Dataset 输出 `Sample(input, target, metadata)`，不决定输入是振幅还是强度。Encoder 决定 `E=I` 或 `E=sqrt(I)` 等光学解释并创建 Field。`TaskModel` 只组合 Encoder、OpticalSystem 和 Readout。Readout 返回 `OutputBundle(prediction, field, measurement, aux)`；Objective 接收 sample、outputs 与 context 并返回含可微 `total` 和命名分量的 `LossBundle`。

Metrics 与 Objective 分离；TrainingRecipe 拥有阶段、冻结和更新顺序，Trainer 负责执行。v0.1 内置单阶段监督 Recipe，但接口不假定永远只有一个 optimizer。这避免以后 GAN、VAE 或两阶段训练继续堆叠到单一 `train.py`。

### 6. Hydra 负责配置组合，Registry 负责类型解析

YAML 使用稳定科研名称，例如 `type: asm`、`type: phase_only`，而不是 `_target_` Python import path。Hydra/OmegaConf 可提供分组、覆盖和已解析配置；框架 Registry 把类型名解析为构造器，并允许研究项目在解析前显式注册本地组件。

未知类型、重复注册和无效参数必须尽早失败。与完全手写配置合并相比，Hydra 已解决组合与命令行覆盖；与直接实例化 import path 相比，Registry 能让包重构不破坏实验语义。

### 7. Run 是追加式、不可覆盖的实验快照

Run ID 由 UTC 时间与 canonical resolved-config hash 的短前缀组成。每个 Run 保存 resolved config、manifest、JSONL metrics、summary、checkpoint、artifact，以及 Git、环境和系统信息。Checkpoint 元数据包含 run ID、配置哈希、框架版本和保存步数。

同名实验不会覆盖旧目录；配置变更会创建新 Run。恢复训练只允许使用匹配的配置哈希，除非调用方显式进入新 Run 并记录父 checkpoint。这样 checkpoint 身份由机器可校验元数据决定，而不是文件名猜测。

### 8. MNIST 参考实验只证明集成正确

参考实验使用标量单波长 Field、可配置的幅度/强度解释、ASM 与相位型调制交替结构、十区域读出和监督目标。测试使用内存小数据完成 CPU 前向、反向、一步更新、保存与重载；真实 MNIST 下载与较长训练属于手动示例，不作为离线测试前提。

不设准确率门槛，因为 v0.1 的目标是验证契约、梯度与溯源链路，而不是宣称一个经过调参的基准结果。

## Risks / Trade-offs

- [Field 包装会让算子代码比裸 Tensor 多一层访问] → 公共边界使用 Field，算子内部立即提取 Tensor，并保持容器 API 极薄。
- [单波长标量语义可能过早限制未来模型] → 明确保留 channel 轴与独立元数据；未来通过新 capability 引入 SpectralField/Jones 语义，不复用含糊的 C 轴。
- [全量 trace 可能保留 autograd 图并占用显存] → 默认关闭；文档将 trace 定位为分析路径，训练测试验证关闭时不保留中间容器。
- [Registry 名称可能发生冲突] → 按组件类别分 Registry，重复名称默认报错，覆盖必须显式且记录在 resolved config/manifest 中。
- [Hydra 增加依赖和学习成本] → 公共配置保持普通 YAML 概念结构；Hydra 只处理组合/覆盖，不把其 `_target_` 约定暴露为框架契约。
- [运行环境或 dirty worktree 无法完全复现] → manifest 明确记录 Git commit、dirty 状态、依赖和系统信息；dirty 状态不得伪装为可复现的干净版本。
- [MNIST 纵切通过但不能代表复杂研究任务] → 将其视为 contract smoke test，后续必须用真实 OptGAN/LightGen 类项目验证后再稳定 v0.1 API。

## Migration Plan

1. 建立包元数据、模块骨架与公共契约测试。
2. 依次实现 Field、光学算子/系统、任务 Bundle 与最小内置组件。
3. 实现 Registry、配置解析和 Run manager，并补充失败路径测试。
4. 接入 MNIST 纵切，完成 CPU smoke、梯度、checkpoint 重载和 artifact 验证。
5. 在标记 v0.1 前运行完整测试、静态检查、OpenSpec 严格校验和最小安装测试。

仓库尚无已发布实现，因此无需数据迁移；若实现不满足契约，可在发布前回退本变更的实现提交与未发布 API。

## Open Questions

- 第一个真实研究项目应选 OptGAN、LightGen 还是更小的独立 D2NN 基线，将在 MNIST 纵切完成后单独提案。
- 多波长和 Jones 场应扩展 `Field` 还是引入独立类型，需要真实用例后决定，不阻塞 v0.1。
