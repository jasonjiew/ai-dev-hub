# AI Dev Hub v1.3.0-beta

团队共用的 AI Skill 和模板。装到自己电脑后，在任意业务仓打开 Gemini CLI、Codex 或 Claude Code，就能按团队的检查点接需求、查 Bug、审 MR、写文档。业务代码留在各自的业务仓，不用放进本仓。

> **当前为 `v1.3.0-beta` 试用版（已合入 `main`）。** 静态检查、单元测试和安装演练已通过；客户端里能否正确触发、真实任务效果如何，还在等试用结果。想用上一版，见[退回 1.2.0](#退回-120)。

## 1.3.0-beta 改了什么

- **查 Bug**：先复现，再查当初为什么这么写；两次没修好就回头查前提，不接着猜。你要求修复时，定位清楚后直接改并跑回归。
- **审 MR**：每条结论标 1–5 级证据等级，能看出是实际跑过的，还是推断的。
- **架构方案（新增）**：`architecture-design`，先比较方案，你认可后再动手。
- **项目验证（新增）**：`verification-skill-builder`，给业务仓建一套能反复执行的真实验证，应用改版后可以接着维护。
- **去掉红线条款**：移除 `POLICY.md` 和各处重复的授权说明。能不能读写文件、执行命令、提交推送，由你所用客户端的权限设置决定。

业务代码检查点（越权、SQL 注入、密钥混进 diff 等）、正式文档格式，以及“没跑测试就写没跑”的要求都保留。完整记录见 [CHANGELOG](CHANGELOG.md)。

## 1. 一条命令安装（用户级 Skill 目录）

拉取最新 `main`（或切到 `1.3.0-beta` 分支）后，在本仓根目录执行下面的命令，会同时装到三个客户端。同名 Skill 会被覆盖，你自己的其他 Skill 不受影响。

**Windows PowerShell：**

```powershell
@("$HOME\.gemini\skills","$HOME\.agents\skills","$HOME\.claude\skills") | ForEach-Object { New-Item -ItemType Directory -Force -Path $_ | Out-Null; Copy-Item -Recurse -Force ".agents\skills\*" $_ }
```

**Linux / macOS / Git Bash：**

```bash
for d in "$HOME/.gemini/skills" "$HOME/.agents/skills" "$HOME/.claude/skills"; do mkdir -p "$d" && cp -R .agents/skills/* "$d/"; done
```

只用一个客户端时，命令里只留对应的目录。装完到业务仓新开一个会话，确认能看到 Skill：

| 客户端 | 安装目录 | 怎么确认 | 官方文档 |
| --- | --- | --- | --- |
| Gemini CLI | `~/.gemini/skills/` | 输入 `/skills list` | [Skills](https://geminicli.com/docs/cli/skills/) |
| Codex | `~/.agents/skills/` | 输入 `/skills` 或 `$` | [Skills](https://learn.chatgpt.com/docs/build-skills) |
| Claude Code | `~/.claude/skills/` | 输入 `/` | [Skills](https://code.claude.com/docs/en/skills) |

## 2. 怎么用

在业务仓里直接说要做什么，客户端会自动选对应的 Skill：

| 你要做的事 | 可以这样说 | 用到的 Skill |
| --- | --- | --- |
| 接需求 | “刚接到一个导出报表的需求，先列澄清问题，再核对开发准入 20 项” | `requirement-intake` |
| 写需求说明书 | “按 KF-2090 把这几条已确认的要点写成正式需求” | `requirement-doc-writer` |
| 写详细设计 | “按康尚健康云六块结构补全这个模块的详设” | `design-doc-writer` |
| 比较架构方案 | “重新划分这几个模块的职责，比较两种方案” | `architecture-design` |
| 排计划、估工时 | “根据这份 PRD 拆开发任务并估工时” | `project-plan-writer` |
| 完整安全建模 | “新增跨租户登录，做一份 L3 STRIDE 威胁建模” | `threat-modeling` |
| 查 Bug、改 Bug | “订单超时回调偶尔丢单，定位原因并修掉” | `workspace-bug-diagnosis` |
| 提交前自查 | “准备提交了，按打回清单扫一下当前 diff” | `pre-commit-self-check` |
| 审 MR | “只读审查这个 MR，标出证据等级” | `workspace-change-review` |
| 写客户故障报告 | “按 YMOP-RD-03-501 写这次现场故障的分析报告” | `fault-analysis-report-writer` |
| 建项目验证 | 需要点名，见下方 | `verification-skill-builder` |
| 复盘 AI 执行过程 | 需要点名，见下方 | `workflow-debug` |

故障报告要导出 DOCX 时，需另装外部 DocTool 并配置 `DOC_TOOL_CLI`。

### 需要点名的两个 Skill

`verification-skill-builder` 和 `workflow-debug` 不会自动触发：

- **Claude Code**：`/verification-skill-builder 给这个项目建验证入口`
- **Codex**：`$verification-skill-builder 给这个项目建验证入口`
- **Gemini CLI**：官方文档没有按名称调用的命令，在对话里说明要用哪个 Skill。

### 审 MR 的证据等级

| 等级 | 含义 |
| --- | --- |
| 1 | 只是判断，列入“待验证”，不当作问题上报 |
| 2 | 指到了具体的 `文件:行` 或依赖库源码 |
| 3 | 逐步推演过，能说明坏情况会不会发生 |
| 4 | 用脚本或测试跑过真实代码 |
| 5 | 在运行中的应用里复现 |

## 3. 试用建议

第一次用，先从两个高频动作开始：接需求用 `requirement-intake`，提 MR 前用 `pre-commit-self-check`。

评估 1.3.0-beta 时，挑 2–3 个真实 Bug 或 MR，用 1.2.0 和 1.3.0-beta 各做一遍，记下：

- 有没有触发对的 Skill；
- 结论有没有错报或漏报；
- 你人工纠正了几次。

详细的对照方法和记录表见 [Skill 实效对照](workflows/evals/behavioral-pilot.md)。

## 4. 更新、核对、退回与卸载

### 更新

安装是静态拷贝，本仓更新后不会自动同步。`git pull` 后重新执行第 1 节的安装命令。

### 核对已安装的版本

在本仓根目录执行，没有输出就是一致。下面以 Codex 为例，其他客户端换成对应的安装目录。

```powershell
$d = "$HOME\.agents\skills"; $s = (Resolve-Path ".agents\skills").Path; Get-ChildItem -Recurse -File $s | ForEach-Object { $r = $_.FullName.Substring($s.Length); if (-not (Test-Path "$d$r") -or (Get-FileHash $_.FullName).Hash -ne (Get-FileHash "$d$r").Hash) { "不一致：$r" } }
```

```bash
for s in .agents/skills/*/; do diff -rq "$s" "$HOME/.agents/skills/$(basename "$s")"; done
```

装有透明加密软件的电脑请用 PowerShell 核对，Git Bash 可能读到密文，把相同的文件误报为不同。

### 退回 1.2.0

1. 在 1.3.0-beta 的目录里执行下面的卸载命令，新增的 2 个 Skill 会一并移除。
2. 切到 `release/1.2.0` 分支，重新执行安装命令。

### 卸载

只删除本仓发布的 Skill，在本仓根目录执行：

```powershell
Get-ChildItem -Directory ".agents\skills" | ForEach-Object { $n = $_.Name; @("$HOME\.gemini\skills","$HOME\.agents\skills","$HOME\.claude\skills") | ForEach-Object { Remove-Item -Recurse -Force -ErrorAction SilentlyContinue (Join-Path $_ $n) } }
```

```bash
for s in .agents/skills/*/; do name="$(basename "$s")"; for d in "$HOME/.gemini/skills" "$HOME/.agents/skills" "$HOME/.claude/skills"; do rm -rf "$d/$name"; done; done
```

### 从 1.1.x 升级

- 业务仓不用再放进 `ai-dev-hub`，放回你习惯的目录即可。
- `hub-start`、`hub-check` 和 `.trellis` 已停用。以前拷到 `~/.gemini/skills`、`~/.agents/skills`、`~/.codex/skills` 或 `~/.claude/skills` 的 `hub-*` 目录可以直接删除。

## 5. 常见问题

- **看不到新 Skill**：重开会话；Gemini CLI 也可以执行 `/skills reload`。
- **没有自动触发**：先看是不是[需要点名的两个 Skill](#需要点名的两个-skill)；其他的在话里直接写上 Skill 名称再试。
- **Codex 里出现重复 Skill**：删除旧目录 `~/.codex/skills/` 下的同名副本，只保留 `~/.agents/skills/`。
- **PowerShell 复制报错**：确认当前目录是 `ai-dev-hub` 根目录，能看到 `.agents\skills`。

## 6. 更多文档与维护

| 文档 | 内容 |
| --- | --- |
| [全流程 Skill 地图](WORKFLOW.md) | 各研发阶段用哪个 Skill，相近 Skill 怎么分工 |
| [团队使用手册](workflows/team-guide.md) | 日常使用说明 |
| [业务仓模板](workflows/templates/README.md) | `AGENTS.md`、GitLab MR、上线检查、交接卡等模板 |
| [贡献指南](CONTRIBUTING.md) | 怎么新增经验或修改 Skill |

维护时只改 `.agents/skills/`，不建 `.claude/`、`.agent/` 或 `.trellis/` 镜像。每个 `SKILL.md` 不超过 100 行，链接不能指向自身目录以外。改完运行 `python -B .agents/tools/eval_skills.py` 检查。
