# 任务事实与验证命令卡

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
| scope / repositories | 授权出处（用户原话）、允许和禁止的操作、版本或差异范围。JSON 本身不是授权凭证（R-02） |
| sources / claims | 证据 ID 和定位。每条结论标为 reported、static、runtime 或 hypothesis 之一 |
| checks | 类型、版本、环境、命令、结果（R-08）、实际用例数、退出码、证据引用。计划执行和实际执行分开记 |
| delivery | 实现、静态检查、运行验证、部署、客户恢复，分别记状态（R-10）。不涉及的阶段写 `not-applicable` 并说明原因 |
| incident | 只在需要故障报告时填写：真实影响、定级、审批、现场版本和事件时间（都要有来源） |
| todos / artifacts | 待补项、负责人和期限（未知填 null）、产物位置 |

未知值填 `null`，并加一条待补项。模板和示例不能当作真实证据。

## 校验工具

以下命令都是只读的，输出 JSON。退出码含义：0 表示结构一致，1 表示发现矛盾，2 表示输入错误。退出码为 0 不代表任务已经闭环。

```bash
python scripts/workflow.py validate '<事实文件绝对路径>'
python scripts/workflow.py summary  '<事实文件绝对路径>'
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

- 先检查 POM 和 Surefire 是否写死了 `skipTests` 或 `testFailureIgnore`。
- 定向执行用 `-Dtest=类#方法`，然后核对报告里的执行数、失败数和跳过数。

## 存放位置

- 框架仓只放框架本身。任务证据和故障报告常含客户、现场或缺陷信息，放在目标项目或 overlay 指定的位置；团队共享框架仓时不提交到框架仓。
- 没有指定位置时，本地放在 `D:/ai-workflow-lab/artifacts/evidence/tasks/<YYYY-MM-DD>-<任务标识>/`，故障报告放在 `D:/ai-workflow-lab/artifacts/evidence/fault-reports/<任务标识>/`。
- `D:/ai-workflow-lab/artifacts/work/` 只放可以重新生成的中间文件。

交接时携带三样东西：事实文件及其 SHA-256、必要的证据、待补清单。不携带整段历史对话。
