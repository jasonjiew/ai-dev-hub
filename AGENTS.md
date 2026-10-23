# AI 研发流程入口

先读 [POLICY.md](POLICY.md)。本工作区按“拉取 main → 业务项目放根目录 → AI 打开父目录 → 根据任务自动加载 Skills”使用。任务开工或续接加载 [hub-start](.agents/skills/hub-start/SKILL.md)，阶段规则在 [Trellis 工作流](.trellis/workflow.md)。不要求成员先初始化或输入命令。

## 1. 选项目

- 先列根目录第一层。只有清单里存在 workflow.workspace.json 才读它；格式为 `{"projects": ["相对目录"]}`，仅限制候选范围。
- JSON 非法、含 projects 之外字段、非字符串/空串/重复项、绝对路径/glob/环境表达式、越界或不存在的目录，都停止自动选择，说明具体错误并询问目标；不回退默认值、不遍历磁盘。
- 无配置时，以第一层实际目录为候选，排除点号目录及 workflows、reports、evidence、_work、node_modules、__pycache__。解析目录链接后须仍在根目录内。用户点名优先；唯一候选可直接选择；多个候选且任务不明确时询问。
- 选定项目后按 [进仓与文件保护](workflows/repository-entry.md)核对 ref、已有修改和编码，再取该 ref 文件列表。只读真实存在且相关的入口，顺序为 AGENTS → docs → README → CLAUDE/GEMINI；不逐个猜文件名。业务代码、规范、版本与 Git 各仓独立管理。
- 先从目标项目 AGENTS 或 docs/MODULES.md 把业务词定位到模块；不全仓扫中文。检索按[代码搜索](workflows/code-search.md)：检查 .codegraph 与 CLI，已有索引且适用时优先查询；不足再限定目录用 git -C <项目> grep 或宿主搜索。按信息缺口选择工具，不按每个符号强制重复查询。结果注明 Codegraph 使用情况和影响结论的限制。
- 从工程声明确认栈后，只加载适用入口：非 WAR 的 Spring Boot/Cloud → [java-cloud](workflows/stacks/java-cloud.md)；WAR/web.xml/Dubbo → [java-legacy](workflows/stacks/java-legacy.md)；Vue/uni-app 依赖 → [web](workflows/stacks/web.md)；Android 插件或 Gradle 与 Manifest 同时存在 → [android](workflows/stacks/android.md)；桌面 csproj/sln → [dotnet-desktop](workflows/stacks/dotnet-desktop.md)；Podfile/xcodeproj → [ios](workflows/stacks/ios.md)。版本以目标工程为准；多个实际栈组合加载，未知栈走通用流程并说明专项覆盖局限。规则冲突影响方案时说明并询问。
- 选中项目后，从其明确索引或真实路径加载项目 Skills 和相关 OpenSpec。父目录启动不等于客户端自动递归发现子仓 Skills。

## 2. 选场景

根据自然语言自动读取相应 Skill 和流程；同一任务内由开工接续实施、检查和交付，不等用户再次点名。

| 用户任务 | 加载 |
| --- | --- |
| 开始或续接研发任务 | [hub-start](.agents/skills/hub-start/SKILL.md)；复杂任务按 task.json.status 续接 |
| 解释代码、调用链、现状 | [WORKFLOW 查询](WORKFLOW.md#查询)，保持只读 |
| 定位或修复 Bug | [investigation Bug](workflows/investigation.md#bug) + [workspace-bug-diagnosis](.agents/skills/workspace-bug-diagnosis/SKILL.md)；修复接续 hub-before-dev |
| 编译、CI 或测试失败 | [investigation 构建与测试失败](workflows/investigation.md#构建与测试失败) |
| 新需求、优化、重构、对接 | [change](workflows/change.md) 对应节；实施前 [hub-before-dev](.agents/skills/hub-before-dev/SKILL.md) |
| 按已确认需求/设计开发、处理评审意见 | change 开发实现或 WORKFLOW 对应节 + hub-before-dev |
| 补单元测试 | [WORKFLOW 补测试](WORKFLOW.md#补测试) |
| 审查 diff/MR | [workspace-change-review](.agents/skills/workspace-change-review/SKILL.md)，只读 |
| 代码改完后的检查与交付 | [hub-check](.agents/skills/hub-check/SKILL.md) → [hub-finish](.agents/skills/hub-finish/SKILL.md) |
| 项目计划、拆任务、估工时 | [project-plan-writer](.agents/skills/project-plan-writer/SKILL.md) |
| 正式需求、详设、故障报告 | [document](workflows/document.md) 对应节及对应团队 Skill |
| 安全整改 | [investigation 安全](workflows/investigation.md#安全整改)；仅 L3 加 threat-modeling |
| OpenSpec 提案、实现、校验、归档 | [change OpenSpec](workflows/change.md#openspec)，调用目标项目已有官方能力 |
| 多仓、跨会话、旧证据 | [task-contract](workflows/task-contract.md)；生命周期只在 task.json |
| 维护框架、规则或 Skills | [document 框架维护](workflows/document.md#框架维护) |
| 提交说明、MR 草稿、缺陷回复 | WORKFLOW 提交与 MR，或 investigation Bug 第三种 |
| 文档维护、方案评审、培训材料 | document 对应节 |
| 明确要求复盘 AI 工作流 | [workflow-debug](.agents/skills/workflow-debug/SKILL.md) |

公司模板、正式文档、开发准入、缺陷回复或提交说明出现时才读 [公司与项目约定](workflows/context/README.md)。安全、权限或隔离线索按 WORKFLOW 安全分级叠加。需要 Skill 时读取实际 SKILL.md，不只依赖名字。

## 3. 回答

先给结论，说明具体位置、行为、依据与限制。简单问题简短；复杂链路按理解需要使用结构、表格或图，不固定压成数行。实施交付说明改了什么、如何验证、还有哪些未完成；未运行如实标 not-run。

排查约 60 次工具调用或 15 分钟仍无定论时，停止扩大检索，交付最可能的结论、证据与待验证点。脚本与结构检查不代表真实业务或客户端触发已通过。
