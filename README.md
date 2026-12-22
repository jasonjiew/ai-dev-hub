# AI Dev Hub (v1.2.0)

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

## 2. 5 分钟上手说明

1. **拉取本发布源（1 分钟）**：将 `ai-dev-hub` 克隆到本地任意目录（无需把业务仓放进本仓）。
2. **安装 Skill（30 秒）**：在 `ai-dev-hub` 根目录运行上方一条命令。
3. **验证发现（1 分钟）**：切回你自己的业务仓，启动任意客户端验证 Skill 已加载：
   - Gemini CLI：会话中输入 `/skills list`
   - Codex：会话中输入 `/skills` 或 `$`
   - Claude Code：会话中输入 `/` 查看已发现的 Skill
4. **照常干活（2 分钟）**：在业务仓直接用自然语言接需求、做提交前自查、写需求/详设/故障报告、拆计划、查 Bug 或做 MR 只读审查，客户端会按 `description` 自动触发对应 Skill。
5. **按需补业务仓 `AGENTS.md`（30 秒）**：若业务仓还没有 `AGENTS.md`，可参考 [单仓速查模板](workflows/templates/project-agents.md) 写 20 行以内的构建命令、单测命令与安全护栏。
6. **后续升级**：团队发布新版本时，在本仓 `git pull` 后重新执行上方一条安装命令即可覆盖更新。

## 3. 已发布的自包含 Skill（`.agents/skills/`，共 10 个）

| Skill | 触发场景 |
| --- | --- |
| `requirement-intake` | 接需求澄清提问 + 开发准入 20 项核对，输出缺项与依据 |
| `pre-commit-self-check` | 提交代码、发起 MR 或提测前逐条对照 diff 排查打回点，输出命中位置 |
| `requirement-doc-writer` | 编写或补全康尚 KF-2090 正式功能需求说明书 |
| `design-doc-writer` | 编写、补全或审查康尚健康云固定六块详细设计 |
| `fault-analysis-report-writer` | 编写 YMOP-RD-03-501 真实客户/系统故障分析报告（如需导出 DOCX，需另行安装外部 DocTool 并配置 `DOC_TOOL_CLI`） |
| `project-plan-writer` | 按团队模板拆解立项与开发阶段任务、估算工时 |
| `workspace-bug-diagnosis` | 定位复杂 Bug、失败测试、异常调用链并起草缺陷回复 |
| `workspace-change-review` | 只读审查本地 diff / MR，排查缺陷、异常与测试质量 |
| `threat-modeling` | L3 完整安全威胁建模（信任边界、数据流与 STRIDE） |
| `workflow-debug` | 仅在用户显式要求复盘 AI 工作流时触发 |

## 4. 维护约定

- 仅维护 `.agents/skills/` 唯一发布源，不维护 `.claude/`、`.agent/` 或 `.trellis/` 镜像。
- 每个 `SKILL.md` ≤ 100 行，细则放同目录 `references/`，且不得存在指向本 Skill 目录以外的链接。
- 严禁将客户名、患者数据、内网地址、密钥或未确认的经验写入发布内容。
