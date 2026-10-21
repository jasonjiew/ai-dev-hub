# 可选维护工具

日常打开工作空间后直接提任务，无需先运行本目录。

- workflow.py doctor：只读发现根目录工程、入口文件和已有文档工具环境，不安装或启动外部工具。
- workflow.py validate / summary：按 workflows/task-contract.md 校验已有的任务事实。
- tests/：上述行为的合成单元测试，供框架维护使用。

从工作空间根目录调用 python -B .agents/tools/workflow.py <子命令>。
