# 工作流变更记录

## 未发布 · v1.3.0-beta 修订

- 用按客户端记录归属的[安装工具](.agents/tools/README.md)替代覆盖复制和按目录名批量卸载。旧 Beta 手动副本可用单端 `install --replace` 先备份再替换。
- 自查按提交、MR 和提测分别选取差异范围。Git 取证 JSON 升级到 v2，指定基线时默认按 MR 共同基点比较。旧版完整比较调用需添加 `-Comparison Endpoints`。
- 静态校验新增正反例完整性、冲突、策略层级、独立目录与正文越界路径检查。同步维护安装指南、HTML 手册和独立业务仓模板，旧工具验收卡标记为归档。
- 将 [pstack 的六项方法](workflows/evals/pstack-adoption.md)并入现有入口。Bug 诊断增加改前失败核对、等量性能对照、现场取证和已有采样分析。验证入口按需加入视觉回归，工作流复盘可对照已有试验记录。仍为 12 个 Skill，两个手动入口和快速接入步骤不变。

## v1.3.0-beta（试用）— 2026-12-30

- **移除红线与授权约束**：删除 `POLICY.md`、`AGENTS.md` §3，以及各 Skill、模板和 `workflows/` 文档中重复的授权与禁止条款；读写、运行和推送权限由各客户端自身设置决定。保留业务代码检查点（`C-xx`）、正式文档格式规则与 `passed/failed/not-run/blocked` 状态口径。
- **Bug 诊断**：`workspace-bug-diagnosis` 改为先复现，再查引入历史；连续两次修复无效时回头验证共同前提；修复后排查同类问题。用户要求修复时，定位清楚后直接改并跑回归。
- **变更审查**：`workspace-change-review` 新增 1–5 级证据等级，每条结论标明依据强度。
- **验证 Skill**：`verification-skill-builder` 区分生成、维护、交付三种方式，新增功能地图与维护说明。
- **静态检查**：`eval_skills.py` 新增链接检查，拒绝指向 Skill 目录以外或不存在文件的链接。
- **来源**：以上方法改编自 `cursor/plugins` 的 `pstack`（MIT），上游链接固定到提交 `af458a9b16b38f5777f6961c27cd628910380dfa`，许可证文本随 Skill 分发。
- **验证**：`eval_skills.py` 12/12 通过，20 项单测通过；在临时目录按三个客户端路径演练 Bash 与 PowerShell 安装，副本与源文件一致。未测试真实客户端触发和真实业务任务，也未做新旧版本效果对比。

### 架构试点增量（并入 1.3.0-beta）

- 新增 `architecture-design` 和显式调用的 `verification-skill-builder`，共 12 个 Skill；保留独立业务仓及单一发布源定位。
- 强化变更审查的跨端影响、阅读成本与负例断言；经验卡优先验证代码/类型/静态检查/测试防线，保留既有审批与合规规则；新增行为对照评估模板。
- 更新路由用例、静态工具和单测。验证：Windows 本地独立只读检查 12/12 Skill 元数据、100 行限制、目录内链接及路由边界均无问题，`git diff --check` 通过；本机 Python 启动报 `getpath` 错误，未执行本地 suite。云端仅用本次静态校验器、测试代码与元数据快照（不含业务代码）实际运行，12/12 静态校验与 3/3 单测通过（含同入口正常/超长/重复路由正反例）。未运行其他测试、实际客户端触发、业务项目运行或三端部署，不声称已发布。

## v1.2.0 — 2026-12-21

