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

# 3. 在发布源根目录对比源目录与已安装副本的差异
diff -rq .agents/skills/pre-commit-self-check ~/.agents/skills/pre-commit-self-check
```

## 3. 更新与卸载排查

- 若安装时生成了清单，先核对客户端、记录版本、相对文件名和摘要。检查文件缺失、内容变化、额外文件和链接。
- 拉取源码后还须同步本地副本并重开会话。安装版本与实际调用分别验证。
- 按安装记录判断归属。手动安装、个人改动及来源不明的同名目录单列为冲突。先核对备份和恢复位置，再给出对应客户端的建议。只读排查期间不执行覆盖或删除。
