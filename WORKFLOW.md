# 研发全流程与 Skill 路由地图（v1.3.0-beta）

> 面向在各自业务仓开发的工程师：装好用户级 Skill 后，按下方研发阶段在业务仓直接用自然语言调用，即可自动带上团队已确认的检查点、打回项与模板。

## 1. 全流程阶段与 Skill 映射

| 阶段 | 对应 Skill | 配套模板 / 检查重点 |
| --- | --- | --- |
| **接需求 & 准入** | [requirement-intake](.agents/skills/requirement-intake/SKILL.md) | 澄清必问清单 + 开发准入 20 项，明确「做什么 / 明确不做项 / 验收条件 / 跨端依赖」（`C-01`–`C-03`） |
| **正式需求文档** | [requirement-doc-writer](.agents/skills/requirement-doc-writer/SKILL.md) | 康尚 KF-2090 正式分层功能需求说明书（字段、规则、异常与可测试验收标准） |
| **详细设计** | [design-doc-writer](.agents/skills/design-doc-writer/SKILL.md) | 康尚健康云固定六块详设：接口契约/错误码、状态流转与兼容、超时/退避重试/幂等（`C-04`–`C-06`） |
| **重大架构设计（按需）** | [architecture-design](.agents/skills/architecture-design/SKILL.md) | 对比最小收敛与重划职责，锁定行为不变量、真实调用方与可验证的小步方案 |
| **任务拆解与计划** | [project-plan-writer](.agents/skills/project-plan-writer/SKILL.md) | 按功能模块拆解三级 WBS（0.25–1.5 人天），含迁移/回滚拆项 |
| **开发 & 威胁建模** | [threat-modeling](.agents/skills/threat-modeling/SKILL.md)（高风险项） | 遵循业务仓 [AGENTS.md 模板](workflows/templates/project-agents.md)；校验输入白名单、服务端鉴权、参数化 SQL、禁吞异常、小步单主题提交（`C-07`–`C-11`、`C-19`–`C-20`） |
| **建立项目验证能力（按需）** | [verification-skill-builder](.agents/skills/verification-skill-builder/SKILL.md) | 业务仓已有真实入口优先；同一验收入口通过正例并拒绝合成反例；附功能地图，应用改版后可再次调用做维护。仅用户明确要求时使用 |
| **提交前 / 提测前自查** | [pre-commit-self-check](.agents/skills/pre-commit-self-check/SKILL.md) | 逐条对照 `git diff` 扫描团队已确认打回点，输出精确文件与行号 |
| **深度代码评审（MR）** | [workspace-change-review](.agents/skills/workspace-change-review/SKILL.md) | 只读跨栈深度审查（架构/异常/测试质量），每条结论标证据等级，配合 [GitLab MR 模板](workflows/templates/gitlab-mr-template.md) |
| **排查与改 BUG** | [workspace-bug-diagnosis](.agents/skills/workspace-bug-diagnosis/SKILL.md) | 根因定位（两次没修好先查前提）、先补失败复现用例防回归、按真实修复提交/版本起草缺陷回复（`C-14`–`C-15`） |
| **客户/线上故障报告** | [fault-analysis-report-writer](.agents/skills/fault-analysis-report-writer/SKILL.md) | YMOP-RD-03-501 故障分析报告（如需导出 DOCX 需另装外部 DocTool 并设 `DOC_TOOL_CLI`） |
| **上线与交接** | 无额外 Skill（用模板） | 两阶段库表变更与可执行回滚方案（`C-16`–`C-17`）；跨人交接用 [交接卡模板](workflows/templates/handoff-card.md) |
| **AI 流程复盘** | [workflow-debug](.agents/skills/workflow-debug/SKILL.md) | 仅在用户显式要求复盘当前会话工具流时触发（只读） |

## 2. 相近 Skill 分工边界

- **刚接需求做澄清 & 准入体检** → `requirement-intake`；**已确认范围、需写正式 KF-2090 需求说明书** → `requirement-doc-writer`。
- **提交/提测前对照团队打回清单快速扫 diff** → `pre-commit-self-check`；**跨技术栈深度架构/测试/异常审查** → `workspace-change-review`。

- **架构方案与边界决策** → `architecture-design`；已有 diff 的独立审查 → `workspace-change-review`；常规验证按已有项目命令执行，不强制生成新 Skill。

## 3. 团队经验沉淀闭环（`C-18`）

1. 同一类打回点或线上踩坑出现 **≥ 2 次**，按 [贡献指南](CONTRIBUTING.md) 提炼为「可执行的一句话检查点 + 脱敏反例 + 依据」写入经验卡（初始状态 `待确认`）。
2. 按 [经验固化卡](workflows/templates/experience-enforcement-card.md) 优先选择可执行防线，以同一入口的真实正反例证明；保留需人工判断的规则。经技术负责人核实改为 `已确认` 后，合入对应 Skill 的 `references/`。
3. 成员在本地 `ai-dev-hub` 执行 `git pull` 并重跑 [README.md](README.md) 中的一条安装命令，即可在所有业务仓同步最新团队经验。

> **试点落地建议**：团队首次推广建议先抓两个最高频动作——接需求用 `requirement-intake`、提 MR 前用 `pre-commit-self-check`，群推广模板见 [团队试点通知](workflows/templates/team-rollout-notice.md)。
