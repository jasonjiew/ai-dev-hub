# 任务事实与验证命令卡

## 当前 Trellis 任务载体

新复杂任务的生命周期只在 .trellis/tasks/<任务>/task.json；事实保存为该目录的 facts.json，结构继续兼容本文的 task-facts 1.0。任务状态使用 planning / in_progress / dev_done / completed，检查状态和实现进度继续沿用既有证据字段。实施完成的 delivery.implementation.status 使用既有枚举 done，不改成 passed。

AI 根据 Skills 自动建立和衔接任务；普通成员无需运行下列维护命令。正文需求、设计、OpenSpec 和项目任务仍指向原件，详见 [Trellis 工作流](../.trellis/workflow.md)。旧 task-facts 只作历史证据，不自动转换为已完成任务。


只有在以下情况，且输出范围已获准时，才使用一个 `task-facts.json`（普通任务见 [WORKFLOW §记录](../WORKFLOW.md#记录)）：

- 客户故障需要从排障交接到报告。
- 复杂的多阶段任务。
- 多仓证据需要结构化交接。

Bug 场景可以把文件命名为 `incident-facts.json`。两者结构相同，同一个任务只维护一份。

- 模板：[templates/task-facts.json](templates/task-facts.json)
- Schema：[schemas/task-facts.schema.json](schemas/task-facts.schema.json)

## 字段要点

| 字段 | 记录什么 |
| --- | --- |
| scope / repositories | scope 记录授权出处（用户原话）、允许和禁止的操作。`repositories` 条目只允许 `path / head / base / diff_scope`；每仓的角色、授权出处和禁止操作写入顶层 `extensions.repository_scopes`，以仓库 `path` 为键（每个 `repositories[].path` 一项，`prohibited` 为字符串数组）；检查归属写入 `extensions.check_repositories`（检查 ID → 仓库路径或非空路径数组，联调可属于多个仓）；没有检查的仓须在其 `repository_scopes` 项中写 `no_check_reason`。JSON 本身不是授权凭证（R-02） |
| sources / claims | 证据 ID 和定位。每条结论标为 reported、static、runtime 或 hypothesis 之一 |
| checks | 类型、版本、环境、命令、结果（R-08）、实际用例数、退出码、证据引用。计划执行和实际执行分开记 |
| delivery | 实现、静态检查、运行验证、部署、客户恢复，分别记状态（R-10）。不涉及的阶段写 `not-applicable` 并说明原因 |
| incident | 只在需要故障报告时填写：真实影响、定级、审批、现场版本和事件时间（都要有来源） |
| todos / artifacts | 待补项、负责人和期限（未知填 null）、产物位置 |

未知值填 `null`，并加一条待补项。模板和示例不能当作真实证据。

## 校验工具

以下命令都是只读的，输出 JSON。退出码含义：0 表示结构一致，1 表示发现矛盾，2 表示输入错误。退出码为 0 不代表任务已经闭环。

```bash
python .agents/tools/workflow.py validate '<事实文件绝对路径>'
python .agents/tools/workflow.py summary  '<事实文件绝对路径>'
```

## 验证命令卡

禁测或缺环境时，给一张可以直接复制执行的命令卡。命令卡不代表已经执行，也不代表获得了执行授权。卡上写清：

- 目标项目的绝对路径。
- 已有的测试类、测试方法或脚本。
- 完整命令和必要的开关。
- 环境和数据前提。
- 预期断言。
- 结果报告的位置。

不要编造不存在的脚本或命令。核实不了的命令，写明还缺什么信息。

Java 项目额外注意两点：

- 从获准的非敏感配置片段确认 POM / Surefire 的 `skipTests`、`maven.test.skip` 和 `testFailureIgnore`；含凭据的 POM 不整文件读取或输出。报告已给出的属性事实可直接引用。
- 定向命令和报告有效性按 [测试真相](test-truth.md) 及项目实际测试框架处理；聚合构建中没有匹配测试的模块不能借其他模块的成功冒充通过。可选只读报告解析器见该页，解析结果不替代执行证据。

## 存放位置

- 框架仓只放框架本身。任务证据和故障报告常含客户、现场或缺陷信息，放在目标工程或公司约定指定的位置；团队共享框架仓时不提交到框架仓。
- 新复杂任务默认放在本地 .trellis/tasks/<任务>/facts.json；旧 evidence/tasks 继续可读，不自动搬迁。故障报告放在目标项目或公司指定位置；没有约定时使用本地 evidence/fault-reports。
- `_work/` 只放可以重新生成的中间文件。

交接时携带三样东西：事实文件及其 SHA-256、必要的证据、待补清单。不携带整段历史对话。

## 续接与旧证据

适用于跨会话或跨人接手的复杂任务。普通任务不要求落盘。

1. **从本轮明确续接的项目、Trellis 任务路径、事实文件或任务卡开始。** Trellis 按[会话续接](../.trellis/workflow.md#会话记忆与经验回写)使用只读 resume 恢复当前材料和本任务笔记；有多个候选时不默认接管。显式事实文件、任务卡或证据目录按用户指定的范围读取，历史笔记不承担当前授权或验证。先用上文的 `validate` 与 `summary` 确认结构；交接时携带的 SHA-256 不一致就停止沿用，并说明差异。
2. **逐项核对证据是否仍有效。** 每条已记录的检查至少比对：ref 或 HEAD 是否变化、工作树与差异范围是否变化、报告文件的 SHA-256 是否变化、命令与工具版本是否变化、工程配置（POM、csproj、package、Gradle 等）是否变化。任一项变化，该检查降为「需重取」，不得沿用旧的 `passed`。
3. **无法比对就标未知。** 缺 SHA、缺报告、无 Git 或只有口头描述时，状态写 `not-run` 并列为待补，不因“上次通过”而默认通过。
4. **完成步骤不等于已验证。** 续接时已勾选的步骤只说明当时做过；验证状态以运行记录为准，且只能由本次获准的执行更新。
5. **未知版本或格式不冒充。** 事实文件或报告的生产者、格式版本不认识时，按 [框架迭代](framework-evolution.md) 的旧证据约定处理：说明不支持，人工核对，不按当前字段默认值补齐。
6. **续接后更新记录。** 每次续接写明：读取了哪份事实文件、哪些证据失效、哪些待补项已关闭、本次新增了哪些证据。
注：`workflow.py validate` 只检查结构与来源引用，不做 ref 比对。`summary` 输出事实文件的 `facts_sha256`；`snapshot --root <父目录> --rule <规则文件>` 记录 POLICY、AGENTS、WORKFLOW 及指定规则的 SHA-256。它只是文件快照，不证明规则已加载或已授权。文件与 Git 摘要可用下述 evidence.py 辅助；未记录的环境、工具、外部依赖和范围完整性仍须人工核对。

## 多仓协同

只有同一目标跨越调用、协议或数据边界时使用（见 [WORKFLOW §多项目联动](../WORKFLOW.md#多项目联动)）。

1. **先列仓库清单。** 每个仓写明角色（提供方、消费方、共享库、前端或脚本）、目标 ref。其中 `path / head / base / diff_scope` 写入 `repositories`；角色、授权范围和禁止操作写入 `extensions.repository_scopes`，检查归属写入 `extensions.check_repositories`（字段见上表）。
2. **先定契约。** 写明共享契约的文件或版本（接口文档、错误码、协议字段）以及由哪个仓或谁维护。未确定就写「待确认」，不由某一方单方定义。
3. **排依赖顺序。** 通常先上线兼容扩展的提供方，再切换消费方，最后移除旧路径。框架只记录顺序与前提；上线和部署由项目人员执行，不触发流水线。
4. **逐仓记录结果。** 每个仓单独记录实现、静态检查、运行验证、部署、客户恢复的状态（R-10）。测试报告按仓分开，不用一个仓的通过代表其他仓。新任务不手填 `extensions.repository_delivery`：`summary` 从 checks 和 check_repositories 派生逐仓阶段。需要但尚未执行的验证先建立 not-run 检查，避免范围遗漏；无检查的仓必须说明 no_check_reason；未记录的逐仓阶段默认为 not-run，确不适用时在该仓 scope.stage_exemptions 中按阶段写明理由。全局阶段也必须等于派生的逐仓汇总，不能用一个仓的通过覆盖另一仓缺测。旧手填 repository_delivery 仍可读取，须与各仓检查一致且全局阶段等于各仓汇总。汇总规则：失败优先，其次阻塞；不适用为中性，剩余全通过才通过，其余 not-run。每个检查必须映射到声明的仓；真实联调可映射多个仓。
5. **模拟与联调分开。** 本地 Mock、沙箱和现场联调各自记录；Mock 通过不写成联调完成。
6. **缺证据就不写端到端完成。** 任一仓缺运行证据或契约未定，总任务状态只能写到已确认的范围，并列出缺口。

## 交接索引与可选证据比对

复杂任务的 `extensions.handoff` 只保存 `objective / next_action / context_source_ids / requirement_source_ids / design_source_ids / decision_source_ids / acceptance`。四类来源 ID 指向 sources；decision_source_ids 必须是 approval 类型，记录真实人员决定，不能填 AI 自检。acceptance 每项保存 `id / text / source_ids / check_ids`，关联需求与检查，summary 派生每项验收的检查状态，未关联检查的项为 not-run；检查通过仍不等于人工验收。共享契约作为 requirement/design 来源，依赖顺序写 next_action 或原有 tasks，不再维护第二份任务清单。

先完成并保存事实，再捕获 receipt；receipt 放在捕获范围以外，避免自身摘要循环。目录范围只读取显式 Git 仓中该范围的受跟踪/未忽略文件；被 Git 忽略的报告和配置需逐文件指定。父仓不能代替子仓；凭据、链接目录和隐式嵌套仓拒绝读取。示例中的路径须替换成当前已获准的实际文件：

```text
python -B .agents/tools/evidence.py capture --root D:/work/hub --repo api --path api/src --path api/pom.xml --path evidence/tasks/T/task-facts.json --path evidence/tasks/T/report.xml --path POLICY.md --label command="mvn test" --label toolchain="JDK8 Maven3.9" --label environment="local test"
python -B .agents/tools/evidence.py resume evidence/tasks/T/receipt.json --root D:/work/hub --facts D:/work/hub/evidence/tasks/T/task-facts.json --label command="mvn test" --label toolchain="JDK8 Maven3.9" --label environment="local test"
```

capture/compare/resume 只输出 JSON，由获准的调用者保存；不自动写事实、执行 tests 或切换分支。compare 的退出码 0=输入仍匹配，1=过期或未知，2=输入/读取错误；resume 还要求事实一致、facts 自身已纳入 receipt、声明仓的 HEAD 已绑定、已通过检查有带摘要的执行来源，并重新提供 command/toolchain/environment 三项标签。带摘要的文件来源 locator 使用相对 --root 的路径（可附 #定位），这些文件都须纳入 receipt；不自动读取 URL 或聊天来源。历史状态不改写，resume 将历史交付/验收/逐仓状态标为 recorded_*，本次可沿用状态标为 effective_*；证据失效时旧 passed 降为 not-run，实现标记 requires_review。失败记录不会因过期自动消失。

receipt 记录 HEAD、所选范围暂存摘要、工作树文件（含未跟踪文件）、显式报告/文档摘要以及当前环境标签。需求、设计、规则、构建配置和受影响代码应列入范围；范围漏选、环境标签不真实或外部服务变化仍可能漏检。receipt 不是签名、授权凭据或业务覆盖证明。源文件变更后保留原证据，重跑受影响检查，再生成新 receipt。
