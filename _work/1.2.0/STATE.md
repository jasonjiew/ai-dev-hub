# ai-dev-hub 1.2.0 状态记录

## 当前轮次
- 轮次：50（第 1–10 轮完成 1.2.0 全部待办与 4 项自查项；第 11–30 轮完成首轮 20 轮探索优化；第 31–50 轮完成第二批 20 轮深度优化并全量验收通过；触发停止条件：满 20 轮优化且自查项全过）
- 分支：`release/1.2.0`
- 基线提交：`a656855`

## 待办（按序）
- [x] 1. 挖经验：社区全流程质量把控与踩坑经验 + 组内同步与 AI 赋能实践，沉淀至 `_work/1.2.0/cards.md`（第一批 20 条已确认；第二、三批共 20 条 `C-21`–`C-40` 待确认，均未进入 Skill）。
- [x] 2. 清框架：删 `hub-*`、`.trellis`、`workflow.py`、`evidence.py`、`.claude/`、`.agent/`；按新定位重写 `README.md`、`AGENTS.md`、`WORKFLOW.md`、`POLICY.md`、`CONTRIBUTING.md`、`workflows/team-guide.md`、`workflows/architecture.md`、`.gitignore`、`CHANGELOG.md`。
- [x] 3. 需求、详设、故障报告、计划 4 个 Skill 改为自包含：依赖的规范拷进各自 `references/`；DocTool 移出仓库，下载地址标 `未知` 待补充。
- [x] 4. 新 Skill「接需求」(`requirement-intake`)：澄清必问清单 + 跨端通用补充 + 开发准入 20 项 + 脱敏样例，输出缺项和依据。
- [x] 5. 新 Skill「提交前自查」(`pre-commit-self-check`)：已确认打回点与踩坑清单 + P0/P1/待人工核实分级 + 脱敏 diff 命中样例，逐条对照 diff 输出命中位置。
- [x] 6. hcp 的 `AGENTS.md` 草稿（28 行 ≤50 行）放 `_work/1.2.0/drafts/hcp-AGENTS.md`；配套业务仓模板索引与上线/缺陷/前端通用模板放 `workflows/templates/`。
- [x] 7. 一条命令装到 Gemini、Codex、Claude Code 的用户级 Skill 目录（路径查官方文档）+ 安全卸载命令 + 5 分钟上手说明、1.1.x 迁移与常见排查。

## 自查项
- [x] 发布的 Skill 没有指向自身目录外的链接（10 个 Skill 全量扫描 0 越界、0 断链）
- [x] 每个检查点有依据且已确认（Skill 中仅收录已确认 `C-01`–`C-20`；待确认 `C-21`–`C-40` 共 20 条，0 泄漏进 Skill）
- [x] 安装命令在空目录演练通过（10 Skill × 3 客户端安装、安全卸载保留用户自定义 Skill、重装全通过）
- [x] 照 README 从零能走通（全部核心文档相对链接、`eval_skills.py` 10/10 静态校验与三端验证步骤核对通过）

