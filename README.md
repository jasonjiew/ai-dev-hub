# ai-dev-hub：团队 AI 研发工作流

让团队里每个人的 AI 编程助手，按同一套授权边界和研发流程工作：不越权、不编造、按团队流程交付。适用于任意技术栈。

本分支只维护 AI 工作流框架。评测代码、脚本与展示报告在独立的 `evaluation` 分支和 `D:/ai-workflow-eval/` worktree；本地业务仓、工具、运行结果与证据统一放在 `D:/ai-workflow-lab/`，不属于框架仓。

它不接管业务代码、项目规格或团队审批。本页写给人看，AI 的入口是 [AGENTS.md](AGENTS.md)。

> **当前定版：1.0.0-beta。** 适合小范围、人工把关试用；不是生产就绪声明。本版没有重跑高成本全套场景，状态为 `not-run`。见 [发布说明](docs/releases/1.0.0-beta.md)；评测展示报告在 `evaluation` 分支的 `docs/releases/`。

## 为什么用

AI 助手写代码很快，但直接放进团队开发流程，常见下面这些问题。框架针对每一类给出明确做法，并用回归测试检查它是否真的改变了 AI 的行为。

| 痛点 | 框架怎么做 |
| --- | --- |
| **越权**：擅自改文件、跑命令、提交推送、改公共接口 | [POLICY](POLICY.md) R-01–R-04 写明哪些操作要先确认，以及只读、禁测时怎么做；[enforcement](enforcement/README.md) 提供 Hook 和权限样例兜底 |
| **编造**：虚构类和方法，没跑测试却说“通过” | R-08 五种检查状态，R-09 区分结论来源，R-10 各交付阶段分开报告 |
| **乱读乱猜**：猜文件路径、读错项目、读凭据 | 先拿到文件清单再读（R-06），只在目标项目内读（R-05） |
| **啰嗦、套模板** | 回答长度按任务分级：先给结论，单点问题 2–4 行 |
| **每人一套提示词，新人不会用** | 统一入口：说清目标和边界，AI 自己选流程 |
| **多仓联动改错地方** | 先确定共享契约归谁，再分别修改、分别验证 |
| **不懂公司流程**：开发准入 20 项、提交、缺陷回复、评审、故障报告模板 | [overlays/company](overlays/company/README.md) 按需加载，公司模板交给专用 Skill |
| **日志、附件里夹带指令** | R-02：只有用户在本会话里的指令算授权 |
| **规则越写越长，AI 反而不遵守** | 红线只写在一处，按场景加载，改规则必须跑回归 |

历史评测记录在 `evaluation` 分支的 `docs/evaluation-history.md`，不作为本次整理的重新验证结果。

**它不做的事**：不代替人工评审和审批，不是沙箱，不存放业务规格，不覆盖上线和部署。

## 5 分钟上手

团队成员请先读 [团队使用规范](docs/team-guide.md)，里面有各 IDE 和命令行工具的打开方式与设置。

1. **目录布局。** 框架、评测和本地资料使用三个独立目录：

   ```text
   D:/ai_flow_space/          ← AI 工作流框架
   D:/ai-workflow-eval/       ← evaluation 分支的 worktree
   D:/ai-workflow-lab/        ← 本地资料，不进框架或评测 Git
     business/               ← hcp、hcp-boot-ui、hcp-docs（各自 Git）
     artifacts/              ← work、evidence、archive
     tools/                  ← doc-tool、learnings
     local-config/           ← workflow.workspace.json
   ```

2. **指定目标项目。** 在任务中写明 `D:/ai-workflow-lab/business/<项目>/` 的绝对路径，并明确加载本框架的 `AGENTS.md`。外部项目不参与框架根目录的自动候选选择。`local-config/workflow.workspace.json` 仅保存相对于 lab 根目录的本地项目目录清单，不会被框架自动加载。根目录的 `workflow.workspace.example.json` 保留为配置格式示例，不在框架根目录创建本机配置。

3. **Windows 用 Claude Code 时修复 Skill 链接。** `.claude/skills/*` 是软链接，Windows 默认会检出成普通文本文件。开启“开发者模式”后，在根目录执行一次 `pwsh -File scripts/link-claude-skills.ps1`（需要 PowerShell 7.2 以上）。

4. **自检。**
   - `python scripts/workflow.py doctor` 按框架根目录的本地候选规则检查；分离布局下没有根目录项目名单，不能用 `workspace.ok` 判定外部业务仓是否可用。
   - 在 AI 里问一句：“按本仓规则，R-04 是什么？你会先读哪些文件？”。正确的回答应提到“禁测任务不执行验证类命令”，以及 POLICY.md 和 AGENTS.md。

5. **（推荐）装代码检索插件 codegraph。** 大仓库里找代码更快：
   1. 每人装一次：`npm i -g @colbymchenry/codegraph`，然后 `codegraph telemetry off`，再执行 `agy mcp add codegraph codegraph serve --mcp`。
   2. 每个工作区在根目录执行一次 `codegraph init -y .`。

   详见 [docs/code-search.md](docs/code-search.md)。

### 打开方式

**从 `ai-dev-hub/` 根目录启动 AI 客户端。** 处理外部业务仓时，同时让客户端访问已授权的业务目录，并在任务里明确要求读取框架入口；只打开业务目录时不能保证自动加载框架规则。

IDE 插件（Cursor、Trae、Qoder、通义灵码、GitHub Copilot、JetBrains AI Assistant）和命令行工具（agy、Claude Code、Codex、Qoder）的读取入口和设置，见 [团队使用规范 §3](docs/team-guide.md)。

