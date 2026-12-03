---
trigger: always_on
---

本工作区是 AI Dev Hub v2.0 父目录。开始任务先读取根目录 AGENTS.md，日常开发、查询与小改直接按 AGENTS.md 执行，优先运行 `python -B .agents/tools/detect.py --project <项目>` 探测技术栈与命令；仅在命中专项场景时加载 `.agent/skills` 中的对应 Skill。业务项目放在根目录，各自保留 Git；规则正文只在根目录和 `.agents/skills` 维护。