## 已完成及证据
- **开工 (`4ffc61c`)**：创建分支 `release/1.2.0`，保存 `_work/1.2.0/LOOP.md`，初始化 `STATE.md` 与 `cards.md`。
- **第 1–10 轮 (`f430491`..`d319695`)**：完成首批 20 条经验卡确认、清框架、7 个既有 Skill 自包含与脱敏、新增 `requirement-intake` 与 `pre-commit-self-check`、`hcp-AGENTS.md` 草稿、三端一条命令安装与 5 分钟上手指南，并首次全量通过 4 项自查。
- **第 11–30 轮 (`1a5dd95`..`65655f2`)**：补齐全部 10 个 Skill 的 Codex `openai.yaml`、补充新 Skill 脱敏样例与中英双语触发边界、升级 `project-agents.md`/`gitlab-mr-template.md`/`handoff-card.md` 并建立模板索引、重写 `CONTRIBUTING.md` 与 `CHANGELOG.md`、清理文档/工程类 Skill 残留工作区措辞、新增安全卸载与排查、沉淀第二批 10 条待确认经验卡（`C-21`–`C-30`）。
- **第 31 轮 (`42f619c`)**：重写 `WORKFLOW.md` 为 1.2.0 研发全流程 Skill 路由地图（30 行），所有链接校验通过。
- **第 32 轮 (`5bc64bf`)**：对齐 `POLICY.md` 为 1.2.0 独立业务仓模型，移除 `AGENTS.md#1-选项目` 断锚与 `.trellis/tasks/` 残留引用。
- **第 33 轮 (`f78d551`)**：按 1.2.0 独立业务仓模式重写 `workflows/team-guide.md`（52 行），提供 4 个高频日常可直接复制提示词与 PC/移动端通用原则。
- **第 34 轮 (`381ece4`)**：更新 `workflows/evals/skill-routing-cases.json` 覆盖全部 10 个发布 Skill（移除 `hub-*`，补齐 `requirement-intake` 与 `pre-commit-self-check`），运行 `eval_skills.py` 10/10 通过。
- **第 35 轮 (`5a9d992`)**：为 `workspace-bug-diagnosis` 新增 `references/bug-reply-and-repro.md`，落地已确认经验卡 `C-14`/`C-15` 与脱敏缺陷回复模板（`SKILL.md` 23 行）。
- **第 36 轮 (`5a0976f`)**：在 `design-doc-writer/references/review-checklist.md` 嵌入已确认详设红线 `C-04`–`C-06`。
- **第 37 轮 (`3cde3dd`)**：在 `project-plan-writer/references/estimation.md` 嵌入已确认拆项必查 `C-01`/`C-03`/`C-16`/`C-17`。
- **第 38 轮 (`4033b1f`)**：在 `requirement-intake/references/clarification-questions.md` 补充跨端/PC/移动端通用澄清问题（不涉栈内编造）。
- **第 39 轮 (`ef915b3`)**：在 `pre-commit-self-check/references/checklist.md` 增加 P0/P1/待人工核实命中分级与统一输出表头。
- **第 40 轮 (`b8bb565`)**：在 `workspace-change-review/references/company-review-and-api.md` 对齐已确认 `C-16`/`C-17`/`C-19`/`C-20`（AI 生成代码与两阶段发布兼容）。
- **第 41 轮 (`e936356`)**：更新 `workflows/context/company/document-toolchain.md`，移除 `.tools/doc-tool` 与 `workflow.py doctor` 旧引用，对齐外部 `DOC_TOOL_CLI` 约定。
- **第 42 轮 (`c08f683`)**：新增 `workflows/templates/release-checklist.md`（上线前检查与回滚预案模板，`C-13`/`C-16`/`C-17`）并索引。
- **第 43 轮 (`bcc61e7`)**：新增 `workflows/templates/bug-reply-template.md`（标准缺陷回复模板，`C-14`/`C-15`）并索引。
- **第 44 轮 (`fd1c47c`)**：重写 `workflows/architecture.md`（28 行）为 1.2.0 发布源薄架构，移除已删组件引用。
- **第 45 轮 (`37e9e41`)**：新增通用前端独立业务仓模板 `workflows/templates/frontend-agents.md`（22 行，仅含通用工程护栏）并索引。
- **第 46 轮 (`76c3750`)**：沉淀第三批 10 条社区经验卡 `C-31`–`C-40`（结构化日志与 Trace ID、文件上传安全、大批量流式导出、API 向后兼容与弃用、UTC 时区、金额定点精度、特性开关生命周期与双路径测试、锁文件依赖固定、异常日志防重复），均标 `待确认`，0 泄漏进 Skill。
- **第 47 轮 (`c237680`)**：在 `README.md` 增加「从 1.1.x 升级到 1.2.0」迁移指南并关联 `WORKFLOW.md` 与 `workflows/team-guide.md`，8 份核心文档链接全校验通过。
- **第 48 轮 (`fe3d6da`)**：统一并校验全部 10 个 Skill 的 `agents/openai.yaml`（统一 `$skill` 调用与最新输出规范），`eval_skills.py` 通过。
- **第 49 轮 (`aba1ff2`)**：更新 `CHANGELOG.md` 的 `v1.2.0` 发布说明并完成全仓合规、脱敏、链接、行数与待确认卡零泄漏审计（0 错误）。
- **第 50 轮（本轮最终验收）**：更新 `STATE.md`，复跑 4 项自查、`eval_skills.py` 与空目录 10 Skill × 3 客户端安装/安全卸载/重装演练，导出最终 `release/1.2.0` 离线补丁包与 40 条经验卡清单。

## 待你回答/确认的问题（非阻塞 1.2.0）
1. **待确认的 20 条经验卡（`C-21`–`C-40`）是否确认合入 Skill（或挑选其中哪几条）？**（当前均标 `待确认`，0 条进入 Skill）
2. **DocTool 外部下载地址**：如需补齐，请提供发行包地址与校验摘要。
3. **`hcp` 业务仓精确命令与禁区目录**：如需启用 `_work/1.2.0/drafts/hcp-AGENTS.md`，请补齐其中标记 `未知` 的项。