- **定位升级为 Skill 与模板发布源**：移除 `hub-*`、`.trellis/`、`.agents/tools/workflow.py`、`.agents/tools/evidence.py`、`.claude/`、`.agent/` 与 `workflow.workspace.example.json`；重写 `README.md`（含 1.1.x 迁移指南、安全卸载与常见排查）、`AGENTS.md`（24 行）、`WORKFLOW.md`（全流程 Skill 地图）、`POLICY.md`、`CONTRIBUTING.md`（30 行）、`workflows/team-guide.md`、`workflows/architecture.md` 与 `.gitignore`。
- **10 个发布 Skill 全部自包含并补齐 Codex 元数据**：`requirement-doc-writer`、`design-doc-writer`、`fault-analysis-report-writer`、`project-plan-writer` 及既有 3 个工程 Skill 均内嵌本地 `references/`，移除仓外相对链接、内网 IP 与旧父工作区措辞；`.tools/doc-tool` 移出仓库，下载地址标记 `未知` 待补充；全部 10 个 Skill 补齐并统一 `agents/openai.yaml`；更新 `workflows/evals/skill-routing-cases.json` 并通过 `eval_skills.py` 10/10 静态校验。
- **新增「接需求」与「提交前自查」并贯穿已确认经验卡（`C-01`–`C-20`）**：新增 `requirement-intake`（澄清清单 + 跨端通用补充 + 开发准入 20 项 + 脱敏样例）与 `pre-commit-self-check`（P0/P1/待人工核实分级 + 脱敏 diff 命中样例），并将已确认经验卡同步嵌入 `workspace-bug-diagnosis`（`C-14`/`C-15`）、`design-doc-writer`（`C-04`–`C-06`）、`project-plan-writer`（`C-01`/`C-03`/`C-16`/`C-17`）与 `workspace-change-review`（`C-16`/`C-17`/`C-19`/`C-20`）。另沉淀 20 条待确认社区经验卡（`C-21`–`C-40`）于 `_work/1.2.0/cards.md`，确认前不合入 Skill。
- **四波 10 关卡全覆盖实战盲测与团队推广强化（Rounds 51–80）**：在独立零依赖靶场中对 `requirement-intake`、`pre-commit-self-check`、`workspace-bug-diagnosis`、`workspace-change-review`、`project-plan-writer` 完成两波隔离盲测（全部命中预埋缺陷、0 误报），据此统一提交前自查 6 列表头与分级标签、补齐需求澄清自包含定义与默认阻断项、新增工单 vs 代码偏差核对、显式检查导出常量删除并优化两阶段计划取整与已有破坏性脚本冻结拆项；第三波完成 `design-doc-writer`、`threat-modeling`、`fault-analysis-report-writer` 盲测（8/10 个核心 Skill 已通过真题盲测、0 误报），补齐 `C-06` 纯读/纯函数 N/A 豁免与纯 Markdown 交付模式、新增非 HCP 通用 STRIDE 建模指南、清除故障模板本机硬编码路径并统一标题层级与多缺陷 5 Whys 规则。第四波完成剩余 `requirement-doc-writer` 与 `workflow-debug` 盲测（**10/10 发布 Skill 全部通过独立盲测、0 误报**），修复需求示例断表与换行符混杂、新增三端 Skill 安装与安全卸载排障速查、补齐 Linux/macOS 只读取证命令、移动端通用 `AGENTS.md` 模板、团队群 2 周双节点试点通知模板、MR 模板防线勾选及待确认卡分级评审索引。
- **业务仓模板体系与三端一条命令安装**：提供 `hcp` 业务仓 `AGENTS.md` 草稿（`_work/1.2.0/drafts/hcp-AGENTS.md`，28 行），升级并新增 `workflows/templates/` 下的单仓 `AGENTS.md`、前端通用 `AGENTS.md`、GitLab MR、上线与回滚检查、缺陷回复、交接卡与模板索引；`README.md` 提供 Gemini CLI（`~/.gemini/skills/`）、Codex（`~/.agents/skills/`）、Claude Code（`~/.claude/skills/`）Bash/PowerShell 一条命令安装、安全卸载与 5 分钟上手指南，并在空目录演练通过。

## v1.1.0-beta — 2026-12-03

