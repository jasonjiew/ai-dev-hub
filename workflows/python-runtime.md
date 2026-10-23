# Python 运行与缺工具降级

本页供 AI 需要调用随仓工具时加载；成员仍只需打开父目录并描述任务。

## 选择已有解释器

1. 宿主提供依赖发现工具时，优先取得该宿主已附带的 Python 绝对路径，例如 Codex 的 `load_workspace_dependencies`。其他客户端使用它们实际提供的运行环境；不假定机器装有 Codex。
2. 否则检查当前 Shell 可见的 `python`、`python3`，通过实际执行确认可用。随仓工具使用 Python 3.10+ 和标准库；不要把命令存在或 Windows Store 占位入口当作解释器可用。
3. Windows 可由 AI 调用 `.agents/tools/run-python.ps1`，指定已发现的解释器，或让它探测 PATH 上的现有解释器。脚本跳过 WindowsApps 占位入口，不扫描磁盘、不安装依赖、不修改 PATH。解释器探测失败后不会执行任务参数。

```powershell
# 由 AI 将占位符替换为宿主实际返回的路径，支持目录中的空格。
& ./.agents/tools/run-python.ps1 -Interpreter '<已有 Python 绝对路径>' -B .trellis/scripts/hub.py workspace
```

不带参数时返回解释器探测 JSON。没有可用解释器返回 `status=blocked`、退出码 3；运行工具时透传其输出和退出码。显式路径失败时报告该路径的问题，由 AI 选择其他已发现的解释器，不静默换成另一份环境。

## 没有 Python 或用户禁止命令

直接读取当前任务的 PRD、设计、实施计划和对应阶段 JSONL 中的实际文件；按同一项目边界人工检查上下文。续接时核对当前 `task.json` 和本任务 journal 引用；缺少记录就从当前材料恢复，不能借用其他任务笔记。

在会话中记录目标、已读材料、当前改动、实际验证和下一步。没有执行的工具检查记 `not-run`；实际探测已证实缺解释器时，自动脚本能力记 `blocked`。不伪造 receipt 或把任务推进为已验证完成。查询、设计分析和已授权编辑可继续；需要脚本才可证明的结果保留缺口。

解释器恢复后重新读当前材料，再执行相关校验与状态操作。安装工具或修改客户端配置沿用 [POLICY](../POLICY.md)，不是基础使用的前置步骤。
