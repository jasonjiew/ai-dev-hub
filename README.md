# AI Dev Hub v1.3.0-beta

让 Codex、Claude Code 或 Gemini CLI 按团队规范接需求、查 Bug、审代码、写文档。安装一次，各业务仓都能用。

## 快速接入

**第一步，在本仓安装。** 克隆或下载解压 `ai-dev-hub`，用你的 AI 客户端打开该目录，发送下面这句话。

```text
请按 README 用随仓安装工具给当前客户端安装 Skill，核对结果并列出冲突。
```

**第二步，回业务仓试用。** 在平时写代码的项目里新开一个会话，试着发一句。

```text
用 requirement-intake 梳理“订单列表支持导出 Excel”这个需求，列出要向产品确认的问题。
```

看到 `requirement-intake` 被调用后，就可以换成自己的任务了。无需移动业务仓或修改项目配置。

## 安装目录与检查

<details>
<summary>安装工具、旧版替换和客户端目录</summary>

在本仓根目录使用 Python 3.10+。只选当前客户端，无法判断时先确认。以 Codex 为例，Claude Code 和 Gemini CLI 分别将 `codex` 换成 `claude` 和 `gemini`。

```bash
python -B .agents/tools/install_skills.py install codex
python -B .agents/tools/install_skills.py check codex
```

已由工具安装且没有本地改动的副本会直接更新。**以前手动复制的 Beta 版**或本地改过的同名目录会提示冲突。确认要替换当前客户端的全部同名副本时，使用以下命令，工具会先备份旧目录。

```bash
python -B .agents/tools/install_skills.py install codex --replace
```

仅需同时管理三个客户端时才用 `all`，此模式不接受 `--replace`。安装清单和备份按客户端保存在 `~/.ai-dev-hub/<客户端>/`。没有可用的 Python 时可手动复制本仓 `.agents/skills/` 下的文件夹，手动副本不会自动纳入管理。

| 客户端 | 用户级安装目录 | 在新会话里查看已安装的 Skill |
| --- | --- | --- |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `~/.agents/skills/` | 输入 `/skills` 或 `$` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | 输入 `/` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `~/.gemini/skills/` | 输入 `/skills list` |

</details>

## 日常使用

平时在业务仓里直接描述任务即可。如果没有自动触发，在消息里加上对应的 Skill 名称。

| 你要做的事 | 可以这样说 | 用到的 Skill |
| --- | --- | --- |
| 接需求 | “刚接到一个导出报表的需求，先列澄清问题，再核对开发准入 20 项” | `requirement-intake` |
| 写需求说明书 | “按 KF-2090 把这几条已确认的要点写成正式需求” | `requirement-doc-writer` |
| 写详细设计 | “按康尚健康云六块结构补全这个模块的详设” | `design-doc-writer` |
| 比较架构方案 | “重新划分这几个模块的职责，比较两种方案” | `architecture-design` |
| 排计划、估工时 | “根据这份 PRD 拆开发任务并估工时” | `project-plan-writer` |
| 完整安全建模 | “新增跨租户登录，做一份 L3 STRIDE 威胁建模” | `threat-modeling` |
| 查 Bug、修复、查性能 | “订单导出越来越慢，帮我定位、修复并验证效果” | `workspace-bug-diagnosis` |
| 提交前自查 | “准备提交了，按打回清单扫一下当前 diff” | `pre-commit-self-check` |
| 审 MR | “只读审查这个 MR，标出证据等级” | `workspace-change-review` |
| 写客户故障报告 | “按 YMOP-RD-03-501 写这次现场故障的分析报告” | `fault-analysis-report-writer` |
| 建项目验证 | “给这个项目建验证入口，改版时检查表格有没有错位” | `verification-skill-builder`（点名） |
| 复盘 AI 执行过程 | “对比这两轮记录，看看用了 Skill 后少漏了哪些问题” | `workflow-debug`（点名） |

故障报告要导出 DOCX 时，需另装外部 DocTool 并配置 `DOC_TOOL_CLI`。

