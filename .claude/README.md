# Claude 兼容入口

根目录 CLAUDE.md 导入 AGENTS.md；skills/ 中的普通目录提供 Claude Skill 发现入口，路由到唯一的 .agents/skills 权威方法。无需软链接、安装脚本或系统权限修改。

入口保留权威 Skill 的完整元数据，包括 workflow-debug 的 disable-model-invocation。维护元数据后同步对应入口；可选的 .agents/tools/workflow.py doctor 会检查一致性和路由。

Claude 项目内 Skill 目录格式参见 [官方说明](https://code.claude.com/docs/en/skills)。
