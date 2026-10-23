# AI Dev Hub 架构与职责

AI Dev Hub 将项目选择、上下文加载、分阶段实施和证据交付组织在同一个父工作区。成员拉取 main、把独立业务仓放在根目录、AI 打开父目录后直接描述任务。当前版本见[版本说明](releases/1.0.0-beta.md)。

| 承载 | 唯一职责 |
| --- | --- |
| POLICY.md | 授权与红线 |
| AGENTS.md | 项目选择、场景及 Skill 路由 |
| .trellis/scripts/task.py 与 common | 任务存储、上下文清单和生命周期基础能力 |
| .trellis/scripts/hub.py | 独立业务仓绑定、阶段材料加载、验证衔接、记录与恢复 |
| .trellis/tasks/<任务>/task.json | 唯一生命周期和项目绑定；当前聊天显式持有任务路径 |
| implement.jsonl / check.jsonl | 每阶段应取得的规范、需求、设计和业务规格文件 |
| prd.md / design.md / implement.md | 任务目标及权威资料链接；已有业务产物时引用原件 |
| .trellis/workspace/<成员>/journal-N.md / index.md | 成员本地会话历史；任务只引用自己的记录 |
| facts.json / verification-receipt.json | 已发生检查、逐仓交付结果及输入快照 |
| WORKFLOW / workflows / .trellis/spec/index.md | 质量标准、技术栈和公司规范；索引链接正文 |
| .agents/skills | 团队方法唯一正文，含阶段入口和专项 Skills |
| .claude / .agent | 生成的客户端兼容入口 |
| 业务仓 AGENTS / docs / 配置 / Git | 业务契约、技术版本、构建、MR 与实际交付 |
| 客户端 / GitLab CI | 模型、工具权限、执行会话、审批与发布记录 |

## 继承与冲突

当前用户授权和 POLICY 决定可操作范围；项目自己的规范补充技术与业务差异。工程文件决定当前技术事实，历史报告和默认版本不能覆盖实际 ref。影响需求、安全或验收的冲突集中说明，其他获准工作继续。

父仓不接管业务仓 Git，不把子仓 diff、未跟踪文件和测试计为父仓结果。任务可绑定多个仓，检查和 MR 分仓记录。会话续接使用显式任务路径，避免父仓同一 main 分支上的多个聊天串用任务。

## 执行与续接

四阶段 Skills 负责开工、实施、检查和交付；阶段加载器返回清单中实际材料。已有明确决定直接推进，关键分歧按[需求澄清](change.md#澄清)处理；缺项目规范时按[规范提炼](repository-entry.md#项目规范提炼)从当前代码取证。脚本优先使用宿主已有解释器，缺工具时按[降级路径](python-runtime.md)继续可独立完成的工作。

resume 只读恢复当前材料与本任务日志；record 在获准实施中准备本地成员目录并记录下一步。日志支持轮转、幂等和同成员串行写入。长期知识进入已有权威规范，成员本地任务和 journal 不提交到 main。记录、归档及阶段推进不自动提交 Git。

## 权威来源与状态

生命周期只在 task.json.status；验证依据 facts.json 的检查和当前输入快照，summary/state 均为派生视图。需求、设计、OpenSpec 和项目任务清单各自保持唯一正文，Hub 引用路径与编号。

旧 task-facts 证据格式与 receipt 保持可读，不自动迁移、不从历史通过恢复当前状态。代码、HEAD、规范、清单或报告变化后重新检查；completed 不代表部署、客户恢复或人工批准。

OpenSpec 在已采用的业务仓维护 delta/design/tasks。查询和审查读取相关规格；新增能力、行为或协议兼容变化按既有触发条件接续流程。公司需求、详设、故障报告和各技术栈适配通过团队 Skills 与规范按需提供。

## 能力与验收边界

Skills 自动选择依赖客户端实际发现和模型判断。加载器可以检查显式路径、类型、清单和摘要；这些不构成宿主权限隔离，也不能证明某个客户端已触发或某次测试已运行。

框架回归、客户端自然语言触发、业务构建与设备验收分开验证，按[团队试点](validation-cards/team-pilot.md)记录。main 为日常分发源，tag 固定本次发布内容。第三方来源、固定版本、本地差异和许可集中保留在[来源说明](../.trellis/SOURCE.md)。