### 需要点名的两个 Skill

`verification-skill-builder` 和 `workflow-debug` 不会自动触发：

- **Claude Code**：`/verification-skill-builder 给这个项目建验证入口`
- **Codex**：`$verification-skill-builder 给这个项目建验证入口`
- **Gemini CLI**：官方文档没有按名称调用的命令，在对话里说明要用哪个 Skill。

<details>
<summary>审 MR 的证据等级</summary>

| 等级 | 含义 |
| --- | --- |
| 1 | 只是判断，列入“待验证”，不当作问题上报 |
| 2 | 指到了具体的 `文件:行` 或依赖库源码 |
| 3 | 逐步推演过，能说明坏情况会不会发生 |
| 4 | 用脚本或测试跑过真实代码 |
| 5 | 在运行中的应用里复现 |

</details>

## 更新与卸载

更新时在本仓 `git pull`（下载版重新解压），再按[快速接入](#快速接入)安装并新开会话。检查和卸载都按客户端区分。以下以 Codex 为例，按需选一条。

| 操作 | 在本仓根目录执行 |
| --- | --- |
| 检查已安装的文件 | `python -B .agents/tools/install_skills.py check codex` |
| 卸载未改动的受管副本 | `python -B .agents/tools/install_skills.py uninstall codex` |

卸载会把受管副本移到备份区。来源不明或内容改过的文件夹保留原位。需要恢复时，从命令输出的备份位置将对应目录复制回[原安装位置](#安装目录与检查)。

### 退回 1.2.0

先用当前工具卸载对应客户端的受管副本，核对并备份本地修改。切到 `release/1.2.0` 分支，只将该版本的 Skill 复制到原客户端。

### 从 1.1.x 升级

- 业务仓不用再放进 `ai-dev-hub`，放回你习惯的目录即可。
- `hub-start`、`hub-check` 和 `.trellis` 已停用。旧版手动复制的 `hub-*` 目录没有安装清单，先核对来源并备份个人修改，再移除确认属于旧版的副本。

## 常见问题

- **看不到新 Skill**：重开会话；Gemini CLI 也可以执行 `/skills reload`。
- **没有自动触发**：先看是不是[需要点名的两个 Skill](#需要点名的两个-skill)；其他的在话里直接写上 Skill 名称再试。
- **Codex 里出现重复 Skill**：核对 `~/.codex/skills/` 和 `~/.agents/skills/`，确认旧副本来源并备份个人修改后再移除。
- **Python 无法启动**时可用本机已验证可用的 Python 3.10+ 绝对路径运行，详见[运行说明](workflows/python-runtime.md)。

## 版本与维护

`v1.3.0-beta` 为试用版。安装文件核对和客户端实际触发分别验证，真实任务效果仍待试用。详见[更新记录](CHANGELOG.md)和[试用对照方法](workflows/evals/behavioral-pilot.md)。

| 文档 | 内容 |
| --- | --- |
| [全流程 Skill 地图](WORKFLOW.md) | 各研发阶段用哪个 Skill，相近 Skill 怎么分工 |
| [团队使用手册](workflows/team-guide.md) | 日常使用说明 |
| [业务仓模板](workflows/templates/README.md) | `AGENTS.md`、GitLab MR、上线检查、交接卡等模板 |
| [贡献指南](CONTRIBUTING.md) | 怎么新增经验或修改 Skill |
| [发布工具说明](.agents/tools/README.md) | 安装清单、备份位置、校验与测试 |
| [pstack 对照工作卡](workflows/evals/pstack-adoption.md) | 已吸纳的六项方法、验证记录和待确认的候选项 |

共享 Skill 只在 `.agents/skills/` 维护，不建 `.claude/`、`.agent/` 或 `.trellis/` 镜像。每个 `SKILL.md` 不超过 100 行，链接不能指向自身目录以外。改完运行 `python -B .agents/tools/eval_skills.py` 检查。
