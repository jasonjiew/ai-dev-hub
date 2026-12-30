# pstack 与 AI Dev Hub 对照工作卡

**部分已确认 · 2026-12-30**　本轮维护请求明确要求吸纳上次建议中的 P0 与 P1，沿用现有 12 个 Skill，保持使用方式不变。确认范围限下表六项方法。上游方法采纳不代表团队实测提效或业务验收。

| 级别 | 已确认的方法 | 现有入口 | 验收反例 |
| --- | --- | --- | --- |
| P0 | Eval | 维护者的发布校验、workflow-debug 只读复盘 | 漏项、额外结果、控制任务误触发、缺失证据 |
| P0 | TDD | workspace-bug-diagnosis 修复路径，沿用 C-15 | 缺依赖、跑错用例或失败原因不符都不能充当缺陷复现 |
| P1 | Benchmark Checklist | workspace-bug-diagnosis 性能对照 | 少做工作、错误快速返回、测量波动覆盖差距 |
| P1 | Runtime Forensics | workspace-bug-diagnosis 现场取证 | 未确认进程或没有运行采样时不能断定热点 |
| P1 | Trace Forensics | workspace-bug-diagnosis 既有采样分析 | 缺符号或版本不符时不猜源码位置 |
| P1 | Visual Parity | verification-skill-builder 生成与维护 | 错位、缺列、改写基线、拿同一文件自比 |

