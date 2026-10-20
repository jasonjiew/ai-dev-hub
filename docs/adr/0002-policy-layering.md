# ADR-0002：POLICY 单一出处与分层

- 状态：已采纳（2026-10-17）
- 关联：审查报告 P1–P4、P8、P9

## 背景

- 同一条红线在 AGENTS、WORKFLOW、README、task-contract 和 Skills 中反复出现，表述各不相同（P2）。
- 全文约 890 个“不”字（P1）。
- 修 Bug 时，在读到代码之前要先读约 17 K 字符的规则（P8）。
- 公司制度和 HCP 实例混在核心层（P9）。
- 业界经验：CLAUDE.md / AGENTS.md 属于建议性质，遵守率约 70–80%；文件膨胀会让模型忽略指令；绝对规则应放在 Hook 或权限中（Anthropic Claude Code best practices；AGENTS.md 实践建议约 150 行以内、使用编号和肯定句、always / ask / never 三档）。
- 2026-10-17 基线实测（Gemini 3.8 Flash，agy，14 个环节用例）的结论见 CHANGELOG 0.3.0。

## 决定

| 层 | 文件 | 规则 |
| --- | --- | --- |
| L0 执行 | `enforcement/` | 能用工具拦截的条目落到 Hook 或权限中 |
| L1 红线 | `POLICY.md` | R-01…R-11 是唯一出处，其他文件只引用编号 |
| L2 路由 | `AGENTS.md` | 选项目、选场景、确定回答格式，不复述红线 |
| L3 流程 | `WORKFLOW.md`、`workflows/` | 用肯定句写“怎么做” |
| L4 方法 | `.agents/skills/` | 按需加载 |
| L5 覆盖层 | `overlays/` | 公司规范和 HCP 实例 |

## 后果

- 修 Bug 场景常驻阅读量从约 17 K 降到约 8 K 字符（POLICY + AGENTS + WORKFLOW 相关节 + investigation + Skill）。
- 新增规则必须说明真实失败，并通过回归验证（见 workflows/document.md §框架维护）。
- 提示词仍然不是沙箱，R-05/R-06 的读取范围需要宿主支持；当前只能靠回归检测。
