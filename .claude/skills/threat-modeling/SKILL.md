---
name: threat-modeling
description: "仅在需要 L3 完整安全建模时，基于当前获准仓库的真实证据进行信任边界、数据流与 STRIDE 分析；不把 HCP 引擎或新依赖作为所有项目的前提。"
license: Apache-2.0
metadata:
  author: HCP Security Architecture Team
  version: "2.1.0"
---

# Claude 兼容入口

先遵循工作空间根目录的 [AGENTS.md](../../../AGENTS.md)。

使用本专项方法时，读取并遵循 [权威 SKILL.md](../../../.agents/skills/threat-modeling/SKILL.md)。后续相对路径均以该权威文件所在目录为基准。

本文件仅供 Claude 发现与加载入口；方法正文和参考资料只在 .agents/skills 维护。