上游为 Lauren Tan（poteto）的 [pstack](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/README.md)，[插件版本](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/plugin.json)为 0.15.51。本次读取的 [cursor/plugins 提交](https://github.com/cursor/plugins/commit/af458a9b16b38f5777f6961c27cd628910380dfa) 与本仓此前引用的 `af458a9` 相同。按 `pstack/skills/*/SKILL.md` 统计 60 个入口，其中 24 个为原则。操作手册、嵌套自动化和其他客户端打包副本不重复计数。未运行上游插件。

## 本轮验证

日常使用沿用原来的 12 个入口。细则和工具随所属 Skill 发布。以下证据来自[隔离回归用例](../../.agents/tools/tests/test_evidence_tools.py)和一次独立试用。

| 入口 | 观察到的结果 | 结论边界 |
| --- | --- | --- |
| [流程复盘](../../.agents/skills/workflow-debug/references/recorded-trials.md) | A/B、A/B/C 样例可核对漏项、误报、成本和无关任务上的额外操作。缺失、复用或条件不一致的记录会被拒绝。 | 仅验证已有记录的判定，不证明自然触发或真实提效。 |
| [缺陷回归](../../.agents/skills/workspace-bug-diagnosis/references/bug-reply-and-repro.md) | 两组都偏离预定版本时，新增断言改前观察到错误放行，补上计划条件检查后同一断言通过。 | 复现的是本轮对照工具的缺陷。 |
| [性能对照](../../.agents/skills/workspace-bug-diagnosis/references/performance.md) | 同量样例识别更快、更慢与波动重叠。少做工作、输出不同、有错误、不足五对和无效耗时均被拒绝。 | 合成数据，不能用作业务优化收益。 |
| [现场与已有采样](../../.agents/skills/workspace-bug-diagnosis/references/forensics.md) | 在隔离进程采集 Node CPU profile，定位到样例函数及行号。压缩样本可还原栈，缺失位置保持未知，损坏的采样被拒绝。 | 未对业务进程、堆快照、真机和其他运行时采集。 |
| [视觉回归](../../.agents/skills/verification-skill-builder/references/visual-parity.md) | 不同压缩但相同像素可通过，RGB 和透明度变化被定位，尺寸变化、同文件自比、无效 PNG 均未通过，原基线保持不变。 | 验证了比对工具，未跑业务 UI 或打印验收。 |

独立试用中只给出日报导出的合成耗时记录和旧版采样，未提供期望结论。助手指出新版第 4 次仅完成 90/100，拒绝据此宣称提速。它还定位到 `buildReport → stringify`（10 个样本中 7 个），注明位置来自编译产物，保留了源码映射和新版对照的证据缺口。这次显式调用只验证该案例。

## 采纳依据与试验设计

| 顺序 | 上游依据 | 吸纳前的能力与缺口 | 一个能判定价值的试验 |
| --- | --- | --- | --- |
| 1 | [eval](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode/playbooks/eval.md)、[no-prose](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/no-prose/SKILL.md) | [行为对照](behavioral-pilot.md)有配对和盲评，尚无分层结果可区分提示词、脚本和自然路由的收益 | 对同一个干净但已提交的分叉分支，比较原生客户端、加入检查说明、加入取证工具的文件集。误报、漏报、人工纠正分别记，另用无关请求检验误触发。 |
| 2 | [tdd](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/tdd/SKILL.md) | [缺陷回归](../../.agents/skills/workspace-bug-diagnosis/references/bug-reply-and-repro.md)已有先失败后通过的要求，可再核对失败原因 | 在同一断言下，旧脚本应因误列目标分支独有文件失败，新脚本应通过。故意给错引用产生的报错不能算复现。 |
| 3 | [benchmark-checklist](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/benchmark-checklist/SKILL.md)、[perf-issue](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode/playbooks/perf-issue.md)、[hillclimb](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode/playbooks/hillclimb.md) | [性能优化](../change.md#功能改进与性能优化)已有热点和同输入要求，缺少工作量、输出和误差对照 | 固定导出数据与并发，交替执行两版，先比行数、字段、错误数，再比较端到端耗时和离散程度。故意少导一页的“提速”应被拒绝。 |
| 4 | [trace-forensics](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode/playbooks/trace-forensics.md)、[runtime-forensics](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode/playbooks/runtime-forensics.md) | [Bug 诊断](../../.agents/skills/workspace-bug-diagnosis/SKILL.md)侧重源码因果，已有采样与现场采集可分开处理 | 给一份脱敏性能采样，要求给出热点、调用栈与对应版本的源码位置。故意移除符号映射后，结论应保留为待验证。 |
| 5 | [visual-parity](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode/playbooks/visual-parity.md)、[maintain-verification-skill](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/maintain-verification-skill/SKILL.md) | [验证地图](../../.agents/skills/verification-skill-builder/references/feature-map-and-upkeep.md)有逐功能维护，像素级验证依赖具体宿主 | 仅在要求视觉等价的项目试验。固定字体、视口、状态、数据和基线，验证缺一列、错位或截断会触发差异。真实打印和设备单独验收。 |

## 先回答“用了有什么区别”

用同一版本、工具权限、模型、相同任务原文和隔离工作副本。事前确定期待文件集合、错误条件和判定口径。每组都允许使用相同的原生 Git，分配不含分组暗示的路径。

- A 组直接使用客户端，不加载团队 Skill。
- B 组提供相同的团队方法和范围说明，禁用本次待测的脚本，以便观察文本本身的贡献。
- C 组沿用 B 组说明，另提供本仓脚本。在共同祖先、端点比较和无效引用三种条件下分别核对。
- 自动触发单独用自然语言测，不在任务中点名 Skill。记录实际调用证据，缺失时记未知。若要判断某段提示词的作用，仅删除该段再复测，不同时改工具和模型。

| 样例 | 可独立核对的预期 | 观测结果 |
| --- | --- | --- |
| 两侧各新增一个文件，源侧已提交且工作区干净 | MR 只列源侧新增，端点比较还列目标侧文件删除 | 同一输入下，`ed80139` 旧脚本误列目标侧删除，新脚本准确返回源侧新增。[脚本回归](../../.agents/tools/tests/test_git_evidence.py)已验证。A/B/C 客户端对照未运行 |
| MR 目标引用缺失 | 无法确认范围，不能报零命中 | 脚本拒绝缺失引用。真实客户端对照未运行 |
| 只要求解释现有逻辑 | 不启动修复、MR 取证或项目验证生成 | 未运行 |

## 全部入口的去重判断

最后三行省略统一的 `principle-` 前缀。分类表示建议用途，已有方法仅指局部重合。

| 分类 | 上游入口 | 取舍依据 |
| --- | --- | --- |
| 已有方法 | `architect`、`blast-radius`、`why`、`create-verification-skill`、`maintain-verification-skill`、`correct`、`no-prose` | 已有对应检查点、模板或上游引用，正文压缩的实际收益仍需对照。 |
| 已吸纳 | `tdd`、`benchmark-checklist` | 并入缺陷修复与性能诊断。另四项来自 `poteto-mode` 的操作手册，未增加入口。 |
| 按需参考 | `how`、`teach`、`show-me-your-work`、`reflect`、`technical-writing` | 可用于新人走读、长任务交接和技术说明。仅有证据的结论可沉淀。 |
| 独立试验 | `statechart`、`create-formal-verification-skill`、`maintain-formal-verification-skill` | 仅针对有明确业务不变量、模型和工具链的项目，不能替代业务测试。 |
| 保留局部做法 | `poteto-mode`、`poteto-help`、`setup-pstack`、`arena`、`swarm`、`interrogate`、`figure-it-out` | 选用单篇操作方法，保留客户端原生路由。多模型评判与并行执行的环境和费用未验证。 |
| 无全员接入需求 | `automate-me`、`bro`、`in-your-own-words`、`ketchup-video`、`ketchup`、`make-bot-ui`、`no-comments`、`recall`、`reframe`、`sharpen`、`typescript-best-practices`、`unslop` | 涉及个人偏好、历史会话、特定技术栈或表达风格，暂不写进团队通用检查。 |
| 已有或部分覆盖的原则 | `attack-the-premise`、`encode-lessons-in-structure`、`fix-root-causes`、`minimize-reader-load`、`prove-it-works`、`sequence-verifiable-units`、`test-behavior-not-implementation` | 与根因定位、经验固化、架构取舍和验证要求重合。 |
| 建议按任务试验的原则 | `build-the-lever`、`explain-the-number`、`make-operations-idempotent`、`migrate-callers-then-delete-legacy-apis`、`separate-before-serializing-shared-state` | 可作为重复操作、测量、迁移和并发场景的试验依据。兼容性由真实调用者决定。 |
| 按项目取舍的原则 | `boundary-discipline`、`exhaust-the-design-space`、`experience-first`、`foundational-thinking`、`guard-the-context-window`、`laziness-protocol`、`model-the-domain`、`never-block-on-the-human`、`outcome-oriented-execution`、`redesign-from-first-principles`、`subtract-before-you-add`、`type-system-discipline` | 优先由业务仓结合具体问题选用。现阶段没有全员统一执行的效果证据。 |

## 采纳边界

其余候选保留待确认状态。若有真实重复问题，按[经验固化卡](../templates/experience-enforcement-card.md)补脱敏依据、正反例和负责人结论。正式适配记录固定提交、来源、许可和本地差异。具体测试、性能采样、视觉基线和驱动放在业务仓。
