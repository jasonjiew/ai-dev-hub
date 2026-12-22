# ai-dev-hub 1.2.0 状态记录

## 当前轮次
- 轮次：30（第 1–10 轮完成 1.2.0 全部待办与 4 项自查项；第 11–30 轮完成 20 轮探索优化并二次全量验收通过；触发停止条件：满 20 轮优化且自查项全过）
- 分支：`release/1.2.0`
- 基线提交：`a656855`

## 待办（按序）
- [x] 1. 挖经验：社区全流程质量把控与踩坑经验 + 组内同步与 AI 赋能实践，沉淀至 `_work/1.2.0/cards.md`（第一批 20 条已确认；第二批 10 条 `C-21`–`C-30` 待确认，未进入 Skill）。
- [x] 2. 清框架：删 `hub-*`、`.trellis`、`workflow.py`、`evidence.py`、`.claude/`、`.agent/`；按新定位重写 `README.md`、`AGENTS.md`、`CONTRIBUTING.md`、`.gitignore`、`CHANGELOG.md`。
- [x] 3. 需求、详设、故障报告、计划 4 个 Skill 改为自包含：依赖的规范拷进各自 `references/`；DocTool 移出仓库，下载地址标 `未知` 待补充。
- [x] 4. 新 Skill「接需求」(`requirement-intake`)：澄清必问清单 + 开发准入 20 项 + 脱敏样例，输出缺项和依据。
- [x] 5. 新 Skill「提交前自查」(`pre-commit-self-check`)：已确认打回点与踩坑清单 + 脱敏 diff 命中样例，逐条对照 diff 输出命中位置。
- [x] 6. hcp 的 `AGENTS.md` 草稿（28 行 ≤50 行）放 `_work/1.2.0/drafts/hcp-AGENTS.md`。
- [x] 7. 一条命令装到 Gemini、Codex、Claude Code 的用户级 Skill 目录（路径查官方文档）+ 安全卸载命令 + 5 分钟上手说明与常见排查。

## 自查项
- [x] 发布的 Skill 没有指向自身目录外的链接（10 个 Skill 全量扫描 0 越界、0 断链）
- [x] 每个检查点有依据且已确认（Skill 中仅收录已确认 `C-01`–`C-20`；新增 `C-21`–`C-30` 标 `待确认`，0 泄漏进 Skill）
- [x] 安装命令在空目录演练通过（10 Skill × 3 客户端安装、安全卸载保留用户自定义 Skill、重装全通过）
- [x] 照 README 从零能走通（全部相对链接、命令、排查项与三端验证步骤核对通过）