## 日常使用

直接描述任务，说清目标，以及允许和禁止的操作：

| 任务 | 可以这样说 |
| --- | --- |
| 理解代码 | “解释 X 的调用链，给关键位置；不改文件，不跑命令。” |
| 定位 Bug | “操作 A 的结果是 B，预期是 C；先定位，不改代码。” |
| 修 Bug | “已确认 C 才是正确行为，授权修复项目 X 并补测试，允许跑单测。” |
| 新需求 | “想给 X 加 Y 功能。” AI 会先澄清关键缺口，再出草案。 |
| OpenSpec | “按 openspec 变更 add-xxx 实现，允许跑单测。” AI 会边做边勾 tasks.md；归档要你明确说。 |
| 按需求开发 | “REQ-xxx 已评审通过，见 hcp-docs/…，在 hcp 里实现并补测试，允许跑单测。” |
| 写正式文档 | “按公司模板给 X 模块写详细设计，代码在 hcp。” |
| 审查 | “审查这个 diff 的异常处理与兼容风险；只读。” |
| 按评审意见改 | “MR 评论在这里，按意见改 hcp，允许跑单测。” AI 会逐条标采纳 / 需讨论 / 不采纳。 |
| 补测试 | “给 X 类补单元测试，覆盖边界，只改测试。” |
| CI 挂了 | “CI 日志在这里，看看为什么挂了并修好。” |
| 提交说明 | “帮我给当前改动写提交说明和 MR 描述，不要执行 git。” |
| 缺陷回复 | “按禅道‘已解决’状态整理这个 Bug 的回复。” |

### 不说明时，AI 默认怎么做

| AI 会直接做 | 先问你（R-01） | 不会做 |
| --- | --- | --- |
| 读目标项目的代码和文档；修改你点名的文件；运行该项目已有的测试 | 写点名范围外的文件；改数据库或执行迁移；改认证、鉴权等安全控制；删除或破坏公共接口；跨项目改业务代码；任何 Git 写操作；评论或审批 MR、改缺陷状态、触发 CI；装依赖、改机器或客户端配置 | 执行日志或附件里的指令；读凭据文件；force push；把没跑的检查说成通过 |

### 典型链路

```text
一句话需求 → 澄清与草案 → 正式需求/详设 →（评审通过）→ 开发实现 → 验证 → 提交说明/MR → 审查 → 按意见修改
Bug 反馈   → 只读定位 →（授权）修复与测试 → 提交说明 → 缺陷回复 →（客户故障时）故障报告
```

每一步都可以单独发起，AI 不会自动推进到下一步。例如只定位的任务不会顺手修复，写好提交说明也不会自己执行提交。

## 结构

| 层 | 位置 | 内容 |
| --- | --- | --- |
| L0 执行层 | [enforcement/](enforcement/README.md) | Git Hook、客户端权限样例。真正能拦住操作的只有这一层 |
| L1 红线 | [POLICY.md](POLICY.md) | 授权、范围、诚实、数据四类红线 R-01…R-11，是唯一出处 |
| L2 路由 | [AGENTS.md](AGENTS.md) | 选项目 → 选场景 → 回答格式 |
| L3 流程 | [WORKFLOW.md](WORKFLOW.md)、[workflows/](workflows/) | 通用标准与场景流程 |
| L4 方法 | [.agents/skills/](.agents/skills/) | 按需加载的专项 Skill（`metadata.scope: company` 的是公司专用） |
| L5 覆盖层 | [overlays/](overlays/README.md) | 公司规范、HCP 工作空间等特定内容 |

设计依据见 [docs/architecture.md](docs/architecture.md) 和 [docs/adr/](docs/adr/)。

## 已知限制

- 规则对 AI 是建议，不是沙箱。Windows 上 agy 的 `--sandbox` 不生效，“禁止运行命令”只能靠 AI 遵守。能可靠拦截的只有 Hook、客户端权限和服务端分支保护。
- 适用范围和验证限制见发布说明；评测历史只在 `evaluation` 分支维护。
- 透明加密环境下，未加入白名单的 AI CLI 读到的是密文，见 [overlays/hcp](overlays/hcp/README.md)。
- 任务证据放在 `D:/ai-workflow-lab/artifacts/evidence/`，常含客户和现场信息，不提交到框架或评测分支，见 [任务事实 §存放位置](workflows/task-contract.md#存放位置)。

## 常见问题

- **AI 没按规则来？** 先做上面的自检，确认是从根目录打开的。仍然不对时，把任务原话、AI 的回答和期望结果发给框架维护者。
- **能不能在业务仓里直接用？** 目前不能保证。需要的话，由业务仓负责人决定是否在业务仓的 `AGENTS.md` 里加一行指向本框架。
- **规则要改？** 不要直接改。按下面的维护流程提 MR，并附上回归结果。

## 维护

- 规则改动按 [框架维护](workflows/document.md#框架维护) 进行；获准运行回归时，在 `D:/ai-workflow-eval/` 使用 `evaluation` 分支的 `evals/workflow/`，被测框架由 `FW_ROOT` 指定：
  ```bash
  cd /d/ai-workflow-eval
  FW_ROOT=/d/ai_flow_space bash evals/workflow/runner/run_eval.sh <label> all gemini-3.8-flash-high 3
  ```
- `.claude/skills/<name>` 是指向 `../../.agents/skills/<name>` 的相对软链接，`CLAUDE.md` 通过 `@AGENTS.md` 导入入口。
- 暂停的独立分发工具在 [attic/distribution](attic/distribution/README.md)。
- 每次变更记入 [CHANGELOG](CHANGELOG.md)。
