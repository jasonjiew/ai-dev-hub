---
name: hub-finish
disable-model-invocation: true
description: "仅在已建立 .trellis/tasks/ 任务目录的复杂任务交付或跨会话交接时核对 hub.py state 并写本地 journal；不自动操作 Git。"
---

# 交付与续接

按[收尾与边界](../../../.trellis/workflow.md#收尾与边界)核对实际 diff、验证结果和任务范围；按[会话记忆与经验回写](../../../.trellis/workflow.md#会话记忆与经验回写)判断本轮知识是否应进入已有规范，完成或说明该项后再收尾。

有任务目录时先运行 hub.py state。当前事实完整、逐仓检查齐全且快照仍 current，才 transition --to completed；缺测、失败或阻碍保留 dev_done。任务完成不代表部署、客户恢复或人员批准。

复杂获准实施任务在交付或中断前调用 hub.py record <任务路径> --summary <进展、实际验证与经验判断> --next-action <下一步与缺口>，读取成功回执后附任务路径交付。记录失败保留任务与证据并说明原因；短任务使用会话记录。交付只说明重要行为、验证结果和未完成项。

归档、提交、推送、MR、部署按 POLICY 和本次指令处理；不因收尾或记录日志自动提交。
