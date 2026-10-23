# Trellis 来源与适配

上游：[mindfold-ai/Trellis](https://github.com/mindfold-ai/Trellis)，固定提交 [f089cb3286071199e84118dee86b6d76aab032f1](https://github.com/mindfold-ai/Trellis/tree/f089cb3286071199e84118dee86b6d76aab032f1)。

来源范围为上游 `packages/cli/src/templates/trellis/scripts/task.py`、`add_session.py` 及其必需的 `common/` 依赖闭包。保留上游任务目录、task.json、prd.md、implement.jsonl、check.jsonl 和生命周期。未引入 CLI 安装器、Hook 安装、自动更新、代理调度或业务仓初始化。

许可原文见 [LICENSE](LICENSE)。本目录脚本及与上游组合的适配器按 AGPL-3.0 提供源码；分发时保留本页、许可和源文件。独立业务仓仍由各项目管理。本地差异以实际 diff 和下列清单追溯，不把上游名称当作本地版本验证结果。

## 本地改动（2026-10-23）

- `scripts/common/git.py`：Git 显式使用 -C；只读探测关闭可选锁及交互。
- `scripts/common/io.py`：原子写临时文件保留目标后缀，兼容本机受控文件对 .tmp → .json 重命名的限制；保留同目录原子替换，不改保护配置。
- `scripts/common/task_utils.py`：禁用从配置执行任务 Hook；团队接入采用 Skills。
- `scripts/task.py`：archive 默认且始终不自动提交。
- `scripts/add_session.py`：复用 journal、索引、轮转和幂等记录；关闭自动暂存/提交，不推断其他聊天的任务或父仓分支，日志使用中性状态，不把缺测标成通过。
- `scripts/common/developer.py`：准备本地 journal 时保留已有成员身份文件。
- `scripts/hub.py`：新增父工作区适配。复用现有项目选择、事实校验和证据摘要；绑定显式业务项目与任务路径，按阶段返回实际上下文，检查证据后推进状态；新增只读 resume 和任务绑定的 record，记录时自动准备本地 journal，使用段落摘要防止串用或沿用被修改的会话笔记。
- `workflow.md`、`spec/index.md`、`config.yaml` 和 Hub Skills：按父目录分发模式重新编写；公司规范、业务规格及技术栈内容继续引用原有权威位置。

原始文件与随包文件的摘要见 [upstream-manifest.json](upstream-manifest.json)。更新时固定新提交、核对来源与本地差异，再运行回归；普通成员不执行上游初始化或升级命令。
