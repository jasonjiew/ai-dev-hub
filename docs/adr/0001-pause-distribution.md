# ADR-0001：独立分发移入 attic

- 状态：已采纳（2026-10-17）
- 关联：审查报告 P5、P6

## 背景

独立仓分发（`ai_pack.py`、export/validate、profiles、ai-workflow schema、package-version）约 56 KB 代码加 17 KB 教程。它从 v0.2 起已“退出默认路径、暂停扩展”，没有业务仓接入（`hcp/.ai-workflow`、`hcp-boot-ui/.ai-workflow` 均不存在）。但 AGENTS、WORKFLOW、README 和 Skills 中仍有约 20 处“仅已接入独立仓 / 维护教程”说明，每个任务都要读到并跳过。

## 决定

把分发代码、测试、profiles、schema、教程和旧架构文档整体用 `git mv` 移到 `attic/distribution/`，核心文件不再提及。保留 `scripts/workflow.py` 与 `task-facts.schema.json`，它们属于任务事实，与分发无关。

## 后果

- 常驻规则减少约 2–3 KB，路由不再有分支。
- 重新启用时，按 `attic/distribution/README.md` 的条件重新评估，并从 Git 历史恢复引用。
- 不删除任何历史，可整体回退。
