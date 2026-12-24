# 团队群推广与 2 周试点通知模板（可直接复制发送）

大家好，我们把团队研发经验沉淀成了统一的用户级 Skill 经验包 **`ai-dev-hub v1.2.0`**（支持 Gemini CLI、Codex、Claude Code 三端共用，不改大家现有 IDE 和业务仓结构）。

## 1. 5 分钟装包步骤
1. 拉取 `ai-dev-hub` 仓库并切到 `release/1.2.0`（或 `main` 发布分支）。
2. 按根目录 `README.md` 中的**一条命令**安装到你使用的 AI 客户端用户级目录：
   - Gemini CLI：`~/.gemini/skills/`
   - Codex：`~/.agents/skills/`
   - Claude Code：`~/.claude/skills/`
3. 覆盖安装不会删除你自建的个人 Skill；后续 `git pull` 后再跑一次安装命令并新开会话即可更新。

## 2. 首期 2 周试点只抓 2 个高频动作（不增加负担）
1. **接需求开工前**，在业务仓对 AI 说：「用 `requirement-intake` 帮我梳理这份需求的澄清问题和开发准入 20 项，列出缺项和依据」。
2. **提交 MR 前**，在业务仓对 AI 说：「用 `pre-commit-self-check` 对照 `git diff` 逐条做提交前自查，按 P0/P1 输出命中位置和最小修复建议」。

## 3. 持续沉淀（C-18 闭环）
- 试点期间，任何在 MR 评审或线上复盘中**出现 ≥ 2 次**的新踩坑点，请用「一句话检查点 + 脱敏反例」发到群里或提 Issue；统一评审确认后合入下一版经验包，全员同步升级。
