# 随仓工具

普通成员拉取 main，把项目放在根目录，AI 打开父目录后描述任务。Skills 负责选流程和按阶段调用脚本；成员无需初始化或手动维护任务状态。

## 当前主入口

- [任务与 Hub 适配器](../../.trellis/workflow.md)：task.py 管理任务与清单；hub.py 绑定业务仓、加载阶段材料、衔接验证；resume 只读恢复当前任务，record 记录本轮与下一步。
- run-python.ps1：Windows 可选的已有解释器选择入口，支持宿主提供的绝对路径，失败时返回会话降级信息，见 [Python 与降级](../../workflows/python-runtime.md)。
- workflow.py doctor / snapshot：项目和工具静态发现、规则摘要。validate / summary 继续处理 task-facts 证据格式，不管理生命周期。
- test_truth.py：解析本次显式 JUnit/TRX；不运行测试。
- evidence.py：显式代码/文件范围的输入快照与比对，供旧任务和新适配器共同使用。
- maintain.py check [--bundle]：文档、Skills、两类兼容入口和随包来源一致性。
- maintain.py sync-clients [--write]：预览/生成 Claude 与 Antigravity 的薄入口，正文只在 .agents/skills。

## 维护验证

```text
python -B .trellis/scripts/hub.py workspace
python -B .agents/tools/maintain.py sync-clients
python -B .agents/tools/maintain.py check
python -B -m unittest discover -s .agents/tools/tests -v
```

仅使用 Python 标准库。项目计划的 xlsx 渲染另需已有 openpyxl。使用本机已可用解释器；缺工具时明确记录限制，不强制普通成员安装或修改全局配置。

任务、事实与来源衔接见[任务契约](../../workflows/task-contract.md)，真实客户端与业务验收见[团队试点](../../workflows/validation-cards/team-pilot.md)。静态通过不代表客户端发现、实际测试或人工验收已通过。
