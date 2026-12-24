# ai-dev-hub 1.2.0 状态记录

## 当前轮次
- 轮次：80（第 1–10 轮完成 1.2.0 全部待办与 4 项自查项；第 11–50 轮完成两批 40 轮探索优化；第 51–80 轮完成四波 10 关卡全覆盖实战盲测与团队落地强化，**10/10 个发布 Skill 全部通过独立盲测**并全量验收通过）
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
- **第 31–50 轮 (`42f619c`..`6700147`)**：重写 `WORKFLOW.md`、`POLICY.md`、`workflows/team-guide.md`、`workflows/architecture.md` 与 `document-toolchain.md`；更新 `skill-routing-cases.json`（`eval_skills.py` 10/10 PASS）；将 `C-01`–`C-20` 嵌入工程/文档类 Skill；新增上线、缺陷、前端通用模板；沉淀 `C-31`–`C-40` 待确认卡；补齐 1.1.x 迁移指南与 `openai.yaml` 统一校验。
- **第 51 轮 (`0ad3590`)**（第一波盲测修复）：统一 `pre-commit-self-check` 的 6 列表头（消除 `SKILL.md`/`checklist.md`/`examples.md` 漂移），补充同卡多点拆分、已删公开常量检查及 `C-16` 与 `C-17` 分工细则。
- **第 52 轮 (`9f9fbeb`)**（第一波盲测修复）：在 `requirement-intake/references/clarification-questions.md` 补齐 `C-08`/`C-09`/`C-16`/`C-17` 自包含解释，在 `dev-readiness-20.md` 标明 8 条默认阻断项，并在 `examples.md` 补充 `已满足`/`不适用` 判定样例。
- **第 53 轮 (`7dd8d7c`)**（第一波盲测修复）：在 `workspace-bug-diagnosis/references/bug-reply-and-repro.md` 与 `workflows/templates/bug-reply-template.md` 补齐 `failed` 状态与工单描述 vs 代码现实偏差核对步骤。
- **第 54 轮 (`b507751`)**（第二波盲测修复）：
  - `pre-commit-self-check`（盲测回归确认 11/11 命中、0 表头漂移）：统一 `P0 阻断` / `P1 建议修改` / `待人工核实` 精确标签、理清 `C-13` 分级边界、按编号排列 `C-18` 并在 `examples.md` 补齐 `待人工核实` 样例行。
  - `workspace-change-review`（Level 4 盲测命中 11 项，含 9/9 预埋坑 + 删常量 + `bool` 边界缺陷）：在 `company-review-and-api.md` 显式增加「公开常量/导出符号删除」核查并泛化敏感数据表述。
  - `project-plan-writer`（Level 5 盲测完整输出两阶段 6.7 人天计划、正确处理 `codegraph` 缺失与破坏性迁移冻结）：在 `estimation.md` 优先统一 `0.25 天` 取整步进并增加「分支已有破坏性迁移脚本需单列冻结/撤出任务」规则；在 `template.md` 明确纯契约对齐无前端开发时放立项阶段、省略前台占位行。
- **第 55 轮 (`35f8e16`)**：完成第二波盲测验收并导出 `r55` 补丁包与 5 关卡靶场。
- **第 56 轮 (`cd7fdcc`)**（第三波盲测修复 — `design-doc-writer`）：Level 6 盲测覆盖 `C-04`–`C-06` 与两阶段迁移；修复 `review-checklist.md` 增加纯只读/纯函数 `C-06` 显式 N/A 豁免与纯 Markdown 交付模式，并在 `template-scope.md` 明确显式调用通用仓库时的 `TODO` 标注规则。
- **第 57 轮 (`cddf550`)**（第三波盲测修复 — `threat-modeling`）：Level 7 盲测命中 8/8 威胁（含 IDOR、SQL 注入、敏感日志、输入校验、吞异常、删列可用性、`None` 崩溃与跳测门禁）；新增 `references/general-stride-guide.md` 统一非 HCP 仓库 STRIDE 表头与严重度分级，统一 `SKILL.md` 版本号为 `1.2.0` 并清理 `SOURCE.md` 外部工具路径假设。
- **第 58 轮 (`9b48d29`)**（第三波盲测修复 — `fault-analysis-report-writer`）：Level 8 盲测忠实还原时间线与源码证据、未知项全部标 `待提交/未知`；清除 `template-skeleton.md` 中的本机 Windows 硬编码路径并修正第 6 章二级标题层级表述，在 `fact-intake.md` 补充无 `incident-facts.json` 的纯 Markdown 轻量模式，在 `section-writing-rules.md` 补充多缺陷叠加 5 Whys 建模规则。
- **第 59–60 轮 (`bc50cf8`)**：完成第三波盲测验收并导出 `r60` 补丁包与 8 关卡靶场。
- **第 61–62 轮 (`b9e405c`..`21318f0`)**（第四波盲测修复 — 达成 **10/10 Skill 盲测全覆盖**）：修复 `requirement-doc-writer` 示例断表、CRLF/LF 混杂并补充通用仓库/纯后端改造降级规则；为 `workflow-debug` 新增 `references/skill-install-troubleshooting.md` 覆盖三端目录错配、静态拷贝未更新与安全卸载红线。
- **第 63–65 轮 (`1185dd5`..`fbc9c36`)**：为 `workspace-change-review` 补充 Linux/macOS 只读 git 取证命令与高频负例/假绿核对清单；在 `README.md` 增加已安装副本版本核对命令与双节点试点建议。
- **第 66–70 轮 (`43239f5`..`e3e3d8b`)**：打磨 `requirement-intake` 下游交接、`pre-commit-self-check` P0/P1 例外说明规范、`workspace-bug-diagnosis` 症状 vs 根因自检、`project-plan-writer` 单仓符号可追溯性，并同步升级 `workflows/templates/gitlab-mr-template.md`。
- **第 71–75 轮 (`e7cd09b`..`747fbc9`)**：为后端/前端 `AGENTS.md` 模板补齐 5 分钟填写提示，新增移动端通用 `mobile-agents.md`（14 行，零栈内编造）与团队群 `team-rollout-notice.md` 试点通知模板；在 `cards.md` 增加 `C-21`–`C-40` 快速评审分级索引并扩展路由反例集。
- **第 76–80 轮（本轮最终验收）**：对齐 `skill-routing-cases.json` 负例校验与 `WORKFLOW.md`/`team-guide.md` 试点入口，全仓统一 LF 换行符并同步 `openai.yaml` 与 `CHANGELOG.md`；重装 10 个 Skill 到三端目录，复跑 4 项必过自查、`eval_skills.py` 10/10 与空目录三端安装/安全卸载/重装演练，导出最终 `release/1.2.0` (`r80`) 离线补丁包与 10 关卡靶场演练包。

## 待你回答/确认的问题（非阻塞 1.2.0）
1. **待确认的 20 条经验卡（`C-21`–`C-40`）是否确认合入 Skill（或挑选其中哪几条）？**（当前均标 `待确认`，0 条进入 Skill）
2. **DocTool 外部下载地址**：如需补齐，请提供发行包地址与校验摘要。
3. **`hcp` 业务仓精确命令与禁区目录**：如需启用 `_work/1.2.0/drafts/hcp-AGENTS.md`，请补齐其中标记 `未知` 的项。
