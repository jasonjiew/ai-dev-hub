# AI Dev Hub (v1.2.0)

> 团队共享的 **Skill 与模板发布源**。本仓不再作为父工作目录——同事直接在各自的业务仓里照常开发，将本仓 Skill 安装到用户级目录后，即可在所有业务仓自动带上团队沉淀的检查点、文档规范与自查能力。

## 定位变化（1.2.0）

- **不再是父工作目录**：无需把业务仓放到本仓下，也无需在本仓运行任务状态机或父工作区脚本。
- **只做发布源**：本仓统一维护团队自包含 Skill（`.agents/skills/`）和单仓模板（`workflows/templates/`）。
- **用户级安装、全仓复用**：将 `.agents/skills/` 同步到 Gemini CLI、Codex 或 Claude Code 的用户级 Skill 目录后，在任意业务仓打开客户端即可触发。

## 仓库结构

```text
ai-dev-hub/
├─ AGENTS.md                  ← 本仓维护准则（发布源规则）
├─ README.md                  ← 定位、结构与安装说明
├─ .agents/
│  └─ skills/                 ← 团队发布的自包含 Skill 源目录
│     ├─ requirement-doc-writer/       ← 需求说明书编写
│     ├─ design-doc-writer/            ← 详细设计文档编写
│     ├─ fault-analysis-report-writer/ ← 故障分析报告编写
│     ├─ project-plan-writer/          ← 项目实施计划编写
│     ├─ workspace-bug-diagnosis/      ← Bug 定位与缺陷回复
│     ├─ workspace-change-review/      ← 只读代码与 MR 审查
│     ├─ threat-modeling/              ← 安全威胁建模
│     └─ workflow-debug/               ← 工作流排查
└─ workflows/
   └─ templates/              ← 业务仓 AGENTS.md、MR 等参考模板
```

## 快速安装与 5 分钟上手

> 安装命令与 5 分钟上手说明将在本版本待办 7 完成官方文档核对与空目录演练后补全。

## 维护约定

- 每个发布的 `SKILL.md` 控制在 100 行以内，细则放同目录 `references/`，且不得引用自身目录以外的仓库路径。
- 仅已确认并脱敏的团队经验与检查点才能进入发布 Skill；严禁写入客户名、患者数据、内网地址或密钥。
