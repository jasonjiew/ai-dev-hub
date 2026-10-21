# AI 研发流程入口

适用于任意技术栈的项目工作流。按以下顺序进行：

1. 先读 [POLICY.md](POLICY.md)，内容是授权和红线。
2. 按下文选项目、选场景。
3. 只读当前场景需要的文件。

各项目自己的规则、版本、文档和 Git 仍归各项目管理。

## 1. 选项目

- 根目录文件列表里有 `workflow.workspace.json` 时才读它；没有就按下面“文件缺失”处理，不要尝试读取。格式为 `{"projects": ["相对目录", ...]}`。名单只是候选范围，不代表授权；按本次任务挑出目标项目。
- 名单无效时停止自动选择，说明具体哪项不合法，然后问用户目标项目。不回退到默认值，也不遍历磁盘。以下情况都算无效：
  - JSON 不合法。
  - 有 `projects` 以外的字段。
  - 有非字符串项、空串、重复项。
  - 有绝对路径、glob 或环境变量。
  - 目录越出根目录或不存在。
- 文件缺失时，直接根据根目录第一层清单选择工程，不要求创建配置：排除点号开头的目录，以及框架目录 `workflows/`、本地资料 `reports/`、`evidence/`、`_work/`、`node_modules/`、`__pycache__/`；其余实际目录作为候选。用户已点名的工程优先；只有一个候选时可直接选中；多个候选且任务不能明确目标时才询问。目录链接解析后仍须位于当前根目录内。
- 选中项目后，先拿到它的文件列表，再只读列表里实际存在的 `AGENTS.md`、`README*`、工程清单和相关代码。不要按常见文件名逐个试读（R-06）。技术栈以工程文件为准，不按目录名推断。
  - 列表优先用宿主的目录/文件搜索工具；允许运行命令时也可用终端列一次（两层即可）。
  - 用户禁止运行命令且没有目录工具时，从已读文件（项目 AGENTS.md、调用链里的 import/require）推出下一个要读的文件。
- 找代码时按下面的顺序做（[检索约定](workflows/code-search.md)）。开始前先检查目标工程：`test -d <工程>/.codegraph && command -v codegraph`；两者都有时优先 Codegraph，并在结果中记一行 `codegraph: used (query/explore)` 或 `codegraph: not used (原因)`。薄封装见 `.tools/cg`。
  1. 业务词（中文菜单名、禅道标题）先换成模块和类名。看目标项目自己的 AGENTS.md 或项目内的 `docs/MODULES.md`（例如 `hcp/docs/MODULES.md`，不是框架根目录）里的模块索引，不要全仓搜中文。
  2. 已建索引且 CLI 可用时，符号/路由用 `codegraph query -p <工程> "<符号>"`；调用链/影响面用 `codegraph explore -p <工程> "<范围>"`（imms 索引较大，`explore` 可能超过 60 秒，优先 `query` 或后台运行）。有 `codegraph_explore` 工具时 `projectPath` 传目标工程目录。每换一个类名、方法名就再查一次，不是只查一次。它返回的源码算已读过，同一段不要再读。薄封装：`.tools/cg <工程> symbol|area|status ...`。
  3. 索引没命中，或者要找配置、SQL、文案、前端字符串时，再用搜索工具。命令行搜索用 `git -C <项目> grep -n`，限定目录或文件类型；不要用 `Get-ChildItem -Recurse | Select-String` 扫全仓，在 Windows 上一次要几分钟。
  4. 索引或工具不可用就直接搜索。不要自己安装插件、初始化、同步或重建索引（R-01）。

## 2. 选场景

