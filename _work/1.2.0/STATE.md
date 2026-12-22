# ai-dev-hub 1.2.0 状态记录

## 当前轮次
- 轮次：4（已完成全部既有发布 Skill 自包含与脱敏校验，自查项 1 通过）
- 分支：`release/1.2.0`
- 基线提交：`a656855`

## 待办（按序）
- [x] 1. 挖经验：社区全流程质量把控与踩坑经验 + 组内同步与 AI 赋能实践，沉淀至 `_work/1.2.0/cards.md`（20 条待确认），提出第一批问题。
- [x] 2. 清框架：删 `hub-*`、`.trellis`、`workflow.py`、`evidence.py`、`.claude/`、`.agent/`；按新定位重写 `README.md`、`AGENTS.md`。
- [x] 3. 需求、详设、故障报告、计划 4 个 Skill 改为自包含：依赖的规范拷进各自 `references/`；DocTool 移出仓库，下载地址问用户。
- [ ] 4. 新 Skill「接需求」：澄清时问什么 + 开发准入 20 项，输出缺项和依据。（依赖：经验卡确认 & Q3）
- [ ] 5. 新 Skill「提交前自查」：打回点和踩过的坑，逐条对照 diff，输出命中位置。（依赖：经验卡确认 & Q4）
- [ ] 6. hcp 的 `AGENTS.md` 草稿（≤50 行）放 `_work/1.2.0/drafts/`。
- [ ] 7. 一条命令装到 Gemini、Codex、Claude Code 的用户级 Skill 目录（路径查官方文档）+ 5 分钟上手说明。

## 自查项
- [x] 发布的 Skill 没有指向自身目录外的链接
- [ ] 每个检查点有依据且已确认
- [ ] 安装命令在空目录演练通过
- [ ] 照 README 从零能走通

## 已完成及证据
- **开工**：创建分支 `release/1.2.0`，原样写入 `_work/1.2.0/LOOP.md`，初始化 `_work/1.2.0/STATE.md` 与 `_work/1.2.0/cards.md`。（commit `4ffc61c`）
- **第 1 轮（待办 1：挖经验）**：产出 20 条经验卡（`C-01`~`C-20`）至 `_work/1.2.0/cards.md`，全部为 `待确认`；提出首批 5 个问题。（commit `f430491`）
- **第 2 轮（待办 2：清框架）**：删除 `hub-*`、`.trellis/`、`workflow.py`、`evidence.py`、`.claude/`、`.agent/`；重写 `README.md`（38 行）与 `AGENTS.md`（24 行）。（commit `843f66d`）
- **第 3 轮（待办 3：4 个文档 Skill 自包含 + 移出 DocTool）**：4 个文档 Skill 全部移除外链且 `SKILL.md` ≤ 100 行，移出 `.tools/doc-tool`。（commit `25accfb`）
- **第 4 轮（自查项 1 收口：其余发布 Skill 自包含与脱敏）**：改造 `threat-modeling`、`workspace-bug-diagnosis`、`workspace-change-review` 移除所有指向目录外的相对链接，并清除 `workspace-change-review/SOURCE.md` 中的内网 IP 地址。
  - 证据：Python 扫描全部 8 个发布 Skill，输出 `ALL SKILLS PASS: <=100 lines, 0 external/broken links, 0 private IPs`。

## 待你回答的问题（第一批，共 5 个）
1. **经验卡确认**：`_work/1.2.0/cards.md` 中首批 20 条（`C-01` ~ `C-20`）经验卡，哪些可直接改为 `已确认` 写入 Skill，哪些需要修改或删除？
2. **DocTool 下载地址**：已将 `.tools/doc-tool` 移出仓库，请提供 DocTool 外部下载地址与校验摘要，以便回填到 `fault-analysis-report-writer/references/document-toolchain.md`。
3. **开发准入 20 项口径**：新 Skill「接需求」中的“开发准入 20 项”，是否直接沿用本仓 `workflows/context/company/standards.md` 的原表 1–20 项，还是需要增删/替换具体条目？
4. **你最常打回的具体点**：新 Skill「提交前自查」需要纳入你的真实打回点和踩坑，请给出你最常打回的 3–5 个具体案例（脱敏描述即可，最好带对应场景或反例）。
5. **hcp 仓构建与禁区**：`hcp` 业务仓的 `AGENTS.md` 草稿，除本仓 `workflows/context/hcp/README.md` 已知约定外，是否有必须写死的具体构建/测试命令或禁止 AI 改动的目录？
