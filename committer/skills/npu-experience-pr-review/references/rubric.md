# 评审细则（rubric）

本文件汇总 `npu-adapt-experience` 评审所需的详细标准，均源自仓库公开规则。判定冲突时以仓库内原文为准。

## 1. 硬性收录范围与证据标准（`TAXONOMY.md` §0）

只收录在真实 NPU 模型适配过程中产生、能够复验的工程经验。`kind` 必须为 `fix` 或 `optimization`。

| 要记录的结论 | 足够的证据 | 不强制要求 |
|---|---|---|
| 修复了一个实际故障 | 触发条件、修前现象、具体改动和修后复验结果 | 完整报错栈、性能测试 |
| 减少了某项操作 | 同一工作负载下调用、通信、同步或重复计算等次数的前后对照，以及正确性回归 | 单项耗时、整网加速比 |
| 减少了耗时、显存或提高了吞吐 | 相同条件下所声明指标的前后实测值、单位、统计范围及正确性回归 | 其他未声称改善的指标 |

- 同口径指两边的工作负载、统计对象和单位可比；只改配置、未运行验证不算实测。
- 同批改动可以共用一次正确性回归，逐篇注明共同验证范围；只有声称某项独立贡献具体收益时，才需要能隔离该项影响的证据。只测了组合收益，就仅报告组合收益。
- 调用次数由已验证的执行路径或计数得出，不能当作计时结果，也不能据此推算设备同步次数或节省时间。
- `status: verified` 需要 `Verification` 中的实测依据，不代表独立复跑或适用于所有环境；`draft` 仅表示范围符合但证据尚待补充，不表示可收录无关内容；`reproduced` 表示现象可复现。

**禁止提交**（包括以 PR、issue、模板示例、测试数据或 README 补充形式）：通用教程/API 手册/论文笔记/新闻/路线图；未实际发生的假设故障与纯理论推导；无基线、无实测、无正确性验证的优化点子；泛泛最佳实践与感想；单纯上游发布说明或无结论的 debug 流水账；与本库模型/版本/硬件目标/阶段侧无关的片段；需本地内网复现又无法给出脱敏证据的内容。

## 2. 模型准入与版本（`TAXONOMY.md` §2、§5.1、§6）

- `model` 是检索入口，须为稳定开源模型家族标识。复用了开源组件时在 `Context` 写明组件；仅借鉴架构时明确写「架构关联」，避免暗示直接派生。
- 原版填写实际模型版本号（如 `v1`、`2.0`）；定制工程可直接使用有编号的实际修订号（如 `custom.parking.r1`），已知上游版本时可写成 `2.0+custom.parking.r1`。仅有架构关联时无需猜测上游版本或提供上游发布证明。
- **不得用 `unversioned` 单独作占位**，不得把框架版本或工程修订号当作官方模型版本。定制版的 `verified` 只覆盖该定制版。
- 多模型组合按主要相关模块归档一次，其他模型用 `tags` 标注。
- `metadata.json` 顶层键为 `schema_version`（2 或 3）、`model`、`version`、`targets`；可含 `source`，且 `source.open_source` 必须为 true。`model.slug`、`version.slug` 与目录名一致，`targets` 的键与硬件目录一致，每个 target 仅含 `display`。

## 3. 目录与固定模板（`TAXONOMY.md` §1、§3、§4、§5）

定位顺序：`模型 → 版本 → 硬件目标 → training|inference → cpu-side|npu-side`。叶子目录只放 Experience 正文，路径为 `<target>/<stage>/<side>/<slug>.md`。

frontmatter 固定 22 个字段（全部必填，禁止增删）：

```text
type, kind, id, title, summary, model, version, target, stage, side,
category, status, tags, stack_npu, stack_os, stack_python, stack_cann,
stack_driver, stack_torch, stack_torch_npu, stack_framework, updated
```

- `id` 等于相对 `models/` 路径去掉 `.md`；`model/version/target/stage/side` 与目录一致。
- `category` 词表：`launcher`、`data`、`collective`、`operator`、`dtype`、`numerics`、`evaluation`、`performance`、`environment`（与 `kind` 正交）。
- `status` 词表：`draft`、`reproduced`、`verified`、`deprecated`。
- `tags` 为非空字符串列表；`updated` 为 `YYYY-MM-DD`。
- 八个 `stack_*` 键必须全部存在，无记录写 `unknown`，不能省略或猜测。
- 正文恰好五个固定二级标题，顺序 `Context → Analysis → Change → Verification → Limits`，无其他 `##` 标题（代码块内 `#` 不算）。建议 ≤150 行，校验器上限 160 行。空项写「未验证/未记录」，不删标题。
- 一条经验只讲一个根因或一个修复/优化决策；出现两个独立问题应拆成两条并用相对路径互相引用。

四个叶子的典型判断对象：

| 叶子 | 主要判断对象 | 典型问题 |
|---|---|---|
| `training/cpu-side` | 训练进程宿主机/控制与数据供给 | DataLoader、NFS、启动入口、框架参数、HCCL 控制面与拓扑 |
| `training/npu-side` | 训练中的设备执行与数值 | 自定义算子/autograd、dtype、HCCL 数据面、HBM、损失数值 |
| `inference/cpu-side` | 推理/评估的数据与口径 | 权重/样本清单、GT 版本、前后处理、评估指标与口径 |
| `inference/npu-side` | 推理/评估中的设备执行 | 推理算子路径、dtype/allocator、分布式评估集合通信、数值与性能偏差 |

