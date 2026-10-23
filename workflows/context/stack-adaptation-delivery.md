# 父工作区栈适配交付（2026-10-21）

> 历史计划/交付快照，仅用于追溯；不作为当前执行指令或验证结果。现行职责见 [架构约定](../architecture.md)。

## 状态

- 实施：下列规则、入口和解析器已写入父工作区。
- 静态校验（链接/锚点）、父工作区合成测试与既有工作流回归：2026-10-21 本轮已运行，结果见执行报告；业务构建、真机、环境探测、模型评估：全部 `not-run`。只读查阅不等于验证通过。
- 部署/客户恢复：`not-applicable`，本轮没有这些目标。
- 未修改业务仓、原始报告、POLICY、Git分支/提交/远程、机器配置或客户端配置；未触发CI/Jenkins、安装依赖或读取凭据。外部仅读取用户点名的两份报告，以及实施Skill增量所需的系统skill-creator指引。
- 没有新增Skill；原8个保留，Bug/审查2个入口内容增量修改，Claude兼容元数据不变；按用户决定不对需求/设计Skill增加版本门禁。
- `workflows/change.md` 的原有修改未在本轮改动；AGENTS/README/CHANGELOG的既有OpenSpec接入修改保留，只叠加本轮相关内容。`codegraph: not used`（父框架没有索引，本轮未读取业务源码）。

## 改动文件清单

| 文件 | 增量与依据 |
| --- | --- |
| `AGENTS.md` | 进仓ref/入口顺序、本期六份栈路由及维护扩展入口；[S01/S05](stack-survey-evidence.md) |
| `WORKFLOW.md` | 链接编码/地区保护、测试真相、遗留前提；S02/S03/S04/S06 |
| `workflows/repository-entry.md` | ref/旧文档/编码/受控副本/地区/遗留环境操作标准；S01–S06/S08/S11 |
| `workflows/test-truth.md` | 实际计数、报告时效与范围、Maven跳过/忽略失败、解析器限制；S02 |
| `workflows/investigation.md` | 构建排查接入进仓、测试真相与环境阻塞；S02/S06 |
| `workflows/task-contract.md` | 测试命令卡关联真实报告、非敏感配置与聚合模块边界；S02 |
| `workflows/stacks/java-cloud.md` | 本期Java8微服务母版；Java17/512hcp范围外，保留不误套Java8的识别边界；S02/S05/S11 |
| `workflows/stacks/java-legacy.md` | WAR地区、Boot2/Dubbo小仓、非聚合变体；S06 |
| `workflows/stacks/web.md` | Vue3/Vue2/uni-app/静态分支，本期采用npm命令入口，不迁移锁文件；S02/S09 |
| `workflows/stacks/android.md` | 新旧工具链、flavor/生成物/Git计数与设备前提；S05/S10 |
| `workflows/stacks/dotnet-desktop.md` | 分层构建/受控文件/Verify、WPF及.NET2差异；S04/S07/S12 |
| `workflows/stacks/ios.md` | ObjC/CocoaPods、部署目标冲突与macOS/真机边界；S10 |
| `.agents/tools/test_truth.py` | 标准库只读JUnit/TRX报告解析及版本化输出，输入错误不伪装0用例；不执行测试、不读业务配置；S02 |
| `.agents/tools/tests/test_test_truth.py` | 假绿、旧报告、重复汇总、坏输入、越界、TRX失败等合成行为用例（含模块区分、目标范围、零用例）；2026-10-21 本轮运行64项全部通过 |
| `.agents/tools/README.md` | 可选解析器入口及未验证声明，基础工作流不要求Python |
| `.agents/skills/workspace-bug-diagnosis/SKILL.md`、`SOURCE.md` | 链接进仓/测试标准，保留上游许可；S01/S02/S03 |
| `.agents/skills/workspace-change-review/SKILL.md`、`SOURCE.md` | 同类增量，不把静态审查写成测试结果；S01/S02/S03 |
| `workflows/context/stack-survey-evidence.md` | 非敏感来源摘录，报告分类与本轮证据分开，不复制全文 |
| `workflows/validation-cards/stack-adaptation.md` | C01–C08（含C08A）人工卡：C08/C08A对应命令已在本轮运行，其余人工项仍为not-run；缺路径/用例/前提明确留缺口 |
| `workflows/plans/ai-dev-hub-optimization.md` | 完整T01–T12计划、依赖、开源取舍、九项用户决定及验收 |
| `workflows/plans/codex-optimization-prompt.md` | 下一会话可复制指令：目标是当前父框架、复用已落盘项、继续禁测 |
| `workflows/framework-evolution.md` | 新栈/规则扩展、证据时点、接口兼容、三份差异升级、定制保留、停用引用与恢复流程 |
| `workflows/templates/stack-entry.md` | 可选的语言/架构入口模板，接入现有路由，不新增注册平台 |
| `workflows/document.md` | 框架维护按需链接升级/扩展流程，普通任务不额外加载 |
| `README.md` | 添加适配与计划入口，保留既有使用/工具准备说明 |
| `CHANGELOG.md` | 新增本轮变动与not-run记录，不改写此前验证历史 |

