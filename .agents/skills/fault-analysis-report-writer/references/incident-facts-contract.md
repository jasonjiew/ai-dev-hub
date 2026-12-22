# 故障事实文件契约（自包含摘要）

跨排障与故障报告编写阶段交接时，使用单一事实文件（`incident-facts.json` 或 `task-facts.json`），避免重复加载整段调查对话。

## 核心字段

| 字段 | 记录内容 |
| --- | --- |
| `scope` / `repositories` | 本次授权范围、允许/禁止操作、涉及仓库的 `path / head / base / diff_scope`。事实文件本身不是授权凭证。 |
| `sources` / `claims` | 证据 ID 与定位；每条结论必须标注为 `reported`（外部反馈）、`static`（代码静态核对）、`runtime`（运行验证）或 `hypothesis`（假设）。 |
| `checks` | 检查类型、版本、环境、命令、结果（`passed / failed / not-run / blocked / not-applicable`）、实际用例数与退出码。计划执行与实际执行分开记。 |
| `delivery` | 实现、静态检查、运行验证、部署、客户恢复五阶段分别记状态，不适用阶段标 `not-applicable` 并写原因。 |
| `incident` | 真实影响、NACC 定级结论、定级人/记录、现场版本与事件时间（发生/发现/响应/恢复），均须注明来源与原精度。 |
| `todos` / `artifacts` | 待补项、负责人与期限（未知填 `null`）、产出文件路径。 |

## 续接与证据有效性

- 未知值填 `null` 并加一条待补项，不得用模板示例冒充真实证据。
- 续接旧事实文件时，核对代码 `HEAD`/diff、工程配置、报告与工具版本是否变化；任一项变化则旧 `passed` 失效，需重取。
- 事实文件与故障报告常含客户或现场信息，存放在目标工程或公司指定目录，不提交到公共 Skill 仓库。