| 用户要的是 | 读 | 需要时加载的 Skill |
| --- | --- | --- |
| 解释代码、调用链、现状 | [WORKFLOW §查询](WORKFLOW.md#查询) | — |
| 定位 Bug（不修） | [investigation §Bug](workflows/investigation.md#bug) | [workspace-bug-diagnosis](.agents/skills/workspace-bug-diagnosis/SKILL.md) |
| 修复 Bug | 同上，加 [WORKFLOW §改代码](WORKFLOW.md#改代码) | 同上 |
| 编译、CI 或测试失败 | [investigation §构建与测试失败](workflows/investigation.md#构建与测试失败) | — |
| 补单元测试、提高覆盖率 | [WORKFLOW §补测试](WORKFLOW.md#补测试) | — |
| 审查 diff 或 MR | [WORKFLOW §审查](WORKFLOW.md#审查) | [workspace-change-review](.agents/skills/workspace-change-review/SKILL.md) |
| 按评审意见修改（MR 评论、走读意见） | [WORKFLOW §处理评审意见](WORKFLOW.md#处理评审意见) | — |
| 新需求、需求变化（还没成形） | [change §新需求](workflows/change.md#新需求) | — |
| 根据需求生成项目计划、拆分开发任务、估工时 | [change §开发计划](workflows/change.md#开发计划) | [project-plan-writer](.agents/skills/project-plan-writer/SKILL.md) |
| OpenSpec 变更：提案、按变更实现、校验、归档 | [change §OpenSpec](workflows/change.md#openspec) | — |
| 按已评审的需求或设计开发 | [change §开发实现](workflows/change.md#开发实现)，加 [WORKFLOW §改代码](WORKFLOW.md#改代码) | — |
| 功能改进、性能优化 | [change §优化](workflows/change.md#功能改进与性能优化) | — |
| 重构 | [change §重构](workflows/change.md#重构) | workspace-change-review |
| 第三方或协议对接 | [change §对接](workflows/change.md#第三方与协议对接) | — |
| 安全扫描整改 | [investigation §安全](workflows/investigation.md#安全整改) | threat-modeling（仅 L3） |
| 按公司模板写需求说明书或详细设计 | [document §正式需求与详设](workflows/document.md#正式需求与详设) | requirement-doc-writer、design-doc-writer |
| 文档维护、方案评审、故障报告、培训材料 | [document](workflows/document.md) 对应节 | 按文档类型选择 |
| 写提交说明、准备 MR | [WORKFLOW §提交与 MR](WORKFLOW.md#提交与-mr) | — |
| 整理缺陷回复（禅道等） | [investigation §Bug](workflows/investigation.md#bug) 第三种 | — |
| 维护本框架、规则或 Skills | [document §框架维护](workflows/document.md#框架维护) | — |
| 复盘本会话的 AI 工作流（用户明确要求时） | — | [workflow-debug](.agents/skills/workflow-debug/SKILL.md) |

- 一个任务涉及多个场景时，按实际需要组合，不给所有任务套完整流程。
- 出现权限、隔离或敏感数据线索时，叠加 [WORKFLOW §安全分级](WORKFLOW.md#安全分级)。
- 用户提到公司模板、开发准入、正式文档、缺陷回复或提交说明时，才读 [公司与项目约定](workflows/context/README.md)；其他任务不读。
- 需要 Skill 时，直接读上表链接的 `SKILL.md`，不依赖客户端自动加载。

## 3. 回答

- 先给结论。单点问题用一两句话说清三件事：位置（相对路径:行号或方法）、触发条件、后果。
- 默认不写标题、表格、代码块和读取过程，不重复总结。
- 长度按任务定：单点定位 2–4 行；调用链每个环节一行，不展开辅助函数；修复交付 3–6 行（原因与位置、改了什么、验证结果或一行命令及预期）。
- 委派或等待期间不输出进度文字，只交付最终结果。
- 及时收敛：定位或排查已调用约 60 次工具、或已用 15 分钟还没定论时，停止扩大搜索，按上面的格式交付当前最可能的结论、依据和待验证点。超时没有答复，前面的工作就全部作废。
- 未运行的验证用一句话说明。会影响可信度或授权的限制必须写出。
- 完整报告只在用户要求时才写。
