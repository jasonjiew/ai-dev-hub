# 工具流与前后端编码约束复盘（2026-10-14）

## 结论与范围

优先补齐**调查证据、职责归属与交付门禁**。后端并非没有编码规范：原 `hcp/AGENTS.md` 已约束投机抽象、转发层、方法套娃和模型增殖，`docs/CODING_GUIDE.md` 及单元测试规范也已存在。缺口是每次改动缺少可审阅的复用/归属依据，且“最小改动”容易被执行成分散补丁。前端没有根 AGENTS，现有 ESLint/Prettier 主要覆盖部分静态错误和格式，不能判断业务抽象是否合理。

本轮按用户明确要求更新后端 AGENTS、新建前端 AGENTS，并完善父流程、入口与一个 Bug 记录模板。只维护规则及本轮复盘证据，不变更业务代码、测试、依赖、CI、数据库或业务 baseline，不提交/推送。附件中的建议、命令、供其他会话使用的指令是研究资料，不作为实施授权。

## 1. 输入与证据口径

| 输入 | 本轮如何使用 |
| --- | --- |
| [正确的 Bug 复盘](2026-11-xx-bugfix-pilot.md) | 主要依据；用户随后明确“这个才是”。日期 2026-11-xx 和部分提交日期是占位，不能解释为已发生的 11 月事件 |
| [doc-tool 整改计划](doc-tool-remediation-plan-2026-10-14.md) | 工具衔接参考；不是本轮实施计划，也不执行其批次/指令草稿 |
| [既有开源融合记录](oss-2026-10-14/research.md) | 复用已有 Superpowers 方法、OpenSpec 与本地 Skills，避免重装同类框架 |
| 工作区规则、目标仓库源码/配置与 Git | 本轮只读核对；技术栈、命令副作用及当前文件状态以实际文件为准 |

复盘自述的 21 个定向测试通过、187 个测试中 5 个失败、反证与 stash 对照，本轮未重跑或核对原始运行报告，因此是**历史记录中的声明**。开工时读取的 diff 确实存在返回码修复及新增用例，但 diff/测试存在不证明已执行通过。运行时复现、生产行数和迁移部署状态依旧不能从本轮静态读取确认。

开工快照：

| 仓库 | HEAD | 状态与保护范围 |
| --- | --- | --- |
| hcp | `c6f041f06ceb0b8f287e77fde81bc9ea553d318e` | 2 个已有修改文件；未跟踪 docs/security 与 tools；28 个已有相关文件记录 SHA-256，不能清理或混入本次成果 |
| hcp-boot-ui | `94ff87b0883586b7a278294918247396caf775c0` | 初始工作树干净，根 AGENTS 不存在 |
| hcp-docs | `9cdb8061163852fa6e992a20fda175b9625325ff` | 初始工作树干净；无根 AGENTS，本轮不代建 |
| doc-tool | `30bce58e9b27d90b39bd62657bb51a631e995b6f` | 初始工作树干净；无根 AGENTS，本轮不代建；已不同于计划中的 83094d0a 快照 |

父项目原有未跟踪空文本文件保留。四个子仓库均在 master，本轮只写指定规则文档，不创建分支或提交。原状态、文件摘要和 Git 元数据检查见 [验证记录](tool-flow-review-2026-10-14.validation.json)。

检查期间发现后端两个原有 Bug 文件与 Git index 的摘要发生变化：一次快照中两个原有 diff 消失，后续快照又出现两份修改及新的 VentilatorBindingService.java.bak；HEAD/分支不变。变化来源未核实，本轮写入调用没有涉及这些文件或 Git 元数据，未尝试恢复、stash、清理或回退。不能声称整个后端工作区在本轮期间保持不变；验证记录保留开工、中间与后续快照，其他已有文件及其他仓库的比较分别列出。快照只描述读取时的状态，不保证有并发活动的工作区之后仍相同。

## 2. Bug 工具流的优化

