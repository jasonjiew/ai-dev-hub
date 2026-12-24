# 三端 Skill 安装、未触发与安全卸载速查（只读排查）

当用户排查「装了 Skill 却未触发」「`git pull` 后仍是旧版」或「卸载会不会误删个人 Skill」时，按以下清单逐项只读核对，不擅自修改或删除任何目录。

## 1. 三端用户级目录对照

| AI 客户端 | 官方用户级 Skill 目录 | 常见错配 |
| --- | --- | --- |
| Gemini CLI | `~/.gemini/skills/` | 装到 `~/.agents/skills/` 后在 Gemini CLI 中不生效 |
| OpenAI Codex | `~/.agents/skills/` | 装到 `~/.gemini/skills/` 后在 Codex 中不生效 |
| Claude Code | `~/.claude/skills/` | 装到其他端目录或在旧会话未重开时未刷新 |

## 2. 只读核查命令（Linux / macOS）

```bash
# 1. 核对三端目录与目标 Skill 是否存在
ls -la ~/.gemini/skills/ ~/.agents/skills/ ~/.claude/skills/ 2>/dev/null || true

# 2. 判断是独立拷贝目录还是软链接（静态拷贝在 git pull 后不会自动更新）
stat ~/.agents/skills/pre-commit-self-check 2>/dev/null || true

# 3. 对比 ai-dev-hub 源目录与已安装副本的差异
diff -rq <ai-dev-hub>/.agents/skills/pre-commit-self-check ~/.agents/skills/pre-commit-self-check
```

## 3. 安全更新与卸载红线

- **静态拷贝必须重跑安装**：在 `ai-dev-hub` 执行 `git pull` 只更新源码仓，必须重新执行对应客户端的覆盖拷贝命令，并**新开客户端会话**验证。
- **严禁整目录 `rm -rf` 用户 Skill 目录**：清空 `~/.claude/skills/` 或 `~/.agents/skills/` 会永久误删同事自建的个人 Skill。
- **按白名单精准卸载**：仅按 `ai-dev-hub/.agents/skills/` 下的 10 个目录名逐个移除，保留其他个人目录；动手前先 `ls -ld` 预览并检查是否为软链接（`readlink -f`）。
