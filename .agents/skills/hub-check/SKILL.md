---
name: hub-check
disable-model-invocation: true
description: "仅在已建立 .trellis/tasks/ 任务目录的复杂任务中按 check.jsonl 与 hub.py verify 绑定证据快照时按需调用；只读 diff 审查使用 workspace-change-review。"
---

# 检查实现和证据

按[开发与检查](../../../.trellis/workflow.md#开发与检查)加载 check 阶段材料。有任务目录时调用 hub.py context <任务路径> --phase check；短任务在会话中重新读取同样的实际契约。

核对验收是否满足，修复是否保持原有行为契约，以及是否引入越界改动。需要专项 diff 检查时加载 [workspace-change-review](../workspace-change-review/SKILL.md)。使用项目自己的获准命令，按[测试真相](../../../workflows/test-truth.md)记录本次实际结果；缺测或跳过保持未完成状态。

复杂任务将检查保存为既有 task-facts 格式的 facts.json；逐仓关联检查及必要的不适用理由。facts.task_id 使用 task.json 的 createdAt-id，date 沿用 createdAt；实现完成按既有格式填 implementation.status=done。每个 passed 检查关联本次 execution 来源，locator 为父目录相对报告路径，sha256 使用实际报告摘要；仓库 head 填本次对应的实际 HEAD。用 hub.py verify 引用本次事实和实际受影响代码范围；带摘要的报告来源自动纳入快照，缺摘要或与实际文件不符会拒绝完成。该命令只校验一致性与输入快照，不能把未执行变成通过。

问题属于实现且在授权范围内时直接修复，再检查；需求决策有冲突时列清差异。完成后接续 [hub-finish](../hub-finish/SKILL.md)。
