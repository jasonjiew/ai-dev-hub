# 任务事实与验证命令卡

普通任务在业务仓或任务单中交付，跨人接手可使用[交接卡](templates/handoff-card.md)。需要在多仓协作或排障与故障报告之间传递结构化证据时，可选用 [task-facts.json](templates/task-facts.json) 和 [1.0 Schema](schemas/task-facts.schema.json)。

同一任务保留一份事实文件，也可命名为 `incident-facts.json`。各业务仓自行决定保存位置。客户信息、现场记录和任务证据不提交到发布源。

## 字段要点

| 字段 | 记录什么 |
| --- | --- |
| scope / repositories | scope 记录授权出处（用户原话）、允许和禁止的操作。`repositories` 条目只允许 `path / head / base / diff_scope`；每仓的角色、授权出处和禁止操作写入顶层 `extensions.repository_scopes`，以仓库 `path` 为键（每个 `repositories[].path` 一项，`prohibited` 为字符串数组）；检查归属写入 `extensions.check_repositories`（检查 ID → 仓库路径或非空路径数组，联调可属于多个仓）；没有检查的仓须在其 `repository_scopes` 项中写 `no_check_reason`。JSON 本身不是授权凭证 |
| sources / claims | 证据 ID 和定位。每条结论标为 reported、static、runtime 或 hypothesis 之一 |
| checks | 类型、版本、环境、命令、结果、实际用例数、退出码、证据引用。计划执行和实际执行分开记 |
| delivery | 实现、静态检查、运行验证、部署、客户恢复，分别记状态。不涉及的阶段写 `not-applicable` 并说明原因 |
| incident | 只在需要故障报告时填写：真实影响、定级、审批、现场版本和事件时间（都要有来源） |
| todos / artifacts | 待补项、负责人和期限（未知填 null）、产物位置 |

未知值填 `null`，并加一条待补项。模板和示例不能当作真实证据。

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
- 定向命令和报告有效性按 [测试真相](test-truth.md) 及项目实际测试框架处理；聚合构建中没有匹配测试的模块不能借其他模块的成功冒充通过。

## 续接与旧证据

从当前任务明确指向的材料恢复目标、来源、待补项和验证记录。逐项核对真实提交、未提交差异、配置、工具版本、环境及报告内容。输入变化或无法核实的历史结果保留原记录，当前验证另记 `not-run` 并说明缺口。

## 多仓协同

逐仓记录角色、基线、交付提交、实际命令与结果。跨端变更先核对共享契约、维护者、兼容顺序与回退条件，分别记录各端检查和真实联调。Mock 通过不能证明真实联调完成。缺少任一端证据时只报告已验证范围。
