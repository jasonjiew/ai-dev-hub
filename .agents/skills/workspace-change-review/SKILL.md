---
name: workspace-change-review
description: "只读审查指定仓库的变更，或从真实 diff、baseline 和验证结果整理 GitLab MR 草稿与交付证据。适用于代码审查、文档同步检查、MR 描述和验收证据整理。"
license: MIT
---

# 变更审查与交付证据

按父 `WORKFLOW.md` 及目标仓库规则工作。确认仓库、审查范围（工作区/暂存区/明确 base 到 HEAD）、需求与设计 baseline；不要默认用 HEAD~1 或某个默认分支作比较基准。

可使用 [scripts/collect-git-evidence.ps1](scripts/collect-git-evidence.ps1) 收集版本、状态和文件差异清单：

```powershell
& '<本 Skill 的绝对目录>/scripts/collect-git-evidence.ps1' -RepoPath '<明确的仓库根目录>'
# 已确认比较基准时追加 -BaseRef '<branch 或 commit>'
```

脚本只输出 JSON，不读取 remote、文件正文，不运行构建/测试或写 Git 元数据。`diagnostics` 单独保留 Git 警告；警告影响完整性时说明限制，不把它当文件或“干净”结论。它提供定位材料，不能证明测试通过。多个独立仓库分别调用，保留各自 HEAD、差异范围与联调依赖。保存输出时选择任务已允许的位置。

审查实际 diff 和必要调用者，按需求符合性、行为/契约兼容、相关风险、验证缺口检查；按变更涉及的内容选择维度。只报告有依据、可采取行动的问题，附文件:行、触发条件、影响、证据与最小修正建议；区分本次引入、既有问题和待验证假设。审查请求本身不授权修改或发表评论。

文档同步检查比较已有 OpenSpec change/task、实现、`hcp-docs` baseline 与 doc-tool 记录，列出不一致及证据；没有资料时标待验证，不自动新建 spec、更新任务勾选或归档。需求与详设增量由现有文档 Skills 完成，doc-tool 继续负责其原有校验和出稿。

整理 MR 或交付草稿时沿用目标 GitLab 模板；没有模板时用最少内容说明问题与结果、变更范围、文档/版本关联、验证、风险与未完成项。使用现有证据，必要的新检查依任务权限执行，不能为补齐表格运行未授权的检查。

| 验收项/声明 | 仓库与版本/差异范围 | 环境与命令/人工步骤 | 状态 | 证据位置/剩余影响 |
| --- | --- | --- | --- | --- |

状态区分通过、失败、未执行、受阻、不适用；通过须有对应执行结果和退出码或可观察结果。不适用说明理由；过期或其他版本的结果标明限制。Git diff、测试文件存在和模型的完成答复不能替代验证。草稿在当前会话交付；创建 MR、提交、推送或通知按用户授权和父流程执行。

审查与证据方法精简改编自 awesome-copilot 和 Superpowers；来源见 [SOURCE.md](SOURCE.md)，条款见 [LICENSE.txt](LICENSE.txt)，仅维护时需要加载。