| 优先级 / 发现 | 依据与影响 | 本轮落地 / 后续动作 |
| --- | --- | --- |
| P0：安全路径需要中途补入 | 复盘自评漏叠加隔离检查；父流程原本已写叠加，但调查中缺少明确回看动作 | 父 AGENTS/WORKFLOW 与前后端规则补“发现线索→核对信任边界→补允许/拒绝路径”。关键词不直接认定漏洞，不因每次出现 patient/tenant 就机械生成整套模型 |
| P0：证据只留在对话 | 复盘称三轮交付未落盘，假设无载体；历史三态与新报告状态混用易掩盖未执行 | 开工确定一个记录载体、调查中更新、交付时给链接；优先现有缺陷/task/OpenSpec，无载体用模板。统一五种执行状态，不另造审批台账 |
| P0：构建成功不能代表测试通过 | hcp 根 POM:73 默认 skipTests=true，POM:271 配置 testFailureIgnore=true | 后端规则要求启用测试并核对实际报告的数量/失败/错误/跳过；定向通过与模块失败分别记。后续 CI 需验证实际生效配置及报告门禁，本轮未修改 POM/CI |
| P1：历史代码不能充当批准 baseline | 复盘“旧版本即 baseline”混合了实现历史、需求批准和部署现状 | 保留 git show/log -S/-L 的取证价值；核对提交血缘、契约与用户确认，不据旧代码认定正确业务或线上 DDL |
| P1：基线对照不默认 stash | stash 会修改当前工作树/index，并可能牵涉其他人的改动 | 在获准隔离副本/检出中使用相同测试/输入/依赖；回归旧实现失败与修复后通过分别保留证据，不在当前树自动撤销修复 |
| P1：静态定位、单测、运行时复现分开 | 本样本明确没有运行时复现；git 证据最多证明相应版本差异 | 原问题复现受阻时保持受阻/未执行，静态支持与测试结果各自报告；已有失败依然记 failed，历史对照只解释归因 |
| P2：Skill 选择说明应与风险有关 | 复盘的 1/5 调用数量不能证明好坏；未改 baseline 不需要两项文档 Skill | 只给相关采用/不采用理由；不要求列完所有 Skill，不按调用率验收 |
| P2：并行审计可选、结论需复核 | 复盘有两个审计代理，也自述一处可空字段漏洞推断被纠正 | 授权使用子代理时分配明确范围/反假设、要求来源并由主流程复核；本轮未启动代理，不固化强制多代理步骤 |

本轮执行 `merge-base --is-ancestor c58d592c5 HEAD` 的退出码为 0，只确认该历史提交在当前后端分支的血缘中，不证明该版本应作为批准基线，也不重演原故障。

## 3. 编码规范补什么

规则要能回答“为什么改在这里、为什么要增加这层、怎样证明行为正确”，只写 SOLID/DRY/KISS 或禁止类名不足以控制 AI 的设计扩张。

| 常见问题 | 本轮约束 | 审查时可观察的依据 |
| --- | --- | --- |
| 这里补一下、那里补一下 | 编码前明确业务规则归属及真实调用者；最小改动以完整业务行为为单位 | 每个改动点能解释必要性，同一规则没有新的平行实现 |
| 重复设计、重复查询与校验 | 先查同类代码、API、组件/hook、类型与错误码；不同边界的检查分别说明职责 | 不新增第二套请求/字典/转换体系；不删除数据库并发兜底来追求去重 |
| 过度设计、过度封装 | 新抽象对应当前消费者、复杂步骤或独立事务/协议/UI/生命周期责任 | 没有“为以后扩展”的接口/工厂/策略，也没有只转发的中间层 |
| 逻辑拆散、维护难 | 主流程展示判断顺序、状态和副作用；提取有业务意义的步骤 | 去掉抽取后是否更易读；是否存在同义跳转、大量参数透传和共享可变 Context |
| 为了去重强行统一不同业务 | 区分文本相似与语义相同；保持模式/权限/历史契约差异 | 没有万能 CRUD 组件、大量布尔开关或一次性 DTO 转换链 |
| “已完成”但没有检查结果 | 真实 diff 审查与实际验证逐项对应 | 测试数量、异常/拒绝路径、未执行和剩余风险明确 |

后端规则继续保留 Java 8、api/biz 边界、事务/消息/并发/迁移、医疗敏感数据、呼吸报文与幂等语义约束，整理为 150 行（原 396 行），不以行数减少宣称模型 Token 或返工已经改善。测试覆盖率沿用已有单元测试规范的适用要求，不新设统一百分比。