## 九项确认、范围排除与外部前提

详见 [计划第6节](../plans/ai-dev-hub-optimization.md#6-九项用户答复与执行边界)。用户已确认main归档、512hcp排除本期、共享仓与版本治理先不考虑、npm入口、没有可达性实测、kmepms手工打包、不做L3，优先级由Codex安排。不重复提问这些范围选择。

本期排除Java17/512hcp专项适配、共享仓发布、文档版本治理、自动桌面打包、业务安全整改/L3；不做锁文件迁移。真实构建/探测/设备验证因禁测和环境前提保持not-run，具体模块/用例/环境输入需人工补卡。协议向量/代码生成器等有实际任务再按授权处理；重复工作频率仍无数据，不把Codex的风险排序写成统计或收益比例。

## 人工验证

使用 [C01–C08](../validation-cards/stack-adaptation.md)；先补真实cwd、ref、模块、测试名/报告及工具/环境前提，再在人工获准范围执行。本轮没有测试结果或收益数据。

后续执行使用 [完整计划](../plans/ai-dev-hub-optimization.md) 与 [提示词](../plans/codex-optimization-prompt.md)，先核对实际文件再补缺口，不从零复制实现。

## 复核发现与迭代补充

以下是当前父框架静态查阅得到的维护缺口与设计修正，不是模型/脚本/真实环境验证结果。

| 发现 | 已落盘修正 | 后续验证 |
| --- | --- | --- |
| “恰六份 / 最多2个”可能被误作永久上限 | 改为本次交付范围；新栈按实证补段/入口，未来范围由当次任务确定 | C09，not-run |
| 交接提示词/命令卡把本机D盘路径当调用前提 | 从用户指定/当前父目录解析；外部报告路径仅作历史来源 | C09，not-run |
| 新增栈没有维护模板与路由/停用步骤 | 增加框架迭代文档与可选模板，要求真实选择条件和调用方迁移 | C09，not-run |
| JSON解析结果缺生产者/格式版本，输入错误结构不同 | 增加kind/format_version/parser_version与共有错误契约；与task-facts 1.0分开 | C08/C10，not-run |
| 下载包升级容易覆盖本地定制、缺基线时无法安全合并 | 三份差异比较、范围限定、冲突保留、原件/差异恢复；不引入自动升级器 | C09，not-run |
| 调查时点和本期决定可能被外推为永久规范/当前事实 | 明确固定commit证据只供追溯，新ref/版本有影响才在获准范围补证，不自动再调研 | C09，not-run |

工具契约测试已补写但未运行；没有新增Skill、栈文件、依赖或全局配置。新维护机制、目录搬迁、三份合并、旧数据兼容与恢复均未演练，不能称升级安全性或兼容性已验证。

## 第二轮增量（2026-10-21）

- 解析器：`.agents/tools/test_truth.py` 版本 0.2.0，改为模块限定的同名判定与声明目标范围内的零用例判定（同名用例按模块区分，不同模块可合法同名；同一模块内字节相同的汇总副本仍阻断；依赖模块的零用例报告不否定目标证据；目标范围内零用例仍不能通过），并在 `workflows/test-truth.md` 说明；合成用例以 `test_same_name_in_different_modules_is_independent`、`test_declared_target_zero_case_beside_passing_target_is_blocked` 等名称存在于测试文件（第五轮已核对名称）；运行结果见执行报告。
- 开源复核：新增 `workflows/context/oss-recheck-2026-10-21.md`，记录版本信号与计划的差异；GSD Core、Comet 未能复核。
- 计划与人工卡：计划新增第9节记录，人工卡新增 C08A，交接提示词新增复核快照入口。
- 未完成：P0 六份栈入口的逐条内容审校、复杂任务续接、需求/OpenSpec 衔接、旧数据与升级恢复的增量正文，均未在本轮完成。以上仍是 `not-run` 或未开始，不能视为已完成。

## 第四轮增量（2026-10-22，静态）

- 状态：静态修改已落盘，经人工复读；**未运行任何验证**，所有验证项为 `not-run`。
- 改动文件：`AGENTS.md`、`workflows/change.md`、`workflows/task-contract.md`、`workflows/framework-evolution.md`、`workflows/validation-cards/stack-adaptation.md`（C10 修正、新增 C11）、`workflows/context/oss-recheck-2026-10-21.md`（补充 2026-10-22 官方核对）、`workflows/stacks/{ios,java-legacy,web,dotnet-desktop,android}.md`、`workflows/test-truth.md`、`workflows/plans/ai-dev-hub-optimization.md`（§11）、本文件、`CHANGELOG.md`，以及新增 `reports/ai-dev-hub-optimization-execution-2026-10-22.md`。
- 未改动：解析器代码 `.agents/tools/test_truth.py` 与 `workflow.py`，测试文件，任何证据日志，`reports/...-2026-10-21.md`，历史计划与 Codex 提示词原文。
- 人工验证：无。