- **入口精简**：`AGENTS.md` 精简至 54 行（硬预算 ≤80 行），聚焦沟通分流、选仓、先例优先、安全护栏例外、冲突仲裁与红线；同步精简 `README.md`、`WORKFLOW.md`、`workflows/architecture.md` 与 `.agent/rules/ai-dev-hub.md`。
- **手动触发与 Codex 补齐**：4 个 `hub-*` 技能（`hub-start`、`hub-before-dev`、`hub-check`、`hub-finish`）改为显式手动触发（`disable-model-invocation: true`），并在 `.agents/skills/hub-*/agents/openai.yaml` 补齐 Codex 显式调用策略（`allow_implicit_invocation: false`）；新增技能静态评估 `.agents/tools/eval_skills.py` 与用例集 `workflows/evals/skill-routing-cases.json`。
- **老仓排雷规则按栈下沉**：将 Maven 防跳测参数下沉至 `workflows/stacks/java-cloud.md` 与 `java-legacy.md`，将密文/受控工程熔断规则下沉至 `workflows/stacks/dotnet-desktop.md`；新增 `gitlab-mr-template.md`、`handoff-card.md`、`project-agents.md` 模板。
- **测试真相解析升级**：`.agents/tools/test_truth.py` 升级至 `0.4.0`，新增 Jest/Vitest JSON 报告解析与对应单元测试。
- **只读探测与会话级环境包装**：新增只读技术栈探测脚本 `.agents/tools/detect.py` 与 Windows 会话级环境包装脚本 `.agents/tools/hub-env.cmd`。

## 1.0.0-beta — 2026-10-24

- 统一父工作区入口：拉取 main、放入独立项目、AI 打开父目录后直接描述任务，成员无需初始化或输入阶段命令。
- 四阶段 Skills 接续选仓、实施、检查和交付；任务使用独立路径与阶段材料清单，生命周期、验证事实和历史笔记各有单一来源。
- 补齐任务记录与只读续接：按成员和项目匹配，歧义时澄清，旧证据变化后重新检查；日志不自动提交 Git。
- 修复项目存在 Git 元数据但 receipt 缺少仓库版本绑定时可能错误完成的问题；缺少版本核对继续保留验证缺口。
- 增加已有 Python 的选择与缺工具降级入口，覆盖失效解释器、带空格参数和工具退出码。
- 关键需求按决策依赖澄清；缺少项目规范时从相关代码、调用方和命令提炼有出处的约定。
- 同步 README、架构、团队手册、贡献指南和客户端兼容入口。验证结果与未覆盖的客户端、业务及设备场景见[版本说明](workflows/releases/1.0.0-beta.md)。
- 版本入口统一为 1.0.0-beta；旧 tag 与 GitLab Release 清理按本次用户要求执行，历史技术记录继续保留在下文。

## 历史技术记录

以下记录用于追溯过去的改动与验证，不代表本版运行结果。

## 2026-10-22 — 薄框架与证据续接

- 明确父仓、业务仓、Skills、任务事实与客户端的单一职责；移除运行入口里的历史任务限制。
- 多仓检查支持联调归属，逐仓结果默认派生；保留旧手填视图的一致性校验，Schema 约束已知扩展。
- 新增可选交接索引、显式范围证据 capture/compare/resume；不自动执行任务或授予权限。
- 增加客户端入口同步、维护检查和分层试点验收。
- 修正已知失败被隐藏、部分执行汇总、路径别名及计划导出输入问题；验证结果见本次交付记录，真实设备/客户端验收单列。

## 第七轮整改（2026-10-22）— 复核问题修正

- 规则：实现与设计或 delta 不一致时，先判定错误在哪一侧；需求变化须先经用户确认，不为匹配代码修改已批准要求（`change.md`）。
- 校验：凡记录了执行计数，必须有版本、环境、命令和执行来源，且来源类型为 execution。
- 多仓：新增 `extensions.repository_delivery` 逐仓阶段状态；全局阶段必须等于各仓汇总；检查必须映射到所属仓。
- 测试：`test_workflow.py` 40 项、`test_test_truth.py` 36 项，共 76 项通过（上一轮 73 项）。修正过程中发现并修复一处变量先用后赋值的缺陷。未运行完整业务测试套件、L0 门禁或搬迁测试。

## 第六轮整改（2026-10-22）— 评审问题修正

