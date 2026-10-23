# 开源项目复核与比对（2026-10-21，第三轮）

本文件取代同日前次“搜索摘要式”快照。它记录计划 §3 的版本取舍在 2026-10-21 是否仍成立。

【核实等级】
- **官方发布页**：已打开 GitHub Releases / 官方仓库页面，读取到 Latest 标记或发布日期。
- **未读源码**：本轮没有逐个打开各项目源码或文档正文，也没有安装、运行任何工具。
- **未复核**：本轮没有可靠的官方信号，保持前次记录，不称“已确认最新”。
- 未读取业务仓；未修改任何第三方依赖。

## 比对表

| 项目 | 计划前次版本 | 本轮官方信号（来源） | 结论 | 对本框架的影响 |
| --- | --- | --- | --- | --- |
| Agent OS | 3.0.0 | 官方 Releases 显示 `Agent OS 3.0`（tag v3.0.0）为 Latest，2026-01-20 发布 [1] | 一致 | 官方说明 v3 已不做规格编写、任务拆分与实现编排，只保留标准的发现与注入。计划“不增加实现编排层”仍成立 |
| Superpowers | 7.0.0 | 官方 Releases 显示 v7.0.0 为 Latest，2026-10-10 发布 [2] | 一致 | 个别第三方聚合页仍显示 6.x，属过期信息，不采用 |
| OpenSpec | 1.14.3 | 官方 Releases 显示 v1.14.3 为 Latest（2026-10-16 签名提交） [3] | 一致 | npm 页与部分文章仍显示 1.13.x，互相矛盾，**以官方 Releases 为准** |
| Spec Kit | 1.2.2 | 官方 Releases 显示 `Spec Kit - 1.2.2` 为 Latest，2026-10-19 发布 [4] | 一致 | 部分文章仍写 1.0.x，过期，不采用 |
| BMAD | 6.12.4 | 官方 Releases 显示 v6.12.4 为 Latest（2026-10-14） [5] | 一致 | 计划取稳定 v6 线；v7 不纳入本期，若评估需单独开任务 |
| Trellis | main@f089cb3（动态加载为 beta） | 官方 Releases 页面为空（无 tag 发布）[6]；动态规范加载的 beta 描述来自前次搜索摘要，**未读官方文档正文** | 无法比对版本；能力描述未核实 | 计划按 commit 固定依据；“不默认装 Hooks、不称规则交付为权限隔离”仍按计划执行 |
| GSD Core | 1.18.0 | 原 `gsd-build/get-shit-done` 仓库已于 2026-06-26 归档、只读，README 指向 `open-gsd/gsd-core` [7][8]；`open-gsd/gsd-core` 的 v1.18.0 为 Latest，2026-10-19 发布，npm 包 `@opengsd/gsd-core@1.18.0` [9] | 版本与计划一致，但**上游已迁移** | 只能采用 open-gsd 官方发布；**不得采用旧 gsd-build 仓库**。第三方文章提到原仓库曾有可疑事件，未核实，仅作风险提示 |
| Comet | 0.4.5 | 官方 Releases 中存在 `0.4.5` tag，2026-10-10 发布，许可 MIT [10]；Releases 列表中未确认其为 Latest | 版本存在，“最新”未确认 | 计划已限定为“先比较现有评估器”，不作为普通开发前置依赖，此约束不变 |

## 对计划的修正建议（已体现在本轮文档中）

1. 计划 §3 的版本号保留为“前次核对版本”，本文件补充检索日期与差异，不把过期数字当当前事实。
2. GSD 必须写明“原仓库归档、以 open-gsd/gsd-core 为准”，否则版本号会误导采用旧仓。
3. 同名或近似项目需区分，例如 `buildermethods/agent-os` 与其他同名仓库不是同一来源，本框架只沿用前者的历史调研。
4. 第三方聚合页和搜索摘要版本滞后明显，比对只以官方发布页为优先依据；无法确认时写“未复核”。

## 来源

[1] https://github.com/buildermethods/agent-os/releases （Agent OS 3.0，v3.0.0，Latest）
[2] https://github.com/obra/superpowers/releases （v7.0.0，Latest）
[3] https://github.com/Fission-AI/OpenSpec/releases （v1.14.3，Latest）
[4] https://github.com/github/spec-kit/releases （Spec Kit - 1.2.2，Latest）
[5] https://github.com/bmad-code-org/BMAD-METHOD/releases （v6.12.4，Latest）
[6] https://github.com/mindfold-ai/Trellis/releases （页面显示 "There aren't any releases here"）
[7] https://github.com/glittercowboy/get-shit-done/releases/tag/v1.18.0 （历史仓库发布记录，搜索结果）
[8] https://github.com/gsd-build/get-shit-done/blob/main/README.md （README 指向 GSD Core；仓库归档于 2026-06-26，搜索摘要）
[9] https://github.com/open-gsd/get-shit-done-redux/releases （页面显示 v1.18.0 Latest，19 Oct；npm `@opengsd/gsd-core@1.18.0`，搜索摘要）
[10] https://github.com/rpamis/comet/releases/tag/0.4.5 （Release 0.4.5，10 Oct，搜索摘要）

注：[7][9][10] 与 [8] 来自搜索摘要中的官方仓库地址，未逐页打开正文；标注已体现在上表“结论”列。

## 补充：2026-10-22 针对具体缺口的官方核对

| 缺口 | 官方来源 | 核实结果 | 对本框架的改动 |
| --- | --- | --- | --- |
| OpenSpec 的 context / rules 是否可强制 | OpenSpec v1.14.3 `docs/customization.md`（GitHub 固定 tag） | config.yaml 支持 schema、context、rules、operations；官方明确 context 与 rules 是提示级输入，“Neither field is an enforceable check”，冲突时报告并保留控制值 | change.md 改为“提示级输入，不作为授权或验证结论” |
| tasks.md 进度如何计算 | OpenSpec CLI 文档 openspec.dev/docs/cli（最新页面，2026-10） | 只按复选框 `- [ ] 1.1 描述` 计数；纯列表计为 0 任务，validate 给出 WARNING，--strict 下失败 | change.md 增加复选框格式要求 |
| 归档命令参数 | 同上（`openspec archive --yes`） | 官方示例与参数为 `--yes` | change.md 由 `-y` 改为 `--yes` |
| 按路径声明规范何时加载 | Trellis 文档 docs.trytrellis.app 动态 Spec 加载（beta 0.7 轨道） | 规范通过 frontmatter `paths` 显式声明；没有声明的规范不自动加载；Codex 与 OpenCode 的首次修改阻断是宿主钩子行为 | 借鉴“显式路径/信号映射”，写入 AGENTS 栈入口命中信号表；不引入任何 hook，不采用其注入预算机制 |

注：Trellis 页面为 beta 文档，版本与 README 可能变化；本框架只借鉴映射思路，不据此认定其最新版本。
