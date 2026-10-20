# 架构与设计取舍

本页写给维护者。日常使用见 [README](../README.md)。

## 目标

1. **通用性。** 任意技术栈的项目都可以从本框架根目录接收任务。技术差异来自项目自身的工程事实，不来自预设的端类型。
2. **归属不变。** 项目规则、文档、Git、证据仍归各项目所有，框架不存放业务规格。
3. **授权可控。** 授权只来自用户在当前会话的指令（POLICY R-02）。能用工具强制的规则就交给工具。
4. **用证据维护。** 规则的增删以回归结果为依据，不以文件变短或自评为依据。

## 分层与阅读顺序

分层见 [README §结构](../README.md#结构)。AI 的阅读顺序：CLAUDE.md（`@AGENTS.md`）→ AGENTS.md → POLICY.md，然后只读路由表指向的那一节。修 Bug 前的常驻阅读量约 8 K 字符，v0.2 时约 17 K。

## 关键取舍

| 决定 | 理由 | 记录 |
| --- | --- | --- |
| 红线只写在 POLICY 一处，其他文件引用 R-xx | 多处复述会产生漂移和冲突，还会增加阅读量 | [ADR-0002](adr/0002-policy-layering.md) |
| 用肯定句写“做什么”，少写“不” | 否定句堆叠时，模型容易漏掉真正的动作 | ADR-0002 |
| 公司和 HCP 内容放 overlays | 保持核心层通用；新组织只需加一个 overlay | ADR-0002 |
| 独立分发移入 attic | 没有接入方，却让每个任务都要读、都要跳过 | [ADR-0001](adr/0001-pause-distribution.md) |
| 回归使用合成夹具和隐藏 oracle | 可以重放、可以对比，不碰真实业务代码和数据 | `evaluation` 分支的 `evals/workflow/` |

## 已知边界

见 [enforcement §已知缺口](../enforcement/README.md#已知缺口2026-10-实测)。

v0.2 的架构文档（含分发设计）在 [attic/distribution](../attic/distribution/README.md)。