## 已完成及证据
- **开工 (`4ffc61c`)**：创建分支 `release/1.2.0`，保存 `_work/1.2.0/LOOP.md`，初始化 `STATE.md` 与 `cards.md`。
- **第 1–10 轮 (`f430491`..`d319695`)**：完成首批 20 条经验卡确认、清框架、7 个既有 Skill 自包含与脱敏、新增 `requirement-intake` 与 `pre-commit-self-check`、`hcp-AGENTS.md` 草稿、三端一条命令安装与 5 分钟上手指南，并首次全量通过 4 项自查。
- **第 11 轮 (`1a5dd95`)**：为 `requirement-intake` 与 `pre-commit-self-check` 补齐 Codex `agents/openai.yaml` 元数据。
- **第 12 轮 (`5f3af02`)**：为 `workspace-bug-diagnosis`、`workspace-change-review`、`threat-modeling` 补齐 `agents/openai.yaml`，10 个发布 Skill 100% 覆盖。
- **第 13 轮 (`78e8dd9`)**：为 `requirement-intake` 补充脱敏端到端样例 `references/examples.md`（`SKILL.md` 46 行）。
- **第 14 轮 (`4c4400c`)**：为 `pre-commit-self-check` 补充脱敏 diff 命中样例 `references/examples.md`（`SKILL.md` 47 行）。
- **第 15 轮 (`722d9e9`)**：明确 `workspace-change-review`（深度评审）与 `pre-commit-self-check`（提交前快速 diff 扫描）的触发边界。
- **第 16 轮 (`cb605f3`)**：明确 `requirement-doc-writer`（正式 KF-2090 文档）与 `requirement-intake`（前置澄清 + 开发准入 20 项）的触发边界。
- **第 17 轮 (`42a8a6a`)**：改造 `workflows/templates/project-agents.md`（25 行）适配用户级 Skill，移除 `detect.py` 与父工作区措辞。
- **第 18 轮 (`bd8fa03`)**：升级 `workflows/templates/gitlab-mr-template.md` 对齐 1.2.0 已确认检查点，移除旧 `R-01`/`R-11` 引用。
- **第 19 轮 (`cb954af`)**：改造 `workflows/templates/handoff-card.md` 适配独立业务仓，移除父 `/_work/` 与旧编号。
- **第 20 轮 (`eff80a5`)**：清理 `.gitignore` 废旧框架规则并移除 `workflow.workspace.example.json`。
- **第 21 轮 (`9856d76`)**：按 1.2.0 发布源流程重写 `CONTRIBUTING.md`（30 行）。
- **第 22 轮 (`079cb90`)**：在 `CHANGELOG.md` 顶部补充 `v1.2.0 — 2026-12-21` 发布说明。
- **第 23 轮 (`a2b69af`)**：深度审计 4 个文档类 Skill 的 `references/`，清理 `fault-analysis-report-writer/references/scope-triage.md` 中残留的「父 WORKFLOW」措辞。
- **第 24 轮 (`693ffd2`)**：深度审计 4 个工程/调试类 Skill 的 `references/`，清理 `workspace-change-review/references/dotnet-desktop.md` 与 `threat-modeling/references/hcp-engine.md` 中残留的工作区措辞。
- **第 25 轮 (`6b45700`)**：增强 `README.md`，补充单端安装说明、不误删个人 Skill 的安全卸载命令与三端常见排查，并在临时空 `HOME` 演练安装→安全卸载→重装通过。
- **第 26 轮 (`c063449`)**：基于社区工程实践沉淀第二批 10 条经验卡（`C-21`–`C-30`，覆盖事务边界、乐观锁、缓存一致/雪崩、异步与定时任务幂等/DLQ、消息敏感信息、N+1 与无界分页、前端防连点与过期响应取消、移动端弱网幂等与服务端权威状态），均标记 `待确认` 且 0 泄漏进 Skill。
- **第 27 轮 (`13de5a2`)**：新增 `workflows/templates/README.md` 模板索引并在 `README.md` 关联，所有相对链接校验通过。
- **第 28 轮 (`9ad9afa`)**：优化 `requirement-intake` 与 `pre-commit-self-check` 的中英双语触发关键词与反触发边界（YAML 校验通过，行数分别为 46 / 47 行）。
- **第 29 轮 (`2355856`)**：全仓脱敏、YAML frontmatter、`openai.yaml`、相对链接、行数上限与遗留目录清理审计 0 错误 0 警告，并在 `CONTRIBUTING.md` 关联模板索引。
- **第 30 轮（本轮最终验收）**：更新 `STATE.md`，复跑 4 项自查与空目录 10 Skill × 3 客户端安装演练，导出最新 `release/1.2.0` 离线补丁包与 `cards-1.2.0.md`。

## 待你回答/确认的问题（第 2 批，非阻塞 1.2.0）
1. **第二批 10 条经验卡（`C-21`–`C-30`）是否确认纳入 `pre-commit-self-check`（或挑选其中哪几条）？**（目前全部标 `待确认`，未写入任何 Skill）
2. **DocTool 外部下载地址**：如需补齐，请提供发行包地址与校验摘要，将更新 `.agents/skills/fault-analysis-report-writer/references/document-toolchain.md` 的 `未知` 占位。
3. **`hcp` 业务仓精确命令与禁区目录**：如需启用 `_work/1.2.0/drafts/hcp-AGENTS.md`，请补齐其中标记 `未知` 的构建/单测命令与禁区目录。