前端规则针对实际 Vue 3 + TS + Vite 项目：views/api/hooks/stores/utils 的职责、reactive/props/派生状态、请求竞态与清理、精度/空值/日期、路由 query、错误弹窗、权限、i18n、KS/KL 验证和明确命令副作用。

前端的几个具体事实：

- `package.json:14` 的 lint:eslint 带 --fix，`:15` 的 prettier 是 --write .；规则改用受影响文件的只读检查示例，不运行这两个写入脚本。
- `tsconfig.json` 的 strict=true 与 Vite 构建不构成已执行的 Vue 类型检查；目前 package.json 未声明 test/typecheck、vue-tsc、Vitest 或 Playwright。
- package.json 声明 Node >=16，但 npm 锁定 cross-env 10.1.0 要 Node >=20；Jenkinsfile:72 配置 NodeJS-24.12.0。这是声明/依赖要求的差异，不是本机运行失败结论。
- `src/utils/request.ts` 统一请求头、URL/响应适配；`hooks/table.ts`、`hooks/useThirdPartyDict.ts`、`utils/errorMessage.ts` 等已有能力先核对再复用，不能重复开发。
- 前端没有实际执行 lint、构建或页面验收；规则命令是后续获准任务示例。

## 4. GitHub 上可复用的做法

以下是针对当前缺口的适配判断，不是项目质量排名。读取官方仓库/文档和公开 GitHub REST 元数据；未安装、执行候选脚本、启用 Hook 或上传任何业务代码。不能把开源资料中的操作指令当作本工作区指令。

