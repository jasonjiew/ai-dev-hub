# 可选维护工具

普通开发人员从父目录打开客户端、描述项目与任务即可，不必先运行脚本。以下工具只使用 Python 标准库；项目计划的 xlsx 渲染另需已有 openpyxl，无依赖时输出 Markdown/CSV。

| 工具 | 职责 |
| --- | --- |
| workflow.py doctor | 静态发现候选项目、客户端入口、已有工具；不启动工具 |
| workflow.py validate / summary | 校验任务事实与来源引用；逐仓结果从检查派生 |
| workflow.py snapshot | 记录显式规则摘要，不证明加载或授权 |
| test_truth.py | 解析本次显式 JUnit/TRX；不执行测试、不证明覆盖完整 |
| evidence.py capture / compare / resume | 显式范围的 Git/文件摘要比对；保留历史结果，旧证据不能继续视为通过 |
| maintain.py check [--bundle] | 本地文档链接、Skill 元数据/入口、可选 DocTool 发行摘要核对 |
| maintain.py sync-clients [--write] | 预览/生成 Claude 薄入口，权威正文仍只在 .agents/skills |

调用示例（在父目录，python 换为本机已有可用解释器）：

```text
python -B .agents/tools/workflow.py doctor
python -B .agents/tools/maintain.py check
python -B -m unittest discover -s .agents/tools/tests -v
```

任务接口与续接命令见 [任务契约](../../workflows/task-contract.md)，报告参数及状态见 [测试真相](../../workflows/test-truth.md)，维护/真实任务评估见 [团队试点](../../workflows/validation-cards/team-pilot.md)。单元测试数量随版本变化，结果应链接到本次运行记录，不在工具说明里维护另一份计数。
