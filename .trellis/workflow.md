# AI Dev Hub 工作流

成员拉取或更新 main，把独立业务项目放在根目录，在 AI 客户端选择这个父目录，然后描述任务。流程由 Skills 接续；成员无需手动初始化 Trellis、创建任务或输入阶段命令。

## 开工

`hub-start` 读取 POLICY、选项目和当前工程入口；按本次目标选择专项 Skill。候选来自可选的 workflow.workspace.json，未配置则读取根目录第一层；多个候选且任务无法定位时只问目标项目。

查询、只读审查和单点小改动使用会话中的上下文清单。涉及多阶段、多个模块、跨仓或续接的获准实施任务，由 AI 在 `.trellis/tasks/<日期-名称>/` 建立任务：

- `task.json`：唯一的生命周期、项目绑定、验证事实引用。
- `prd.md`：任务目标、范围、验收和权威需求链接。已有需求或 OpenSpec 时只引用其编号，不复制正文。
- `design.md`、`implement.md`：复杂任务才建立；项目已有设计/任务清单时引用原件。
- `implement.jsonl`、`check.jsonl`：分别列出实施、检查必须读的实际文件，每行包含 file 和 reason。
- `facts.json`、`verification-receipt.json`：已发生检查及输入快照，不承担生命周期。

