---
name: hub-start
disable-model-invocation: true
description: "仅在跨会话或多仓复杂任务需要显式建立/恢复 .trellis/tasks/ 局部任务记录时按需调用；日常单会话研发直接按根 AGENTS.md 执行。"
---

# 开始或续接 Hub 任务

先读工作区 POLICY 和 AGENTS；按[Hub 工作流](../../../.trellis/workflow.md#开工)选目标与载体。用户描述任务即进入流程，不要求输入 slash 命令或先运行初始化。

- 首次任务先用根目录实际清单选择项目。名单不是授权；多个候选无法确定时只问目标项目。
- 用户要求继续已有工作时，按[会话记忆与经验回写](../../../.trellis/workflow.md#会话记忆与经验回写)调用只读 resume，读取返回的当前材料、快照状态和本任务会话记录，再按 next_skill 接续；新任务直接选仓开工。
- 读取所选 ref 的入口和模块索引，核对已有需求、设计、相关 OpenSpec 和项目 Skills。只读或单点小改动留在会话；复杂获准实施任务由 AI 调用 hub.py create，填写 prd.md 的范围、验收及权威来源链接。
- 需运行脚本时按[Python 与降级](../../../workflows/python-runtime.md)选择宿主已有解释器；命令存在不代表可运行。关键需求缺口按[澄清](../../../workflows/change.md#澄清)处理；项目缺规范且任务需要时按[规范提炼](../../../workflows/repository-entry.md#项目规范提炼)从真实代码取证。
- 用 task.py add-context 把本任务实际需要的规范、设计、规格正文分别加入 implement/check 清单。只列索引不足以形成检查依据。
- 用户已明确要求实施时按已有授权推进；只澄清确实影响实现的缺口，不增加统一的规划确认。

接下来按实际任务加载原有专项 Skill；改代码前接续 [hub-before-dev](../hub-before-dev/SKILL.md)。缺解释器或禁命令时保留会话载体并标明工具验证限制。
