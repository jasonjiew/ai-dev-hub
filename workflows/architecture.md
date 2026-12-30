# AI Dev Hub v1.3.0-beta 架构与职责

`ai-dev-hub` 自 1.2.0 起定位为团队共享的 **Skill 与模板发布源**，不再作为承载业务仓的父工作目录。成员在各自的业务仓照常开发，通过一条命令将 `.agents/skills/` 同步到各 AI 客户端的用户级 Skill 目录，即可自动带上团队沉淀的问题清单、打回点与文档规范。

## 1. 分层与唯一职责

| 承载 | 唯一职责 |
| --- | --- |
| `.agents/skills/` | 唯一 Skill 发布源（共 12 个自包含 Skill（含 2 个架构试点））：每个 `SKILL.md` ≤ 100 行、无目录外链接、配套 `references/` 与 `agents/openai.yaml` |
| 用户级 Skill 目录 | 客户端运行时发现入口：Gemini CLI (`~/.gemini/skills/`)、OpenAI Codex (`~/.agents/skills/`)、Claude Code (`~/.claude/skills/`) |
| `workflows/templates/` | 面向独立业务仓的脱敏可复用模板（单仓 `AGENTS.md`、GitLab MR、上线与回滚检查、缺陷回复、交接卡），索引见 [模板索引](templates/README.md) |
| 业务仓 `AGENTS.md` | 各业务仓自行维护（≤ 50 行）：真实构建/单测命令、目录地图、禁区目录与安全护栏，不写入本发布源 |
| `README.md` / `WORKFLOW.md` | 一条命令安装与 5 分钟上手、全流程 Skill 路由地图 |
| `CONTRIBUTING.md` | 经验卡入库（`待确认` → `已确认`）、Skill 编写硬规范与提交前自检 |
| `workflows/evals/skill-routing-cases.json` | 12 个发布 Skill 的正反触发边界静态评测用例 |

## 2. 团队经验流转闭环

1. **真实沉淀**：高频打回点、线上踩坑或已验证社区实践先写为脱敏经验卡（`待确认`），禁止直接写入 Skill。
2. **确认入库**：优先将可执行防线落在对应业务仓，按 [经验固化卡](templates/experience-enforcement-card.md) 证明拒绝真实反例；经技术负责人核对依据与边界改为 `已确认` 后，写入对应 Skill 的 `references/`。
3. **无感分发**：成员在本仓 `git pull` 并执行 [README.md](../README.md) 的一条安装命令，所有业务仓立即生效。

## 3. 验收边界

- `AGENTS.md` 与 Skills 只是软引导，实际权限由各客户端的权限设置决定。
- PC、移动端仅同步通用工程方法，不替各端编造栈内实现经验。
- 静态元数据校验、空目录安装演练、业务仓实测构建与人工验收分开记录，未执行一律标 `not-run`。
