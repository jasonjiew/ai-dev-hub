---
name: hub-before-dev
description: 在 AI Dev Hub 中即将实施功能、修复或重构时，加载当前任务的需求、设计、项目规范与实施上下文；简单单点修改保留会话载体。
---

# 实施前加载上下文

沿用当前聊天已确定的目标项目和授权。先读[Hub 生命周期](../../../.trellis/workflow.md#生命周期与上下文)，已有用户决定直接使用。

有任务目录时运行 hub.py context <任务路径> --phase implement，读取返回的实际材料后 transition --to in_progress。清单中应有本次权威行为契约；大型变更还需设计与可执行计划。材料与需求冲突时指出具体冲突，先完成不受影响的工作。

会话载体也要读到对应的真实需求/规格和调用方；按 [WORKFLOW 改代码](../../../WORKFLOW.md#改代码)实施，按工程声明加载适用栈规则。只读请求不进入本阶段。

代码改完后接续 [hub-check](../hub-check/SKILL.md)。有任务目录时先 transition --to dev_done；修正检查发现的问题后重新加载实施上下文，并刷新证据。
