# AI Dev Hub

> 团队内部的 AI 研发工作空间。打开一个父目录，按任务读取对应工程、规则和 Skills；业务代码、需求文档、构建与 Git 仍由各业务仓管理。

[团队使用手册](workflows/team-guide.html) · [语雀导入版 Markdown](workflows/team-guide.md) · [团队介绍](workflows/team-promotion.html) · [规则入口](AGENTS.md) · [架构与职责](workflows/architecture.md) · [授权边界](POLICY.md)

![工作流概览：工程与任务 → 统一工作流 → 按需执行 → 清楚交付](.agents/assets/workflow-overview.svg)

## 能做什么

- **少交代背景**：按任务选工程，读取该工程的规则、当前配置和对应技术栈入口。
- **按需走流程**：查询、小 Bug 保持轻量；需求变化、正式文档、跨仓协作再使用相应流程或 Skill。
- **说清结果**：把实现、测试、联调、部署和人工验收分开报告；没有运行的检查不会写成通过。

AI Dev Hub 提供团队方法和辅助校验，不代替业务仓的构建工具、GitLab/CI、客户端权限或人工决策。详细边界见[架构约定](workflows/architecture.md)。

## 快速开始

1. 从[内网项目页](http://192.168.0.242:8899/application/ai/ai-dev-hub)获取完整工作空间；可以[下载主线 ZIP](http://192.168.0.242:8899/application/ai/ai-dev-hub/-/archive/main/ai-dev-hub-main.zip)并解压。保留 `.agents/`、`.claude/`、`.tools/` 和 `workflows/`。
2. 把本次需要的**独立业务 Git 仓**放在父目录第一层。建议保留各仓的 `.git`，方便核对分支、diff 与证据；普通只读查询可以在没有 Git 元数据时进行，但无法据此证明版本和差异。
3. 在 Codex 或 Claude Code 中打开**父目录**，即同时包含 `AGENTS.md`、`POLICY.md` 和 `WORKFLOW.md` 的目录。
4. 第一次使用，先给一个只读任务，核对客户端确实读到入口和正确业务仓：

   > 请先读取本工作空间的 POLICY.md 和 AGENTS.md，说明 R-04 的含义、当前选中的工程和本任务要读取的规则。然后只读查看 hcp-boot-ui 的 package.json，告诉我有哪些构建脚本；不要修改文件或运行构建。

5. 之后直接描述真实任务，写清 **工程、目标、可操作范围、验收方式**。例如：“在 hcp-boot-ui 修复某页面的分页问题；可改前端代码并运行现有相关测试，先说明影响范围，最后给出实际结果。”

业务仓按需放入，不要求一次准备全部项目。根目录当前可放置如下结构：

```text
ai-dev-hub-main/                 ← 在客户端打开这一层
├─ AGENTS.md                     ← 选工程、选场景
├─ POLICY.md                     ← 授权与红线
├─ WORKFLOW.md                   ← 通用研发标准
├─ .agents/                      ← 团队 Skills 与辅助工具
├─ .claude/                      ← Claude Code 薄入口
├─ .tools/                       ← 随附文档工具等组件
├─ workflows/                    ← 场景与技术栈规则
├─ hcp/                          ← 业务仓，各自保留 .git
├─ hcp-boot-ui/                  ← 业务仓，各自保留 .git
└─ hcp-docs/                     ← 需要正式文档时放入
```

候选工程较多时，可把 `workflow.workspace.example.json` 复制为本机的 `workflow.workspace.json`，将 `projects` 改成实际存在的相对目录，例如 `{"projects": ["hcp", "hcp-boot-ui", "hcp-docs"]}`。它只限定候选范围，不授予修改权限；不需要时无需创建。

## 团队常用工程

| 方向 | 工程 | 用在什么任务 |
| --- | --- | --- |
| Windows PC | [somnus](http://192.168.0.242:8899/application/windows/somnus)、[kmepms](http://192.168.0.242:8899/application/windows/kmepms) | 呼吸机数据、曲线/报告；生产配置、串口与设备验证 |
| Android | [kmilight](http://192.168.0.242:8899/application/app/kmilight) | App 多模块、渠道、设备与真机任务 |
| 云端 | [hcp](http://192.168.0.242:8899/application/cloud/hcp/hcp)、[hcp-boot-ui](http://192.168.0.242:8899/application/cloud/hcp/individual-services/hcp-boot-ui) | Java 后端与 Vue 管理端；跨仓变更要分别验证 |
| 正式文档 | [hcp-docs](http://192.168.0.242:8899/application/cloud/doc/hcp-docs) | 需求说明书、详细设计等受控文档 |

上表用于选仓，来源是团队提供的 [2026-10-21 GitLab 调研快照](workflows/context/stack-survey-evidence.md)；当前分支、版本、构建命令和项目约定始终以目标仓的实际文件为准。Windows、Android、Java 和 Web 的入口由 [AGENTS.md](AGENTS.md#1-选项目) 按实际工程信号加载。

## 一次任务怎么走

```text
说明目标与边界 → AI 选仓并读取现状 → 澄清关键缺口 / 人工决策
             → 按需实现 → 运行获准的验证 → 分仓说明结果与待办
```

查询和小 Bug 用会话记录即可。复杂变更可按[变更流](workflows/change.md)使用 OpenSpec；跨会话、多仓或客户故障可按[任务事实](workflows/task-contract.md)保存来源、检查和下一步。正式需求、详设与故障报告按[文档流](workflows/document.md)选择公司 Skill。每个场景的入口见 [AGENTS.md](AGENTS.md#2-选场景)。

**结果只按实际证据写。** `passed` 为该检查的已验证通过，`failed` 为已观察失败，`not-run` 为未执行，`blocked` 为已确认的阻碍，`not-applicable` 为有理由的不适用。构建通过不等于测试通过，单仓通过不等于跨仓联调通过。详见[测试真相](workflows/test-truth.md)。

## 可选能力准备

基础流程不要求额外初始化。以下工具只在任务需要时接入，安装、项目初始化或更改客户端配置须符合 [POLICY R-01](POLICY.md#授权)。具体命令以官方文档和本机环境为准。

<details>
<summary>CodeGraph：已有大型工程的代码图检索</summary>

维护者在获准环境按 [CodeGraph 官方说明](https://github.com/colbymchenry/codegraph#get-started)安装 CLI；对**需要索引的业务仓**运行 `codegraph init <业务仓目录>`。需要 MCP 时再按官方步骤执行 `codegraph install` 并核对客户端配置。索引建在各业务仓，父工作区没有总索引。未接入时按[检索约定](workflows/code-search.md)使用限定范围搜索。

</details>

<details>
<summary>OpenSpec：复杂行为变更的规格与任务</summary>

确认目标业务仓已采用 OpenSpec，或由维护者按 [OpenSpec 安装说明](https://github.com/Fission-AI/OpenSpec/blob/main/docs/installation.md)准备 Node.js、CLI，并在**目标业务仓**执行 `openspec init --tools <客户端 ID>`；客户端 ID 先用 `openspec init --help` 核实。初始化前核对已有生成文件及其影响，不在父工作区初始化。提案、实现、校验与归档时机见[变更流 §OpenSpec](workflows/change.md#openspec)。

</details>

<details>
<summary>DocTool：公司 Word 文档</summary>

仓库随附 Windows x64 便携组件；团队交付包使用前应按[组件说明](.tools/doc-tool/README.md)核对来源与完整性。正式 Word 的目录和页码刷新仍需要本机 Microsoft Word。普通代码任务无需调用。文档调用与输出见[文档工具链](workflows/context/company/document-toolchain.md)。

</details>

## 维护

- 团队规则改 `POLICY.md` / `AGENTS.md` / `WORKFLOW.md`；专项方法只维护 `.agents/skills/`，`.claude/skills/` 是兼容入口。具体职责见[架构约定](workflows/architecture.md)。
- 辅助脚本见[工具说明](.agents/tools/README.md)，维护者可按[团队试点](workflows/validation-cards/team-pilot.md)运行静态检查、合成回归和真实任务验证。静态通过不证明客户端已加载，也不证明业务构建或设备验收。
- 升级与本地定制按[框架迭代](workflows/framework-evolution.md)逐项合并；变更记录见[CHANGELOG.md](CHANGELOG.md)。父仓默认忽略放入的业务仓；它们的代码、分支和 MR 始终独立管理。
- 如果客户端把入口显示为受控格式或乱码，暂停依赖该入口的自动路由，按团队合规方式核对文件访问并重做首次只读校验；不要把“文件存在”当作“客户端已读”。

团队宣讲可用[团队介绍](workflows/team-promotion.html)。更具体的上手示例、常见任务和交付检查见[团队使用手册](workflows/team-guide.html) · [语雀导入版 Markdown](workflows/team-guide.md)。