判断顺序：先确认是否模型基线差异 → 是否依赖硬件目标 → 训练还是推理 → 主要根因在宿主机控制/数据/启动路径还是设备执行/算子/通信数据面。错误栈最先出现处不等于根因所在侧。

## 4. 禁止公开的信息红线（`TAXONOMY.md` §8，须人工逐项核对）

自动检查只拦截部分内容，评审人必须人工确认：

1. **凭据与秘密**：密码、token、API key、cookie、session、私钥、证书、带凭据的连接串；已撤销/过期同样禁止。
2. **个人身份与隐私**：人名、昵称、工号、邮箱、手机号、即时通讯账号、个人目录（`/home/<name>`、`C:\Users\...`）、终端提示符、设备序列号/MAC/资产编号、未经同意的聊天/会议/工单内容。
3. **依赖与代码仓库识别信息**：私有/内部依赖的仓库名、Git URL、包名、内部模块名、分支/tag/commit、私有 fork、submodule 地址、内部制品库/镜像源、内部代码目录结构、私有 issue/PR、内部 CI 任务名、客户定制分支。对公开依赖只保留复现必需的公开包名与最小版本信息；若依赖名本身暴露内部项目，改用「内部自研扩展」等脱敏描述并说明无法公开复现的部分。
4. **内部基础设施与组织信息**：真实主机名、内网域名/IP、网卡/交换机/机架/集群/namespace、真实路径中的组织名/共享盘名、工单号、内部 Wiki/文档标题、客户名称、厂商/团队内部代号、项目代号、未公开路线图、商业数据。
5. **受限数据、模型与内容**：未授权公开的权重/checkpoint/训练代码/数据集/样本/标注/GT 清单/日志/性能数据；NDA 或出口管制内容；真实密钥截图；未修复漏洞的可利用细节。
6. **安全写法**：用 `<HOST_MOUNT_POINT>`、`<CONTAINER_NAME>`、`<NFS_SERVER>:<NFS_EXPORT>` 等与实际环境无关的占位符；硬件型号与公开软件版本（如 Ascend 910C、CANN 8.5.0、torch_npu 2.6.0）可保留。
7. **禁止隐藏超链接**（§8.7）：正文不得含 Markdown 内联/引用式链接、图片、autolink、原始 HTML 链接/嵌入标签、`javascript:`/`data:`、短链/重定向或欺骗性锚文本。内部交叉引用只写反引号中的相对路径；外部来源只写完整、原始、可见的纯文本 URL，且不能作为执行的必需前置步骤。

## 5. 提交与 PR 规范（`docs/COMMIT_CONVENTIONS.md`）

- 格式 `<type>(<scope>): <subject>`，subject ≤100 字符、末尾无句号、冒号后一个空格；有正文时第二行必须为空行。
- `type`：`feat`、`fix`、`docs`、`refactor`、`test`、`ci`、`build`、`chore`、`revert`。新增有技术结论的经验用 `feat`，纠正已有结论用 `fix`。
- `scope`：仓库级 `repo`/`governance`/`ci`/`tools`/`tests`；模型内容 `<model>/<version>/<stage>/<side>`；跨结构 `models`/`templates`/`docs`。只用 `[a-z0-9._+-]` 与 `/` 分层。
- Squash 合并会自动追加 ` (#PR号)`，标题连同后缀须 ≤100 字符。
- PR 描述必须含 `Closes #N` / `Fixes #N` / `Resolves #N` / `Refs #N` 之一，指向当前仓库真实存在的 **Issue**（不能是 PR 编号），由 `scripts/check_pr_issue_link.py` 通过 GitHub API 核对。

## 6. 合并检查单与判定（`docs/MERGE_POLICY.md` §3）

- main 只接受 PR：至少 1 个非作者批准、必需检查 `Commit and PR policy` 与 `Validate knowledge base` 全绿、分支与 main 同步、对话已解决、线性历史、Squash only、禁止强推/删除，自动合并关闭。
- 单维护者例外：`@ltluchao` 临时 PR-only bypass，确认检查全绿、对话已解决并自查后通过 PR 流程手动合并；第二位 Write 评审人加入后应移除。
- 符合公开规则即批准；额外实验、补测更多平台、措辞偏好标「不影响合并」；要求修改须引用条款、指出原文不满足处与最小修正方式，一次列全；CI/同步等流程问题单独作为「维护者跟进」，不据此要求作者改经验。

## 7. 常见评审陷阱（来自实际检视）

- **旧基线回退**：PR 相对 `origin/main` 出现大量删除行，多因分叉于过期 main（且可能缺当前必需脚本/workflow）。须 rebase 或重建干净分支，仅保留自身正文。
- **同版本多 PR 重复元数据**：新版本被多个 PR 同时引入时，每份都带 `metadata.json` 和首篇经验。按 `CONTRIBUTING.md`「多人投稿与合并冲突」，先合入版本 `metadata.json` + 首篇经验，其余投稿从最新 main 创建、只带各自正文。
- **优化无正确性回归**：`kind: optimization` 仅报耗时/次数而无正确性回归，或结论超出实测（如 E2E 波动大于收益却宣称端到端加速），要求补回归或收窄结论。
- **fix 名不副实**：只有瓶颈判定流程或诊断方法、未落地已验证修复/规避，且无优化实测，不满足任一 `kind`。
- **红线灰区**：定制 SDK 名、内部 fork 的 commit 号/分支名/补丁名、`DrivingSDK` 类工程标识等，须按 §8.3/§8.4 人工确认公开授权并按需脱敏为「定制版/内部自研补丁」。
- **调用次数换算耗时**：把操作次数减少直接写成节省时间或同步次数，须驳回该表述，只保留次数对照。
