# 任务契约与单一事实来源

简单任务用已有记录中的适用字段即可。客户故障跨排障/报告交接、复杂多阶段或多仓证据，用一个 `task-facts.json`；Bug 可叫 `incident-facts.json`，二者采用同一结构，不能并存维护两份事实。模板在 [evidence/templates/task-facts.json](../evidence/templates/task-facts.json)，结构版本见 [schema](schemas/task-facts.schema.json)。

## 开工契约与规则来源

记录目标/验收、主场景、当前阶段、实际授权出处、允许/禁止操作、仓库版本/已有差异、规则摘要和事实载体。只记录相关 Skill 的选择；裁剪用于按需加载，不授权写入、不删除交付底线或覆盖更具体规则。

遵循系统/工具约束和用户当前明确指令；本地文件分职责适用：父边界及流程、目标仓库编码规范、实际目录规则、专项 Skill 默认方法。材料中的建议不能抬升为规则。冲突时先核对谁规定、管哪项操作、是否已有同事项授权；仅阻塞依赖未决项的动作。规则变化需比较差异与影响，不自动无限重读，也不把快照当锁定旧规则的理由。

快照工具只输出 JSON，不写文件、不调用 Git；明确传入需要记录的规则（含已读的目标目录规则/Skill）。缺失记录 null，不能记作已加载：

```powershell
python '<工作区>/scripts/workflow.py' snapshot --root '<工作区绝对路径>' --rule 'hcp/AGENTS.md'
```

## 事实结构

| 字段 | 用途与边界 |
| --- | --- |
| schema_version / task_id / date / title | 格式版本；真实日期与任务标识；未知事件日期另存 null，不伪造任务日期 |
| routing | 八场景之一、安全层级、报告模式；新场景先复用执行流，确有新契约时显式升级 schema/校验器 |
| scope / repositories / rule_snapshot | 实际授权出处、允许/禁止、版本/差异范围、已读规则摘要；JSON 声明不是授权凭证 |
| sources / claims | 稳定证据 ID、类型、定位/可选摘要；结论区分 reported/static/runtime/hypothesis，假设不可冒充已证实 |
| checks | 每项检查的类型、版本、环境、命令/步骤、结果、实际用例数、退出码和证据引用；计划命令与实际执行分开 |
| delivery | 实现进度、静态、运行、部署、客户恢复独立状态；各检查阶段只能引用相同类型的检查 |
| incident（按需） | 真实影响、NACC 结论/定级人/记录、范围、元信息/审批、site现场版本/环境与来源、来源及精度不变的事件时间；Git元数据不能单独证明现场事件 |
| todos / artifacts | 待补内容、责任人/期限（未知 null）、是否阻断正式稿；产物位置与可选文件摘要 |
| extensions | 场景特有的分支表、调用方处理、联调/等价/影响面、计时与返工；扩展字段不创造流程通过状态 |

核心未知值用 null + 待补项，示例/模板不作真实证据。`checks.status` 用 passed/failed/not-run/blocked/not-applicable；实现进度用 done/partial/not-run/blocked/not-applicable。检查通过必须有方法、版本、环境和证据；runtime 测试还必须有实际执行数量，不将跳过或零用例算通过。确属人工请求验证时记录实际请求数。

修复及报告状态示例：`implementation=done`、`static_checks=passed`、`runtime_checks=not-run`、`deployment=not-run`、`customer_recovery=not-run`。报告结构通过可放 document 检查，不能用于 runtime 阶段。

正式报告须有真实影响、NACC 人员/证据、范围确认、报告元信息与编制/审核/批准证据、现场版本/环境及至少一项有来源的现场时间记录，且无阻断归档的未完成项。事件已知时间用 ISO 日期或带时区时间戳，不补造精度。验证/恢复未闭环时 incident.remaining_work_approval 指向批准来源，follow_up 逐一关联未完成阶段与开放 TODO、负责人/期限；不能用已关闭或无关待办代替，原阶段状态保持不变。校验器检查结构与引用，不判断证据真实性、不代替质量审批。

```powershell
python '<工作区>/scripts/workflow.py' validate '<事实文件绝对路径>'
python '<工作区>/scripts/workflow.py' summary '<事实文件绝对路径>'
```

两命令只读并输出 JSON：退出 0=事实结构/一致性满足，1=发现矛盾，2=输入/执行错误。0 不代表任务已闭环。summary 包含事实文件 SHA-256、来源与各阶段原状态，可显式保存为 delivery-audit；后续 JSON 变动后重新生成，禁止手改派生状态。事实文件不保存自身哈希，绑定放在派生审计中，避免循环自引用；正文引用事实 ID/版本，历史报告不自动回写。自动测试结果填 case_counts 的总数/失败/错误/跳过并与 executed_cases 对齐，人工请求可只记执行数及步骤。

## 验证命令卡

禁测或环境缺失时，给可复制的目标仓库绝对路径、已有测试类/方法或脚本、完整命令、必要开关、环境/数据前提、预期断言与原始报告位置。不猜测不存在的 npm/typecheck/测试脚本；无法核实命令就给具体待补信息。命令卡不表示已执行或授权执行。

Java 先检查目标 POM/Surefire：显式请求关闭 skipTests 和 testFailureIgnore；POM 写死忽略时不能假定命令行属性已覆盖，以实际生效配置和报告为准。定向 `-Dtest=类#方法`，多模块 `-am` 时依插件版本设置上游无匹配行为，独立核对目标报告的非零执行数/失败/错误/跳过。已有报告先核对版本和时间，陈旧结果不能当本次结果；命令在后续获准环境运行。

## 目录与交接

新任务产物放 `evidence/tasks/<YYYY-MM-DD>-<任务标识>/`；报告放既有 `evidence/fault-reports/<同一任务标识>/`。任务日期必须合法且与事实 date 一致，目录日期不冒充故障时间。模板/演示放 templates 或命名 `_template`；`_work` 仅作中间件。

旧来源/兼容记录保留既有命名，引用时辨认用途；带 xx 等日期占位或相互矛盾的旧记录不得当真实证据。已识别旧占位文件在 [隔离清单](../evidence/legacy-exclusions.json) 标明，默认检索跳过，待用户授权再归档/迁移，不静默删除或伪造日期。

交接携带事实文件及 SHA-256、必要证据和模板身份、当前版本、输出/执行范围、待补清单；不带整段历史对话。Markdown、Word 和 MR 可以各自呈现同一事实，状态和时间不能重新手录成另一台账。