- 解析器输出升到 format 2：计数键 `tests` 改为 `total`，与事实文件 `case_counts` 同名（format 1 未发布）。
- 事实校验：未执行的 `not-run` / `blocked` 仍不得带执行数量或退出码；有计数证据的部分执行可记为 `not-run`，并要求计数一致。
- 多仓：`repository_scopes` 必须逐仓一项且结构合法；新增 `check_repositories` 归属检查；无检查的仓须写 `no_check_reason`。
- 修正 `task-contract.md` 第 78 行仍要求把角色和授权写入 `repositories` 的遗漏。
- 移除未被任何工具读取的 `workflows/stacks/index.yml`（本轮新增的一项，依据评审建议）。
- 测试：`test_test_truth.py` 36 项、`test_workflow.py` 37 项，共 73 项通过（上一轮 67 项）。未运行完整业务测试套件、L0 门禁或搬迁测试。

## 第五轮整改（2026-10-22）— 静态修改与合成单元测试

- 解析器 `test_truth.py` 0.2.0 → 0.3.0：声明的目标模块若在已提供报告中没有任何范围内报告，判 `blocked` 并列入 `evidence_gaps`，不再因其他模块报告而判 `passed`；未提供任何报告仍为 `not-run`。
- `workflow.py`：`passed` 且 `skipped>0` 的检查直接拒绝，与解析器口径一致。
- `repositories` 不改 schema：每仓角色、授权出处和禁止操作写入顶层 `extensions.repository_scopes`（以 `path` 为键）。
- OpenSpec 需求权威统一为 delta spec（`change.md`），proposal 只写动机、范围、不做项。
- 新增 `workflows/stacks/index.yml` 作为栈入口查找索引；命中信号仍以 AGENTS 为唯一来源。
- 修正：计划 §11 执行报告链接改为 `../../reports/`；验证卡 C08A 的测试名与口径改为实际存在的用例；`test-truth.md` 与验证卡中的历史运行数字移至执行报告；`WORKFLOW.md` 测试措辞与 R-04 对齐。
- 测试：`test_test_truth.py` 35 项、`test_workflow.py` 32 项，共 67 项通过（新增 3 项）。未运行完整业务测试套件、L0 门禁、变异测试或搬迁测试。

## 迭代扩展与升级兼容复核 — 2026-10-21（未验证）

- 将六份栈入口、最多2个新Skill明确为本期范围，补充按真实语言/架构差异扩展、稳定入口和停用引用处理，不新增注册平台。
- 新增框架迭代/升级文档与栈入口模板；下载包升级采用基线/本地/新包差异比较，保留团队定制、业务仓、本地资料与全局配置，缺基线/并发冲突不覆盖，恢复限本次改动。
- 交接提示词与人工卡改为从当前父目录定位；原始报告路径仅作历史来源，不再成为搬迁后的前置依赖。
- 测试解析器增加kind/format_version/parser_version与输入错误契约，独立于现有task-facts 1.0；补写两项接口合成用例，未运行。
- 更新完整计划、提示词、交付清单和C09/C10人工卡。脚本、测试、校验、环境探测、模型回归与升级/恢复演练均not-run；未修改业务仓、安装依赖、提交推送或触发CI/Jenkins。
- 第三轮（2026-10-21）：解析器0.2.0改为模块限定同名判定与声明目标范围零用例判定；父工作区 unittest 64项通过，链接检查0问题；不修改业务仓，未提交推送，未触发CI/Jenkins。

## GitLab 调研落成父工作区适配 — 2026-10-21（未验证）

