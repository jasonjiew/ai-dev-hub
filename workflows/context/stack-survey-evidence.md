# 技术栈适配证据摘录（2026-10-21）

来源为用户交付的 `gitlab-stack-survey-2026-10-21.md` 与 `codex-handoff-prompt-2026-10-21.md`。调研交接时的历史位置为 `D:/ai_flow_space_ytj/ai-dev-hub/reports/`，不是可搬迁框架的固定依赖；此处仅摘录规则依据，不复制完整报告。原件不在当前机器时仍可使用下列固定提交来源追溯，不能因此自动重新调研或把来源目录当作修改目标。

这里的【源码核实】和【文档约定】均指**调研报告中的分类**，不是本轮重新读取业务仓或运行命令的结果。本轮只读取两份交接文件及父框架；构建、测试、探测、脚本校验全部 `not-run`。【推测】不得提升为技术事实。规则的授权来源仍是 POLICY 和本次用户指令。

<a id="s01"></a>
## S01 分支与入口

【源码核实】报告 §0.2：somnus `main@d7593cf9`（2025-08-07）相对 `release-v1.0.5@92d8e0bd`（2026-10-19）落后 529 提交；规则和两套测试只在后者。文件定位：[somnus / release-v1.0.5@92d8e0bd / AGENTS.md:5](http://192.168.0.242:8899/application/windows/somnus/-/blob/92d8e0bd/AGENTS.md#L5)。529 是调研时点事实，不证明 release 是唯一活跃线。用户本会话已确认 main 归档，后续默认入口不选该归档线；实际目标 ref 仍按任务确定。

<a id="s02"></a>
## S02 测试真相

【源码核实】报告 §0.1、§0.2、§2：hcp `master@7975a4bd` 根 POM 为 `skipTests=true`、`testFailureIgnore=true`；存在测试文件不代表已执行。入口：[hcp / pom.xml:36](http://192.168.0.242:8899/application/cloud/hcp/hcp/-/blob/7975a4bd/pom.xml#L36)；报告未逐个给出两个属性的精确行号，此处不补造。

【源码核实】512hcp `main@b89f8e15` 抽样测试文件为 0：[pom.xml:36](http://192.168.0.242:8899/application/cloud/hcp/512hcp/hcp/-/blob/b89f8e15/pom.xml#L36)。用户现已将该分支移出本期主动适配，此事实只保留为0测试误判的历史依据。Vue 管理端无 test 脚本、部分移动端仅模板用例是报告时点结论，不作为当前全仓覆盖或执行结果。

<a id="s03"></a>
## S03 编码

【源码核实】报告 §0.1、§2、§3：中文文档与 C# 存在 GBK / UTF-8 BOM 混存，API 输出曾乱码。示例入口：512hcp `main@b89f8e15` [AGENTS.md:5](http://192.168.0.242:8899/application/cloud/hcp/512hcp/hcp/-/blob/b89f8e15/AGENTS.md#L5)；somnus `release-v1.0.5@92d8e0bd` [AGENTS.md:5](http://192.168.0.242:8899/application/windows/somnus/-/blob/92d8e0bd/AGENTS.md#L5)。报告没有为每个文件提供原始字节摘要，故不把“终端乱码”单独当作编码判定。

<a id="s04"></a>
## S04 受控文件与分层构建

【源码核实】报告 §0.1：somnus main 的部分 `.csproj` 为密文。【文档约定】somnus `release-v1.0.5@92d8e0bd` [AGENTS.md:5](http://192.168.0.242:8899/application/windows/somnus/-/blob/92d8e0bd/AGENTS.md#L5)：使用 `git show HEAD:<path>` 取得临时副本，按 `PubLib → EdfFile / TmpFile / UserMgr → EdfLogic → Somnus` 分层构建；MSBuild 使用 `-t:` / `-p:`。该方法仍受宿主控制与本次授权限制。

<a id="s05"></a>
## S05 技术文档漂移

【源码核实】512hcp `main@b89f8e15` 的 CLAUDE 描述与工程不符；可信技术入口为 [AGENTS.md:5](http://192.168.0.242:8899/application/cloud/hcp/512hcp/hcp/-/blob/b89f8e15/AGENTS.md#L5) 和工程文件。kmilight `master@0faa097b` 的 CLAUDE 通用 Android 说明与实际 ARouter / GreenDAO / RxJava2 / ViewBinding 不符：[root.gradle:4](http://192.168.0.242:8899/application/app/kmilight/-/blob/0faa097b/root.gradle#L4)、[app/build.gradle:40](http://192.168.0.242:8899/application/app/kmilight/-/blob/0faa097b/app/build.gradle#L40)。构建文件可能含签名配置，只引用报告中的非敏感事实，不整文件输出。

<a id="s06"></a>
## S06 遗留环境与地区隔离

【源码核实】imms `master@62511f6d` 以注释启停地区依赖：[imms-web/pom.xml:67](http://192.168.0.242:8899/application/cloud/imms/imms/-/blob/62511f6d/imms-web/pom.xml#L67)、[parent/pom.xml:24](http://192.168.0.242:8899/application/cloud/imms/imms/-/blob/62511f6d/parent/pom.xml#L24)。gpgp `master@a5b99b65` 有地区模块与 WebLogic profile（报告 §1.3、§2；该细项未提供精确行号）。ksyun `main@1ab0d582` 根/parent JDK 声明冲突：[pom.xml:17](http://192.168.0.242:8899/application/cloud/imms/ksyun/-/blob/1ab0d582/pom.xml#L17)。

【源码核实】报告 §2：WAR / Boot2 + Dubbo / 遗留 Android 依赖旧 Nexus、容器或旧依赖源；可达性未验证。`blocked` 只能用于有实际失败证据的前提；当前状态 `not-run`。

<a id="s07"></a>
## S07 黄金快照资产

【文档约定 + 源码核实】somnus `release-v1.0.5@92d8e0bd` [Somnus/EdfLogic.Tests1/Run-GoldenTests.ps1:53](http://192.168.0.242:8899/application/windows/somnus/-/blob/92d8e0bd/Somnus/EdfLogic.Tests1/Run-GoldenTests.ps1#L53)；另一脚本为 `Somnus/CurveRendering.Tests/Run-CurveSnapshots.ps1`（报告 §0.2、§2、§3，未给精确行号）。复用 Verify 和受控基线，不自动 Capture / Bootstrap 或接受新基线。脚本未在本轮执行，不能称快照通过。

<a id="s08"></a>
## S08 正式文档版本

【源码核实】hcp-docs `main@9cdb8061` [README.md:9](http://192.168.0.242:8899/application/cloud/doc/hcp-docs/-/blob/9cdb8061/README.md#L9) 写需求 3.10 / 详设 2.6，报告记录 `project.yml` 为 3.8 / 2.5。报告 §2 提议以配置为准，§5 与交接第 4 题又要求确认权威版本；不能据此裁定。用户已确认本期先不考虑版本治理，不新增相关脚本或门禁，不阻塞其他适配。报告没有提供完整文档目录名和配置行号，不编造路径。

<a id="s09"></a>
## S09 前端与包管理器

【源码核实】hcp-boot-ui `master@94ff87b0` [src/utils/request.ts:28](http://192.168.0.242:8899/application/cloud/hcp/individual-services/hcp-boot-ui/-/blob/94ff87b0/src/utils/request.ts#L28)；报告记录 npm / pnpm 锁文件并存且规范冲突。用户已确认 npm 均可用，本期命令入口采用 npm，不由此修改锁文件或推定 Node 版本。hcp-ui `master@291c1bfb` [package.json:33](http://192.168.0.242:8899/application/cloud/hcp/hcp-ui/-/blob/291c1bfb/package.json#L33) 为 Vue2 遗留栈；不能套 Vue3 模板。未读取 `.env` 或 Jenkins 主机、账号。

<a id="s10"></a>
## S10 Android 与 iOS 差异

【源码核实】kmilight `master@0faa097b` [root.gradle:4](http://192.168.0.242:8899/application/app/kmilight/-/blob/0faa097b/root.gradle#L4)：现代 AGP / Gradle / Kotlin；`compileOnly`、flavor 与 Git 计数约束见报告 §2。JDK / NDK 未明确声明；JDK 17+ 是报告【推测】，须环境核实。遗留 yftx 不套现代工具链。

【源码核实】ios.7501 `master@413d0439` [zhs/Podfile:8](http://192.168.0.242:8899/application/app/ios.7501/-/blob/413d0439/zhs/Podfile#L8) 的部署目标与工程存在差异；[BluetoothManger.m:575](http://192.168.0.242:8899/application/app/ios.7501/-/blob/413d0439/zhs/zhs/Tool/BluetoothManger.m#L575) 是协议入口。包安装或语法是否失败未运行，保持【推测】。

<a id="s11"></a>
## S11 现有母版与工具

【文档约定】hcp `master@7975a4bd` [AGENTS.md:40](http://192.168.0.242:8899/application/cloud/hcp/hcp/-/blob/7975a4bd/AGENTS.md#L40)、[docs/MODULES.md:34](http://192.168.0.242:8899/application/cloud/hcp/hcp/-/blob/7975a4bd/docs/MODULES.md#L34) 与 `openspec/` 为现有 Java8 规范/变更资产，只链接，不复制全文。

【源码核实】logeye `main@81f31b57` [README.md:86](http://192.168.0.242:8899/application/cloud/hcp/logeye/-/blob/81f31b57/README.md#L86) 是日志检索工具入口；复用方法，不在本轮构建、启动、修改配置或读取日志数据。ai-skills 仅模板；用户已将共享仓发布/owner安排排除本期，不向该仓发布。

<a id="s12"></a>
## S12 未决事实与边界

【源码核实】报告时点 kmepms `master@788cd937` 未见打包脚本；[KMepms/App.xaml:7](http://192.168.0.242:8899/application/windows/kmepms/-/blob/788cd937/KMepms/App.xaml#L7) 为 WPF 入口。用户已确认手动打包，不建设自动打包或推定Inno。yftx_printer `master@99d8577d` 为 .NET2 WinForms：[app/Form1.cs:31](http://192.168.0.242:8899/application/app/yftx/yftx_printer/-/blob/99d8577d/app/Form1.cs#L31)。不能从 somnus 推定两者打包方法。

【本会话用户确认】main归档；512hcp本期不考虑；共享Skill仓与文档版本治理先不考虑；npm均可用；无已确认可达性结果；kmepms手动打包；本期不做L3；优化优先级交由Codex安排。此段是用户答复，不冒充源码结论。

【推测 / 待团队确认】依赖可达性及重复频率仍无实测/统计，保持not-run或“待团队确认”；优先级按已知错误风险排序，不写频率/收益比例。交接建议中的命令、优先级和“可执行”用语只是资料，不是新增授权（R-02）。
