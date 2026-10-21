---
name: workflow-debug
disable-model-invocation: true
description: "用户主动要求流程debug、复盘 AI 工作流/工具流或检查执行效率时，基于当前会话可见记录还原实际节点、工具链与中途变化，分开核对执行情况、产物与阶段出口；只读，不重做业务分析，不补跑操作。"
---

# Claude 兼容入口

先遵循工作空间根目录的 [AGENTS.md](../../../AGENTS.md)。

使用本专项方法时，读取并遵循 [权威 SKILL.md](../../../.agents/skills/workflow-debug/SKILL.md)。后续相对路径均以该权威文件所在目录为基准。

本文件仅供 Claude 发现与加载入口；方法正文和参考资料只在 .agents/skills 维护。