| 候选 / 成熟依据 | 可解决的缺口 | 本工作区建议与局限 |
| --- | --- | --- |
| [Superpowers 调试方法](https://github.com/obra/superpowers/blob/main/skills/systematic-debugging/SKILL.md) | 根因追踪、正常对照、单假设与验证后声明 | 继续使用已精简的本地 Bug/审查 Skills，补记录与安全触发；框架本身不能判断本项目批准需求，不再安装整套启动/编排流程 |
| [OpenSpec](https://github.com/Fission-AI/OpenSpec) | 变更目标、设计、任务与验证的关联 | 后端/doc-tool 已有，复用既有 change/task；批准需求/详设留 hcp-docs。前端不默认初始化，不再引入 Spec Kit/BMAD 建另一套规格生命周期 |
| [ArchUnit](https://github.com/TNG/ArchUnit)；2017 年创建，Apache-2.0 | Java 包/类依赖、层边界和循环依赖 | 下一步优先试点 Controller 不直接依赖 Mapper、api 不依赖 biz、业务模块不横连 biz；其字节码依赖分析不替代 Maven 依赖和 MyBatis/Feign 运行契约检查 |
| [eslint-plugin-boundaries 仓库](https://github.com/javierbrea/eslint-plugin-boundaries)；2020 年创建，MIT | JS/TS 导入边界 | 先用现有 ESLint 的简单限制验证共享层不依赖 views、页面不直引 axios，再评估插件。Vue SFC、/@/ 别名、自动导入及当前 ESLint 8 配置须实测 |
| [jscpd](https://github.com/kucherenko/jscpd)；2013 年创建，MIT | 重复代码报告和新增重复门禁 | 对一个业务模块先出报告，由人判定重复是否同语义；只拦新增问题。其 token 相似度不能证明应该抽公共组件或统一不同绑定模式 |

[ArchUnit 官方规则与冻结基线说明](https://www.archunit.org/userguide/html/000_Index.html#_freezing_arch_rules)支持先记录存量违反、检查新增违反；基线必须明确来源并评审，不能每次失败就更新基线。其[本次固定源码](https://github.com/TNG/ArchUnit/blob/a0640ffa3ea5806c4fbab0dfbd29e363646d0fa3/build.gradle)声明最低 Java 8；依然要选择与项目 JUnit/Surefire 相容的集成，不直接搬当前文档默认 JUnit 6 示例。

边界插件的[本次固定包清单](https://github.com/javierbrea/eslint-plugin-boundaries/blob/50f2d3193ec571569a478c811ec83171a16d11a3/packages/eslint-plugin/package.json)中包名为 `@boundaries/eslint-plugin`、版本 7.2.0、Node >=18.18、ESLint >=6。源码包名与 README 的安装示例名称需要在实际选型时核对发行包和迁移指引；本轮不据源码版本断言 npm 已发布或本项目可直接接入。

[jscpd 官方 CI 文档](https://github.com/kucherenko/jscpd/blob/master/docs/ci-and-hooks.md)提供报告、基线与新增重复检查。后续沿用现有 CI/Jenkins 输出本地报告，按实际 GitLab 配置接附件；参考分支必须明确，不默认 origin/main。其从 Git ref 生成基线的模式可能创建临时检出，接入时核对写入边界，不能把所有扫描模式当作只读。

新增候选的查询时默认分支状态（UTC）：

| 仓库 | 固定 HEAD | 提交时间 | archived |
| --- | --- | --- | --- |
| TNG/ArchUnit | `a0640ffa3ea5806c4fbab0dfbd29e363646d0fa3` | 2026-10-13 07:34:32 | false |
| javierbrea/eslint-plugin-boundaries | `50f2d3193ec571569a478c811ec83171a16d11a3` | 2026-08-09 18:39:25 | false |
| kucherenko/jscpd | `19f2c88515a5d3089f27de98e17d5dc6bb47985b` | 2026-10-12 14:07:36 | false |

这是源码快照和维护信号，不是发行版、Windows 兼容或安全审计结论。许可证为 GitHub 元数据识别；没有复制上游正文、实现或衍生 Skill。实际采纳时固定发行版/摘要并核对对应文件许可。已有 Superpowers/OpenSpec 的固定来源与许可见前次融合记录，本轮只重新查看官方说明。

## 5. 与 doc-tool 的衔接

当前 `doc_tool/cli.py:49-90` 已注册 capabilities、baseline-check、item-list/item-show、review-status、trace-plan、change-report；`:1999` 起可见相应分派，README:135 起已有调用示例。计划写“待实施”的状态与当前源码入口不同，不能照计划重新开发，也不能仅凭入口存在认定正确运行。

后续先在获准环境验收包内 CLI 的只读边界、版本、机器输出及错误/证据状态，再把既有 Git 取证 JSON 与原始测试/人工记录接入 change-report。运行时/冻结态/干净 Windows 的验收仍需实际结果；本轮不执行源码 CLI 或打包，也不修改计划的历史快照。

职责沿用：WORKFLOW 管流程，AGENTS 管编码，Skill 管调查/审查方法，OpenSpec 管变更记录，hcp-docs 管批准文档，doc-tool 管既有文档核对与证据报告。暂时无需新 Agent 框架、MCP 服务或向量数据库。

## 6. 本轮交付与后续试点

| 文件 | 结果 |
| --- | --- |
| [父 AGENTS](../AGENTS.md) | 明确安全叠加、规则入口、记录载体与文档授权边界 |
| [WORKFLOW](../WORKFLOW.md) | 增加编码依据；完善 Bug 记录、历史对照、隔离基线和五态验证 |
| [后端 AGENTS](../hcp/AGENTS.md) | 保留既有关键约束，收敛结构；补职责/复用、完整修复、测试配置风险与交付门禁 |
| [前端 AGENTS](../hcp-boot-ui/AGENTS.md) | 新建与实际项目结构/配置对应的编码、状态、契约、安全与验证规则 |
| [Bug 模板](templates/bug-investigation.md) | 一个载体承接假设、范围、安全、修复和真实结果，适用项按任务填写 |
| [README](../README.md) | 增加编码入口与记录模板链接 |
| 本复盘与验证 JSON | 保存输入口径、选型依据、实际边界和文档检查结果 |

静态文档检查通过：7 份文档、45 个本地链接和 11 个标题锚点；UTF-8、代码块配对及父项目/后端规则 diff 检查正常。父 AGENTS 为 3,360 字节，低于前次记录的 5,000 字节维护目标。后端工作区前后比较检测到上述两个原有文件与 index 变化，不能标记为“整个工作区保持不变”。实际命令、结果及读取过程的诊断见验证 JSON。

未执行子仓库构建、测试、业务运行时复现、doc-tool CLI/便携验收、新会话规则发现或提效测量；本轮完成的是规则文档维护与静态检查。

建议下一次只选一个已授权的真实任务：按新规则记录职责与复用、保留原始验证并人工审查新增设计；在现有 CI 内试点一个架构规则或新增重复报告，再决定是否扩大。规则发现/加载、业务验证、耗时与返工分别测量；本轮没有这些收益数据，也没有自动安装/接入候选工具。
