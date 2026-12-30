# AI Dev Hub (v1.3.0 试用版)

> 团队共享的 **Skill 与模板发布源**。本仓不再作为父工作目录——同事直接在各自的业务仓里照常干活，将本仓 Skill 装到用户级目录后，在任意业务仓打开 AI 客户端即可自动带上团队沉淀的检查点与文档规范。

## 1. 一条命令安装（用户级 Skill 目录）

经官方文档核对，三端用户级 Skill 目录如下：

| 客户端 | 用户级 Skill 目录 | 官方文档依据 |
| --- | --- | --- |
| Gemini CLI | `~/.gemini/skills/`（兼容 `~/.agents/skills/`） | `https://geminicli.com/docs/cli/skills/` |
| OpenAI Codex | `~/.agents/skills/`（避免与旧路径 `~/.codex/skills/` 重复） | `https://developers.openai.com/codex/customization/overview` |
| Claude Code | `~/.claude/skills/` | `https://code.claude.com/docs/en/skills` |

在本仓库根目录执行以下**一条命令**，即可同时安装到三个客户端的用户级目录：

**Linux / macOS / Git Bash：**

```bash
for d in "$HOME/.gemini/skills" "$HOME/.agents/skills" "$HOME/.claude/skills"; do mkdir -p "$d" && cp -R .agents/skills/* "$d/"; done
```

**Windows PowerShell：**

```powershell
@("$HOME\.gemini\skills","$HOME\.agents\skills","$HOME\.claude\skills") | ForEach-Object { New-Item -ItemType Directory -Force -Path $_ | Out-Null; Copy-Item -Recurse -Force ".agents\skills\*" $_ }
```

### 按需单端安装与卸载

只用单个客户端时，把上面命令中的目录列表改为对应单个路径即可（如只装 Gemini CLI：`mkdir -p "$HOME/.gemini/skills" && cp -R .agents/skills/* "$HOME/.gemini/skills/"`）。

如需仅卸载本仓发布的 Skill（保留你自己在用户目录里放的其他个人 Skill），在本仓根目录执行：

**Linux / macOS / Git Bash：**

```bash
for s in .agents/skills/*/; do name="$(basename "$s")"; for d in "$HOME/.gemini/skills" "$HOME/.agents/skills" "$HOME/.claude/skills"; do rm -rf "$d/$name"; done; done
```

**Windows PowerShell：**

```powershell
Get-ChildItem -Directory ".agents\skills" | ForEach-Object { $n = $_.Name; @("$HOME\.gemini\skills","$HOME\.agents\skills","$HOME\.claude\skills") | ForEach-Object { Remove-Item -Recurse -Force -ErrorAction SilentlyContinue (Join-Path $_ $n) } }
```

## 2. 5 分钟上手说明

1. **拉取本发布源（1 分钟）**：将 `ai-dev-hub` 克隆到本地任意目录（无需把业务仓放进本仓）。
2. **安装 Skill（30 秒）**：在 `ai-dev-hub` 根目录运行上方一条命令。
3. **验证发现（1 分钟）**：切回你自己的业务仓，启动任意客户端验证 Skill 已加载：
   - Gemini CLI：会话中输入 `/skills list`（若已开会话未刷新，执行 `/skills reload`）
   - Codex：会话中输入 `/skills` 或 `$`
   - Claude Code：会话中输入 `/` 查看已发现的 Skill（如未显示请重开会话）
4. **照常干活（2 分钟）**：在业务仓直接用自然语言接需求、做提交前自查、写需求/详设/故障报告、拆计划、查 Bug 或做 MR 只读审查，客户端会按 `description` 自动触发对应 Skill。`workflow-debug` 和 `verification-skill-builder` 例外，需要点名：Claude Code 输入 `/verification-skill-builder`，Codex 输入 `$verification-skill-builder`；Gemini CLI 官方文档未提供按名称调用的命令，直接在对话里说明要用哪个 Skill。
5. **按需补业务仓模板（30 秒）**：若业务仓还没有 `AGENTS.md` 或 MR 模板，可查阅 [业务仓模板索引](workflows/templates/README.md)（含 [单仓速查模板](workflows/templates/project-agents.md)、GitLab MR 模板与交接卡）。
6. **后续升级**：团队发布新版本时，在本仓 `git pull` 后重新执行上方一条安装命令即可覆盖更新。

### 常见排查

- **Codex 出现重复 Skill**：检查旧路径 `~/.codex/skills/` 是否留有同名目录，删除旧副本仅保留 `~/.agents/skills/`。
- **Gemini CLI 仍读到旧版规则**：在会话中执行 `/skills reload` 或重启终端。
- **Windows PowerShell 复制报错**：确认当前工作目录是 `ai-dev-hub` 根目录（含 `.agents\skills`）；直接粘贴单行命令运行，不依赖执行策略（ExecutionPolicy）。

## 3. 已发布的自包含 Skill（`.agents/skills/`，共 12 个，含 2 个架构试点 Skill）

