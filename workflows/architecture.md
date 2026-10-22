# AI Dev Hub 的职责与复用边界

父工作区是可分发的团队规则与方法包。业务仓拥有代码、技术版本、需求和 Git；客户端负责模型、工具权限、执行与会话；Hub 不代替 CI、权限系统或业务构建工具。

| 承载 | 唯一职责 | 不应重复保存 |
| --- | --- | --- |
| POLICY.md | 授权与红线 | 流程、项目技术版本 |
| AGENTS.md | 选项目、选场景、按需加载 | Skill 正文、历史项目调查 |
| WORKFLOW.md / workflows | 共通质量标准、阶段出口、专项流程 | 业务需求、业务代码规范副本 |
| 业务仓 AGENTS / docs / 构建文件 | 项目差异、当前技术事实、构建与交付 | 团队 Skills 的拷贝 |
| .agents/skills | 可复用专项方法、公司模板与按需参考 | 任务状态和批准结论 |
| .claude/skills / CLAUDE.md | 客户端薄入口 | 第二套规则和方法 |
| task-facts.json | 来源、已发生检查、待办、交接索引 | 需求/设计/OpenSpec 正文 |
| evidence.py receipt / summary | 可重建的输入快照与派生视图 | 可独立修改的第二份任务状态 |
| GitLab / 项目 CI | 每仓 MR、构建、审批、发布记录 | 父仓伪造的统一发布状态 |

父仓和子仓独立管理 Git，禁止将子仓 diff、未跟踪文件或交付误算为父仓变更。跨仓任务用一份任务事实连接多个仓及共享契约；逐仓 MR 和实际部署仍由对应仓管理。

## 继承与冲突

先遵循当前用户授权和 POLICY，再按 AGENTS 加载当前项目与场景。项目约定补充团队规则，项目目录中更具体的技术约定优先；构建文件和当前源码决定技术事实。项目规范不能把旧授权升级成本次权限。真实冲突影响需求、安全或验收时集中说明并请求决策，其他工作继续。

不创建客户端不会加载的 override 文件。项目差异留在项目已有入口；团队通用规范留在父层。只读查询/小 Bug 使用会话记录；复杂交接才使用结构化事实；OpenSpec、正式文档和 L3 均按触发条件选用。

## 开源复用决策（2026-10-22）

选择性复用组件和方法，保持当前薄框架；没有引入第二个编排引擎，也没有复制以下项目的源码。

| 方案 | 本轮采用的边界 | 暂不引入的部分 |
| --- | --- | --- |
| [Trellis](https://github.com/mindfold-ai/Trellis) | 按需项目规范、显式上下文清单、客户端适配思路 | Hook 注入、活跃任务运行时；完整导入须另核许可与客户端行为 |
| [Comet](https://github.com/rpamis/comet) | 阶段交接、输入摘要与旧证据失效的方法 | Native/Classic 全套状态、重复 OpenSpec 编排 |
| [OpenSpec](https://github.com/Fission-AI/OpenSpec) | 已采用项目的行为 delta、design、tasks、validate、archive | 在父层再造规格校验或强制所有 Bug 建提案 |
| [Superpowers](https://github.com/obra/superpowers) | 沿用已注明来源的系统排障/审查方法 | 第二套全局 bootstrap 与流程优先级 |
| [Spec Kit](https://github.com/github/spec-kit) | 人工节点、明确续接输入、团队分发方法 | 同时维护 Spec Kit 与 OpenSpec 的需求/任务正文 |

公司需求、详设、故障报告和项目工具链适配保留；它们不能由通用框架代写公司制度。开源支持 Windows 不能证明团队 Android/桌面项目已构建。复用方案变更须先用 [真实任务评估](validation-cards/team-pilot.md) 比较净收益。

当前不建设全局记忆、自动 Skill 商店、通用任务引擎、自动升级服务、跨仓提交事务或自制 CI。需要强制门禁时，在已有 GitLab/CI 中接入明确命令和权限，而不是增加提示词承诺。
