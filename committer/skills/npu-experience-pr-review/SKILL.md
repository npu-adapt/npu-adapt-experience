---
name: npu-experience-pr-review
description: Review and triage pull requests for the npu-adapt-experience open-source NPU adaptation experience repository, acting as the maintainer. Enforce the repository's hard admission rules (open-source model family with a real version, one atomic experience per file, kind fix or optimization with measured evidence and value), fixed Experience template, public-boundary red lines, commit/PR conventions, and merge gates. Use this skill when asked to inspect, review, approve, request changes on, or prepare/merge PRs for this repository, or to assemble accepted experiences into a clean submission.
---

# NPU 适配经验库 PR 评审

## Overview

本 skill 用于以 `npu-adapt-experience` 仓库责任人身份检视投稿 PR，判定其是否符合公开规范、是否有收录价值，并给出可执行的批准/修改/拒收意见与合并准备。所有判定必须依据仓库内公开规则文件，不得凭个人偏好新增要求或放宽准入。

评审的唯一权威来源是仓库内的公开文档，按需读取：

- `README.md`：定位、模板概览、治理与隐藏超链接禁令
- `TAXONOMY.md`：收录范围与证据标准（§0）、模型准入（§2）、目录布局（§3）、固定模板（§5）、metadata（§6）、禁止公开信息红线（§8）
- `CONTRIBUTING.md`：投稿步骤、多人投稿合并冲突、内容底线
- `docs/COMMIT_CONVENTIONS.md`：Conventional Commits、scope 词表、PR 必须关联真实 issue
- `docs/MERGE_POLICY.md`：main 门禁、Squash only、单维护者例外、一个 PR 的合并检查单、批准/修改判定
- `AGENTS.md`：AI 投稿与评审的精简约束
- `scripts/validate_repo.py`、`scripts/check_submission.py`、`scripts/check_commit_message.py`、`scripts/check_pr_issue_link.py`：机器校验实现

## 评审决策树

```
收到 PR / 待检视提交
├─ 格式门禁（机器可判）不过？ → 要求修改，引用具体校验错误
├─ 违反硬性收录范围或红线？ → 拒收 / 要求修改（不得因格式通过而合并）
├─ 无开源模型归属或无真实版本？ → 要求修改（TAXONOMY §2）
├─ 结论超出实测证据、编造数据或过度推断？ → 要求收窄结论或补测
└─ 以上全通过且有价值 → 批准内容，待 GitHub 门禁满足后合并
```

## 硬性准入与价值判断（核心）

逐篇对照 `TAXONOMY.md` §0，这是评审的第一道关，格式校验通过不等于范围合格：

1. **开源模型归属**：`model` 必须是稳定的开源模型家族标识（`TAXONOMY.md` §2）。定制工程可贡献可复用经验，但须在 `Context` 写明复用的开源组件或注明「架构关联」，不得暗示在上游原版验证过；`metadata.json` 的 `source.open_source` 必须为 true。
2. **必须有版本**：`version` 及目录名必须是实际验证的版本号（原版如 `v1`、`2.0`）或有编号的定制工程修订号（如 `custom.parking.r1`、`2.0+custom.fisheye.r1`）。不得用 `unversioned` 单独占位，不得把框架版本或工程修订号当作官方模型版本，不得猜测上游版本。
3. **`kind` 只能是二选一**：
   - `fix`：真实 NPU 适配中实际遇到的阻塞/报错/崩溃/精度或环境问题，有定位过程及已验证的修复或规避。
   - `optimization`：已能运行的 NPU 适配链路上，针对吞吐/延迟/显存/启动的优化，必须有基线、瓶颈依据、同口径前后实测和正确性回归。
4. **价值与证据边界**：一条经验只讲一个根因或一个修复/优化决策；结论只写到实测能支持的范围，区分测量、推断与未验证范围。优化只比较与结论对应的指标；减少调用次数可按执行路径报告次数前后对照，但不得把调用次数换算成耗时。禁止泛泛最佳实践、教程、论文笔记、假设故障、无实测的优化点子、debug 流水账。
5. **禁止公开信息红线**：逐项人工核对 `TAXONOMY.md` §8（凭据、个人身份与隐私、私有依赖/仓库/分支/commit、内部基础设施与组织信息、受限数据与模型、安全写法、禁止隐藏超链接）。注意自动检查只覆盖其中一部分。

详细证据标准表、字段词表、红线清单与判定话术见 `references/rubric.md`。

## 评审工作流