任务路径由当前聊天显式持有。用户明确续接时按[会话记忆与经验回写](#会话记忆与经验回写)恢复；父仓共享分支不作为多个聊天的唯一任务标识。

## 生命周期与上下文

| task.json.status | 本轮工作 | 接续 Skill |
| --- | --- | --- |
| planning | 调查、完善验收、收集权威材料 | hub-start |
| in_progress | 加载 implement.jsonl 和任务产物后实施 | hub-before-dev |
| dev_done | 加载 check.jsonl，重新对照需求、设计和规格检查 | hub-check |
| completed | 当前证据完整后交付；归档仍须用户要求 | hub-finish |

命令由 AI 按需执行，解释器按 [Python 与降级](../workflows/python-runtime.md)选择宿主已有可用 Python：

```text
python -B .trellis/scripts/hub.py workspace
python -B .trellis/scripts/hub.py create --project <项目> --title <目标> --description <范围和验收> --slug <英文任务名>
python -B .trellis/scripts/task.py add-context <任务路径> implement <文件相对路径> <用途>
python -B .trellis/scripts/task.py add-context <任务路径> check <文件相对路径> <用途>
python -B .trellis/scripts/hub.py context <任务路径> --phase implement
python -B .trellis/scripts/hub.py transition <任务路径> --to in_progress
python -B .trellis/scripts/hub.py transition <任务路径> --to dev_done
python -B .trellis/scripts/hub.py context <任务路径> --phase check
```

context 返回材料正文、路径和摘要。拒绝越界、凭据、二进制、空清单和过大的上下文；不把返回索引、静默截断或文件存在当成已经读到契约。缺 Python 或用户禁命令时，在会话中按清单读取实际文件，说明自动加载与工具校验 not-run，不要求成员安装工具。

## 开发与检查

`hub-before-dev` 在已有授权范围直接实施。用户已明确要求按设计开发时沿用决定，不增加一轮通用规划批准。改代码前确认实际分支、调用方契约、项目技术栈和适用规范；更新两份清单，使检查阶段能读到同一行为契约。

`hub-check` 重新读需求、设计、适用规范和真实 diff。按项目现有命令运行获准的构建与测试；按[测试真相](../workflows/test-truth.md)记录运行数、失败、跳过、当前版本和报告。跨仓逐仓检查，不以一仓通过补齐另一仓缺测。

使用 [task-facts 既有格式](../workflows/templates/task-facts.json)保存 facts.json，task_id 为 task.json 的 createdAt-id，date 沿用 createdAt，implementation.status 使用 done 表示实现完成；只记录来源、检查、交付和待办。它的 delivery 是验证结果，task.json.status 是流程位置。每仓 static_checks/runtime_checks 必须有证据或明确的不适用理由；不重复维护另一份生命周期。

```text
python -B .trellis/scripts/hub.py verify <任务路径> --facts <任务路径>/facts.json --path <项目/实际受影响范围> --path <本次报告>
python -B .trellis/scripts/hub.py transition <任务路径> --to completed
python -B .trellis/scripts/hub.py state <任务路径>
```

每个 passed 检查须关联本次 execution 来源及真实报告摘要；locator 使用父目录相对路径。verify 自动绑定这些文件并核对摘要和实际 Git HEAD，保存代码、规范、任务产物与报告快照；它不运行测试，也不能证明人工批准。明确没有 Git 元数据时可仅核对显式文件摘要，不声称分支或提交已核实。项目存在 .git 目录或 worktree 文件而版本核对未执行时，保留 dev_done 和验证缺口；文件摘要不能替代仓库版本绑定，不能手工构造 receipt 绕过 verify。源文件、HEAD、索引、清单或报告变化后，旧证据失效。重新实施用 transition --to in_progress，重新检查并验证后再完成。缺测、失败、开放待办或旧证据保留 dev_done，并如实交付已完成与未完成项。

## OpenSpec 与专项方法

项目已采用 OpenSpec 时，查询/审查读取相关规格，新增能力或行为、协议兼容变化按[OpenSpec 流程](../workflows/change.md#openspec)衔接其官方能力。把实际 delta spec、design、tasks 加入相应清单。缺客户端原生入口时直接读取已有变更，在当前授权范围维护产物，CLI 校验缺失记 not-run；不因缺少 slash 命令漏读既有规格。

公司需求、详设、项目计划、故障报告、问题排查和安全建模继续用团队专项 Skills。项目 Skills 从目标仓真实索引或明确路径加载；从父目录启动不假定宿主会递归发现全部子仓 Skills。

## 会话记忆与经验回写

### 恢复已有任务

仅在用户要求继续已有工作时调用 resume。先确定本轮项目范围；已有显式任务路径优先，没有路径时按当前成员和完全匹配的项目集合查找活跃任务。唯一候选可恢复，多个候选只澄清任务，零候选说明没有可匹配记录。新任务沿开工流程执行。

```text
python -B .trellis/scripts/hub.py resume --project <项目> [--task <显式任务路径>]
```

resume 只读，不初始化、不写 journal，也不设置全局 current-task。返回实际任务产物和阶段规范，并重新核对验证快照；有记录时只返回本任务引用的 journal 段落。记录缺失、损坏或不属于本任务时保留原件，从当前任务产物人工恢复；多个聊天的日志不互相替代。completed 的快照过期时返回 hub-check，先重新进入 in_progress，再重新检查和验证。

会话笔记只作背景，授权仍来自当前用户，生命周期仍在 task.json，验证仍以当前事实和快照为准。禁命令或缺解释器时按同样范围直接读当前材料并说明工具验证限制；只读请求保持零写入。

### 记录本轮与沉淀知识

复杂获准实施任务在交付或中断前，由 AI 调用 record 写入 `.trellis/workspace/<成员>/journal-N.md` 和个人索引。首次记录自动准备本地成员目录，沿用既有身份；成员无需手动初始化。记录包含进展、实际验证结果、未完成项和下一步，task.json 仅保存该段记录的引用。使用上游 journal 的轮转与重试机制，同一成员写入串行化；锁冲突时等待正在运行的记录结束，不覆盖其他写入。

```text
python -B .trellis/scripts/hub.py record <任务路径> --summary <进展、验证限制与经验判断> --next-action <下一步>
```

收尾先判断是否产生新的项目约定、可复用模式、踩坑或技术决定。按[职责归属](../workflows/architecture.md)更新本次授权范围内已有的规范正文，并在记录中引用位置；没有新增知识时说明理由。需业务决策或范围外修改的内容记录为待办。规范变更后重新加载检查材料，运行受影响检查并刷新快照，再推进 completed。只读任务的建议留在会话，查询和单点小任务不强制创建 journal 或新文档。

记录不会改变生命周期、提升测试状态、归档任务或提交 Git。个人 journal 保留在本地；团队长期知识进入已有权威规范，随团队正常评审流程共享。

## 收尾与边界

`hub-finish` 根据当前状态与实际证据交付；短任务在会话中执行同样的检查。Git 提交、推送、分支、MR、部署、OpenSpec 归档仍遵循 POLICY 和本次用户授权。记录会话或完成任务均不自动提交 Git。

客户端通过仓库内 Skills 发现和 AGENTS 入口接续主会话；没有安装 Hook 或宿主强制门禁。结构检查通过不能证明所有客户端自然语言触发、业务构建或提效已验收。验收方式见[团队试点](../workflows/validation-cards/team-pilot.md)。