- 基于用户提供的两份既有报告，增加ref/活跃分支、入口优先级、编码写回、受控csproj、遗留环境前提及地区隔离规则；技术事实与授权、静态事实与运行结果分别处理。
- 增加恰六份语言/架构入口，在文件内区分WAR/Dubbo、Vue2/3/uni-app、Android新旧、.NET不同版本及iOS，不以业务仓名写死路由；Java8复用母版，Java17/512hcp按用户决定不做本期专项适配。
- 增加只读JUnit/TRX测试报告解析器及合成测试，防止跳过/忽略失败、0用例、旧报告或重复汇总假绿；补强Bug/审查2个已有Skill的链接，新增Skill为0。
- 增加实证摘录、人工验证卡、完整优化计划、交付清单及下一会话提示词；已纳入九项用户答复：main归档、npm入口、kmepms手工、不做共享仓发布/版本治理/L3。环境可达性与频率无数据，保持not-run/待团队确认。
- 状态：实现已落盘；脚本/测试/静态校验/core-stages/环境探测/业务构建/真机验证全部 `not-run`。没有提交推送、业务仓改动、依赖安装或CI/Jenkins触发。此前条目的通过记录不适用于本轮增量。

## OpenSpec 首次接入与工具准备 — 2026-10-21

- README 将免安装、免初始化说明限定为基础工作流，补充 CodeGraph 与 OpenSpec 的 CLI 安装、按业务工程初始化及客户端接入步骤。
- OpenSpec 路由补充用户明确采用、首次接入、已有变更续接和按任务裁剪；缺少 CLI 时保留规格流程，校验记为 not-run；校验和归档明确在目标业务工程目录执行。
- 验证：改动涉及的 52 个本地链接与锚点、Git 差异检查通过；命令参数已对照本机 CodeGraph 1.6.2、OpenSpec 1.14.1 的只读帮助核对。
- 未运行实际安装、项目初始化、业务构建或跨模型 core-stages 回归；上述静态检查不代表模型执行效果已验证。

## 1.0.0-beta.2 — 2026-10-21

- 项目计划 Skill 改为按实际工程调查、按功能模块生成三级 WBS，补充迁移/重构、协议版本兼容和数据迁移拆项；用户明确要求分析时，在计划表前提供简短说明。
- Codegraph 按目标业务工程查询，区分符号检索 `query` 和调用链调查 `explore`；没有 MCP 时使用现有 CLI，并记录实际使用情况。Bash 薄封装 `.tools/cg` 随仓发布。
- 新增可选的 `workflow.workspace.example.json`，补充工作区下载说明和 README 静态概览图。
- 验证：31 项轻量单元测试通过；本次改动 Markdown 的 56 个本地链接、Skill frontmatter 关键字段、名单模板 JSON、Bash 封装语法和 Git 差异检查通过。四个业务工程的现有 Codegraph 索引已抽查查询命中。
- 未运行模型评测、core-stages 全套回归、业务构建或无提示的任务流程模拟；上述检查不代表模型执行效果已验证。

## 项目计划 Skill 通用化与功能级拆分 — 2026-10-21

- `project-plan-writer` 去掉 hcp/hcp-boot-ui 等硬编码目标工程、技术栈、模块清单和文档路径；目标工程改由用户指定或按 AGENTS 选择，模块与版本从项目构建文件读取。
- 计划改为功能模块优先：一级功能/二级子功能/三级具体迁移动作，单条 0.25–1.5 人天；新增迁移/重构模式、数据迁移拆项和功能数校验，避免按工程活动堆出虚高工时。
- 代码调查按 AGENTS 的 codegraph-first 规则：CLI 可用时用 query/explore，并记录 `codegraph: used/not used`；同步更新检索约定、薄入口和示例。
- 验证：Skill 文件结构、frontmatter 和相对链接检查通过；未运行模型评测或业务构建。

## 工作区候选名单模板 — 2026-10-21

- 新增 `workflow.workspace.example.json`，提供可选本机工程名单的格式示例；复制为 `workflow.workspace.json` 后生效。
- README 使用步骤补充模板入口、候选范围和本机生效说明。
- 验证：模板 JSON 解析通过；未运行模型评测或业务构建。

## codegraph 检索规则对齐 — 2026-10-21

- codegraph 索引改为按业务工程查询，`projectPath` 从工作区根目录改为目标工程目录。
- 没有 MCP 时允许使用本机 CLI `codegraph explore -p <目标工程> "<查询>"`；明确不自行初始化、同步或重建索引。
- 验证：hcp、hcp-ui、ksyun、imms 四个工程的现有索引已抽查查询命中；未运行模型评测或业务构建。

