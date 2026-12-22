# ai-dev-hub 1.2.0 状态记录

## 当前轮次
- 轮次：0（开工完成）
- 分支：`release/1.2.0`
- 基线提交：`a656855`

## 待办（按序）
- [ ] 1. 挖经验：社区全流程质量把控与踩坑经验 + 组内同步与 AI 赋能实践，沉淀至 `_work/1.2.0/cards.md`（待确认），提出第一批问题。
- [ ] 2. 清框架：删 `hub-*`、`.trellis`、`workflow.py`、`evidence.py`、`.claude/`、`.agent/`；按新定位重写 `README.md`、`AGENTS.md`。
- [ ] 3. 需求、详设、故障报告、计划 4 个 Skill 改为自包含：依赖的规范拷进各自 `references/`；DocTool 移出仓库，下载地址问用户。
- [ ] 4. 新 Skill「接需求」：澄清时问什么 + 开发准入 20 项，输出缺项和依据。（依赖：经验卡确认）
- [ ] 5. 新 Skill「提交前自查」：打回点和踩过的坑，逐条对照 diff，输出命中位置。（依赖：经验卡确认）
- [ ] 6. hcp 的 `AGENTS.md` 草稿（≤50 行）放 `_work/1.2.0/drafts/`。
- [ ] 7. 一条命令装到 Gemini、Codex、Claude Code 的用户级 Skill 目录（路径查官方文档）+ 5 分钟上手说明。

## 自查项
- [ ] 发布的 Skill 没有指向自身目录外的链接
- [ ] 每个检查点有依据且已确认
- [ ] 安装命令在空目录演练通过
- [ ] 照 README 从零能走通

## 已完成及证据
- **开工**：创建分支 `release/1.2.0`，原样写入 `_work/1.2.0/LOOP.md`，初始化 `_work/1.2.0/STATE.md` 与 `_work/1.2.0/cards.md`。
  - 证据：`git checkout -b release/1.2.0` 输出 `Switched to a new branch 'release/1.2.0'`。

## 待你回答的问题
（暂无，将于第 1 轮提出）
