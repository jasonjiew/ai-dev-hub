# 业务仓可复用模板索引

> 本目录存放面向独立业务仓的模板。将所需模板复制到对应业务仓的目标路径后，按仓库实际情况替换占位项即可（未知项保留 `未知`，不编造命令或目录）。

## 推荐日常使用

| 模板 | 建议复制到业务仓路径 | 用途 |
| --- | --- | --- |
| [project-agents.md](project-agents.md) | `<业务仓>/AGENTS.md` | 业务仓速查卡（≤50 行）：技术栈、构建/单测命令、禁区目录与安全护栏 |
| [frontend-agents.md](frontend-agents.md) | `<前端业务仓>/AGENTS.md` | 前端独立业务仓速查卡模板（≤30 行，仅含通用工程护栏，不编造栈内细节） |
| [gitlab-mr-template.md](gitlab-mr-template.md) | `<业务仓>/.gitlab/merge_request_templates/Default.md` | GitLab MR 描述模板，对齐 1.2.0 已确认的提交前自查点与真实验证记录 |
| [release-checklist.md](release-checklist.md) | 每次发布复制到发布单/变更工单 | 上线前核查最新 HEAD 验证、两阶段库表变更与可执行回滚方案（`C-13` / `C-16` / `C-17`） |
| [bug-reply-template.md](bug-reply-template.md) | 缺陷单回复「已解决」时直接复制 | 规范填写根因、修复措施、真实修复提交/待提交、源码位置与回归用例（`C-14` / `C-15`） |
| [handoff-card.md](handoff-card.md) | 跨人/跨会话交接时复制到任务评论或临时交接单 | 记录代码 HEAD、已完成/未完成项、验证状态与阻塞项，不依赖父目录 |
| [experience-enforcement-card.md](experience-enforcement-card.md) | 现有经验卡/缺陷/MR 证据记录 | 重复错误固化为机器可验证防线，保留负责人确认 |

## 参考草稿与可选结构

| 文件 | 说明 |
| --- | --- |
| [hcp 业务仓 AGENTS 草稿](../../_work/1.2.0/drafts/hcp-AGENTS.md) | 基于 `project-agents.md` 起草的 `hcp` 单仓样例（28 行，待补齐精确命令后迁入 `hcp` 仓） |
| [task-facts.json](task-facts.json) | 可选的单任务结构化事实记录模板（供跨排障/故障报告阶段交接参考） |
| [stack-entry.md](stack-entry.md) | 可选的技术栈差异说明模板（按真实语言/构建差异补充，不替其他端编造经验） |
| `mobile-agents.md` | 移动端独立业务仓 `AGENTS.md` 模板（仅含通用工程护栏） | 移动端业务仓负责人启用 |
| `team-rollout-notice.md` | 团队群 5 分钟装包与 2 周双节点试点通知模板 | 技术负责人推广试点 |