1. **读规则**：首次会话先读上述权威文档，尤其 `TAXONOMY.md` §0/§2/§8 与 `docs/MERGE_POLICY.md` §3。
2. **盘点 PR**：用 `git branch -a` / `git for-each-ref refs/remotes/pr` 找出待检视分支；用 `git merge-base origin/main <branch>` 与 `git diff <base>..<branch>` 确认该 PR 的**实际独有改动**，避免把旧基线导致的整库删除误当作投稿内容。
3. **逐篇核对正文**：读取每个新增的 Experience 正文与 `metadata.json`，按「硬性准入与价值判断」逐项判定；核对 `id` 与相对路径一致、frontmatter 字段齐全、正文恰好五个固定二级标题且顺序为 `Context/Analysis/Change/Verification/Limits`、正文无隐藏超链接（内部引用只能是反引号相对路径，外部来源只能是完整纯文本 URL）。
4. **跑机器校验**：优先用 `scripts/review_pr.py` 在临时副本把 PR 独有文件叠加到最新 `origin/main` 上，自动执行 diff 健全性检查、提交规范与知识库校验。也可手工运行：
   ```bash
   python scripts/check_submission.py --tests
   python scripts/check_commit_message.py --kind commit --range origin/main..HEAD
   python scripts/check_commit_message.py --kind pr-title --message "<PR title> (#<N>)"
   ```
   PR 描述中的真实 issue 关联须在 GitHub 侧由 `Commit and PR policy` 工作流核对（`Closes/Fixes/Resolves/Refs #N`，不能是 PR 编号）。
5. **给出判定**：按 `docs/MERGE_POLICY.md` §3 的措辞分类输出，引用具体条款与最小修正方式，一次列全阻塞项。禁止要求作者虚构上游版本、上传内部日志或补测未声明的收益。
6. **合并准备（按需）**：若需把多个已批准的 PR 整理成干净提交，基于最新 `origin/main` 重建分支，每个版本只提交一份 `metadata.json` 与首篇经验，其余 PR 仅保留各自独有正文，不混入各级 `index.md`。参见 `scripts/review_pr.py` 与 `references/rubric.md` 的合并检查单。

## 合并检查单（逐 PR）

- 标题与每个提交符合 `<type>(<scope>): <subject>`，加 `(#N)` 后 ≤100 字符；PR 描述关联真实 issue。
- 一个 PR 聚焦一个主题；普通投稿只含正文，新模型/版本/硬件目标另附 `metadata.json`；拒绝混入各级 `index.md`。
- 确认开源模型归属与实测版本；定制工程说明迁移条件；`unversioned` 单独占位不可接受。
- 无旧基线回退（相对 main 出现大量删除行通常是分支过期，须 rebase）、无重复 `metadata.json`。
- 逐篇证据符合硬性准入；正文无隐藏超链接；无红线信息。
- 必需检查 `Commit and PR policy`、`Validate knowledge base` 全绿，分支与 main 同步，对话已解决，至少一个非作者批准或 `@ltluchao` 单维护者 PR-only 例外。
- 使用 Squash and merge，合并后保留 head branch。

## 判定分类

- **批准**：版本可识别、范围明确、实测支撑结论、满足投稿规范；额外实验与写作偏好用普通评论并注明「不影响合并」。
- **要求修改**：指出具体条款、原文不满足处与最小修正方式；能靠收窄结论解决时优先建议改表述。无真实验证、证据矛盾、红线未脱敏、版本不合规时必须处理。
- **拒收**：教程、笔记、假设问题、无实测点子等不符合硬性准入，或重复内容、明显越界。
- **维护者跟进**：CI 待批准、同步 main、分支基线过期等流程问题单独处理，不因流程等待要求作者改经验。

## 常用命令速查

```bash
# 单个 PR 的提交规范
python scripts/check_commit_message.py --kind commit --range origin/main..<branch>
python scripts/check_commit_message.py --kind pr-title --message "<title> (#<N>)"

# 知识库全量校验（在临时副本生成索引，不改工作区）
python scripts/check_submission.py --tests

# 辅助脚本：叠加 PR 独有文件到最新 main 后做完整检查
python committer/skills/npu-experience-pr-review/scripts/review_pr.py <branch> [<branch> ...]
```

## Resources

- `references/rubric.md`：证据标准表、frontmatter 字段与目录词表、红线清单、合并检查单与评审意见模板。
- `scripts/review_pr.py`：对 PR 分支做 diff 健全性、提交规范与知识库校验的可复用脚本。
