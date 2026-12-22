# ai-dev-hub 1.2.0 状态记录

## 当前轮次
- 轮次：10（已完成全部待办与 4 项自查项全量验收；触发停止条件：自查项全过）
- 分支：`release/1.2.0`
- 基线提交：`a656855`

## 待办（按序）
- [x] 1. 挖经验：社区全流程质量把控与踩坑经验 + 组内同步与 AI 赋能实践，沉淀至 `_work/1.2.0/cards.md`（20 条已确认）。
- [x] 2. 清框架：删 `hub-*`、`.trellis`、`workflow.py`、`evidence.py`、`.claude/`、`.agent/`；按新定位重写 `README.md`、`AGENTS.md`。
- [x] 3. 需求、详设、故障报告、计划 4 个 Skill 改为自包含：依赖的规范拷进各自 `references/`；DocTool 移出仓库，下载地址标 `未知` 待补充。
- [x] 4. 新 Skill「接需求」(`requirement-intake`)：澄清必问清单 + 开发准入 20 项，输出缺项和依据。
- [x] 5. 新 Skill「提交前自查」(`pre-commit-self-check`)：已确认打回点与踩坑清单，逐条对照 diff 输出命中位置。
- [x] 6. hcp 的 `AGENTS.md` 草稿（28 行 ≤50 行）放 `_work/1.2.0/drafts/hcp-AGENTS.md`。
- [x] 7. 一条命令装到 Gemini、Codex、Claude Code 的用户级 Skill 目录（路径查官方文档）+ 5 分钟上手说明。

## 自查项
- [x] 发布的 Skill 没有指向自身目录外的链接
- [x] 每个检查点有依据且已确认
- [x] 安装命令在空目录演练通过
- [x] 照 README 从零能走通

## 已完成及证据
- **开工 (`4ffc61c`)**：创建分支 `release/1.2.0`，保存 `_work/1.2.0/LOOP.md`，初始化 `STATE.md` 与 `cards.md`。
- **第 1 轮 (`f430491`)**：挖经验沉淀 20 条全流程经验卡至 `_work/1.2.0/cards.md`，提出首批 5 个问题。
- **第 2 轮 (`843f66d`)**：清理 `hub-*`、`.trellis/`、`workflow.py`、`evidence.py`、`.claude/`、`.agent/`；按发布源新定位重写 `README.md` 与 `AGENTS.md`。
- **第 3 轮 (`25accfb`)**：需求/详设/故障报告/计划 4 个 Skill 改为自包含，`git rm -rf .tools/doc-tool`。
- **第 4 轮 (`f5d5ee8`)**：其余 3 个既有 Skill 移除外链并清除内网 IP。
- **第 5 轮 (`0c50348`)**：起草 `_work/1.2.0/drafts/hcp-AGENTS.md`（28 行）。
- **第 6 轮 (`070fd49`)**：核对三端官方路径，写入一条命令安装与 5 分钟上手说明，空目录演练通过。
- **第 7 轮 (`3c90705`)**：按用户确认（“继续，按照你的建议来”）将 `C-01`~`C-20` 全部标记 `已确认`（已确认 20 / 待确认 0）。
- **第 8 轮 (`9fcebfb`)**：新增 `.agents/skills/requirement-intake/`（`SKILL.md` 45 行，含澄清清单与开发准入 20 项）。
- **第 9 轮 (`931e746`)**：新增 `.agents/skills/pre-commit-self-check/`（`SKILL.md` 46 行，含全部已确认打回点对照 diff 清单）。
- **第 10 轮（本轮最终验收）**：更新 `README.md` 收录全部 10 个 Skill，全量跑通 4 项自查脚本与空目录 10 Skill 演练。

## 停止原因
- 触发停止条件：**自查项全过**。

## 后续可选补充（不阻塞 1.2.0）
- 如需补齐 DocTool 外部下载地址，直接更新 `.agents/skills/fault-analysis-report-writer/references/document-toolchain.md` 中 `未知` 占位。
- 如需补齐 `hcp` 仓精确构建/单测命令与禁区目录，直接更新 `_work/1.2.0/drafts/hcp-AGENTS.md` 中 `未知` 占位后拷入 `hcp` 仓根目录。
