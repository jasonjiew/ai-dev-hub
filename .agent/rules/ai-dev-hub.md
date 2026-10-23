---
trigger: always_on
---

本工作区是 AI Dev Hub 父目录。开始任务先读取根目录 AGENTS.md 和 POLICY.md，根据任务自动加载 .agent/skills 中的适用 Skill；开工由 hub-start 接续，实施、检查和交付由对应 Hub Skills 接续。业务项目放在根目录，各自保留 Git；不要求用户手动初始化或输入阶段命令。规则正文只在根目录和 .agents/skills 维护。
