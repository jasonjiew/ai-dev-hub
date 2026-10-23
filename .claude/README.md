# Claude 兼容入口

根目录 CLAUDE.md 导入 AGENTS.md。skills/ 由 maintain.py 从 .agents/skills 生成，保留 frontmatter 与权威正文链接。开工由 hub-start 接续；实施、检查和交付读取对应 Hub Skill。

团队正文只维护在 .agents/skills；同一同步命令也生成 .agent/skills 的 Antigravity 入口。没有新增 Hook、符号链接、全局配置或客户端安装步骤。

维护后运行 sync-clients 和 check，并在实际客户端验证自然语言触发。文件和元数据一致只能证明静态接入。

项目级 Skills 参见 [Claude 官方说明](https://code.claude.com/docs/en/skills)。