## 新增项目计划生成 Skill — 2026-10-21

- 新增 `.agents/skills/project-plan-writer`：按团队 8 列模板生成项目计划，附团队拆解规律、估算规则、HCP 代码调查清单和 CSV→xlsx 脚本。
- AGENTS 场景表与 `change §开发计划` 接入；`.claude/skills` 和 `agents/openai.yaml` 提供客户端入口，方法仍只在 `.agents/skills` 维护。
- 验证：xlsx 渲染脚本样例通过；未运行模型评测、业务构建或真实需求生成。

## 1.0.0-beta.1 — 2026-10-21

- 主线随仓提供 DocTool 3.0.0 的 Windows x64 便携运行组件与许可、来源和逐文件摘要，团队下载整个工作空间即可调用，无需系统 Python、环境变量或初始化。
- 文档工具默认从当前工作空间定位，支持整体搬迁和带空格路径；doctor 保留可选的显式自定义入口，并报告不完整下载和无效覆盖。
- 业务工程与资料继续由父仓忽略，随仓组件使用原始字节保存；普通文档任务使用固定入口，正式 Word 刷新仍依赖本机 Word。
- 验证：31 项轻量单元测试通过，原包 SHA-256/CRC 与随仓 CLI 版本和能力查询通过。未运行模型评测、业务构建、正式文档生成或 Word 自动化。

## Claude 兼容与资料找回 — 2026-10-21

- 恢复 .claude/skills 的 7 个兼容入口，使用普通目录路由到 .agents/skills，不要求 Windows 软链接初始化。
- 保留权威 Skill 元数据，并检查用户专用触发限制、路由和入口完整性。
- 移除 .github 和 .aiassistant 两类客户端入口。
- 本机找回的 17 份功能测试报告、复测说明和推广 HTML 集中放在 reports；报告保持为本地资料，不进入框架 Git。
- 验证：27 项轻量单元测试、7 个兼容入口和文件链接检查通过，报告正文与评分文字保持原样；未运行模型评测或业务构建。

## 独立工作空间精简 — 2026-10-21（未打新 tag）

- 默认使用方式恢复为：下载框架，把业务工程放在根目录下，打开整个工作空间执行任务。
- 不再要求外部 lab、项目注册配置、Skill 链接初始化或评测环境。
- 主线移除停用的 attic、enforcement、旧文档目录和 Claude 链接修复方案；已有历史由 Git 和维护归档保留。
- 按任务加载的说明集中到 workflows，公司与项目约定放 workflows/context；事实工具归入 .agents/tools。
- 业务工程目录由父仓默认忽略，工程自己的 Git 与规则仍独立管理。
- 框架效果评测保留在独立 evaluation 分支，普通任务不运行。
- 验证：25 项轻量单元测试、Markdown 文件链接和工程忽略规则检查通过；未运行模型评测、业务构建或高成本场景。

## 1.0.0-beta — 2026-10-20

统一入口、授权红线、场景流程、公司专项方法及多客户端薄入口。旧版本曾采用外部目录布局，该布局已被上方“独立工作空间精简”替代。

## 更早版本

结构分层、场景补齐和暂停独立分发的完整过程见 Git 历史。

## 2026-10-22 第四轮静态优化（未运行验证）

- 栈入口：AGENTS 增加栈入口命中信号表；六份栈入口补充来源标注、版本分段与未覆盖边界；“现代 Java”统一为 Java 8 / Spring Cloud 微服务。
- 工作流：change.md 增加 OpenSpec 提示级输入说明、`tasks.md` 复选框格式、`--yes` 归档参数，以及需求到交付的衔接；task-contract 增加续接与旧证据、多仓协同；framework-evolution 增加续接与多仓路由，修正措辞。
- 验证卡：C10 过期表述修正；新增 C11 续接与多仓静态核对，状态 `not-run`。
- 说明：本版本未运行任何构建、测试或验证脚本；无新增 Skill，无新增 hook。