| Skill | 触发场景 |
| --- | --- |
| `requirement-intake` | 接需求澄清提问 + 开发准入 20 项核对，输出缺项与依据 |
| `pre-commit-self-check` | 提交代码、发起 MR 或提测前逐条对照 diff 排查打回点，输出命中位置 |
| `requirement-doc-writer` | 编写或补全康尚 KF-2090 正式功能需求说明书 |
| `design-doc-writer` | 编写、补全或审查康尚健康云固定六块详细设计 |
| `fault-analysis-report-writer` | 编写 YMOP-RD-03-501 真实客户/系统故障分析报告（如需导出 DOCX，需另行安装外部 DocTool 并配置 `DOC_TOOL_CLI`） |
| `project-plan-writer` | 按团队模板拆解立项与开发阶段任务、估算工时 |
| `workspace-bug-diagnosis` | 定位复杂 Bug、失败测试、异常调用链并起草缺陷回复；要求修复时，定位清楚后直接改并跑回归 |
| `workspace-change-review` | 只读审查本地 diff / MR，排查缺陷、异常与测试质量，每条结论标 1–5 级证据等级 |
| `threat-modeling` | L3 完整安全威胁建模（信任边界、数据流与 STRIDE） |
| `workflow-debug` | 复盘 AI 工作流（需点名） |
| `architecture-design` | 重大架构设计/结构性重构的方案对比，默认先出方案；不替代正式详设或 MR 审查 |
| `verification-skill-builder` | （需点名）为独立业务仓生成或维护项目级真实验证 Skill 与功能地图；正例通过、同入口反例拒绝 |

架构试点：从一条真实需求或脱敏样例验证实际收益，重复问题优先固化成可执行防线。详见 [经验固化卡](workflows/templates/experience-enforcement-card.md) 与 [Skill 实效对照](workflows/evals/behavioral-pilot.md)。

## 4. 从 1.1.x 升级到 1.2.0（老成员必看）

- **无需再把业务仓放进 `ai-dev-hub`**：直接把业务仓放回你习惯的目录，在本仓执行第 1 节的一条安装命令后，直接在业务仓打开 AI 客户端即可。
- **不再调用 `hub-start` / `hub-check` / `.trellis`**：日常全流程对应关系见 [全流程 Skill 路由地图](WORKFLOW.md) 与 [团队使用手册](workflows/team-guide.md)。
- **清理旧镜像**：若你之前手动把旧版 `hub-*` Skill 拷进过 `~/.gemini/skills`、`~/.agents/skills`、`~/.codex/skills` 或 `~/.claude/skills`，直接删除对应 `hub-*` 目录即可。

## 5. 从 1.2.0 升级到 1.3.0（试用）

- **怎么装**：重新执行第 1 节的安装命令即可。原有 10 个 Skill 名称不变，新增 `architecture-design` 和 `verification-skill-builder`，共 12 个。
- **约束变少**：移除 `POLICY.md` 和 `AGENTS.md` 的红线章节，Skill 里重复的授权说明一并删掉。是否允许提交、推送、执行命令，由各客户端自己的权限设置决定。
- **Bug 诊断**：增加“两次没修好先查前提”“判断异常状态是否合法”“查当初为什么这么写”；用户要求修复时可以直接改。
- **变更审查**：每条结论标 1–5 级证据等级。
- **验证 Skill**：增加功能地图和应用改版后的维护流程。
- **试用后怎么判断**：拿真实任务做新旧对照，方法见 [Skill 实效对照](workflows/evals/behavioral-pilot.md)。
- **怎么退回 1.2.0**：先在 1.3.0 的目录里执行第 1 节的卸载命令（会一并移除新增的 2 个 Skill），再切到 `release/1.2.0` 分支重新安装。

## 6. 维护约定

- 仅维护 `.agents/skills/` 唯一发布源，不维护 `.claude/`、`.agent/` 或 `.trellis/` 镜像。
- 每个 `SKILL.md` ≤ 100 行，细则放同目录 `references/`，且不得存在指向本 Skill 目录以外的链接。

## 核对已安装版本与快速同步

由于安装采用静态拷贝，在 `ai-dev-hub` 执行 `git pull` 后请重新运行对应客户端的安装命令（覆盖安装不会影响你的个人 Skill）。如需确认已安装副本是否与当前仓库一致，可运行只读对比：

```bash
# 以 Codex 为例（Gemini CLI 改为 ~/.gemini/skills，Claude Code 改为 ~/.claude/skills）
diff -rq .agents/skills/pre-commit-self-check ~/.agents/skills/pre-commit-self-check
```

Windows PowerShell 一次核对全部 Skill，没有输出就是一致：

```powershell
$d = "$HOME\.agents\skills"; $s = (Resolve-Path ".agents\skills").Path; Get-ChildItem -Recurse -File $s | ForEach-Object { $r = $_.FullName.Substring($s.Length); if (-not (Test-Path "$d$r") -or (Get-FileHash $_.FullName).Hash -ne (Get-FileHash "$d$r").Hash) { "不一致：$r" } }
```

装有透明加密软件的电脑请用 PowerShell 核对：Git Bash 的 `diff` 可能读到密文，把相同的文件误报为不同。

> **团队试点建议**：首次在业务组推广时，不必一次记住全部 12 个 Skill，先全员统一两个高频动作即可挡掉大部分返工与线上缺陷——**接需求时用 `requirement-intake`**、**提 MR 前用 `pre-commit-self-check`**。
