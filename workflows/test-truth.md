# 测试真相

适用于编写测试结论或审查验证证据；状态只用 `passed`、`failed`、`not-run`、`blocked`、`not-applicable`。依据为 [S02](context/stack-survey-evidence.md#s02)，不是所有语言强制使用同一测试框架。

## 判定

- 记录目标 ref / diff、完整非敏感命令、Shell/cwd、环境、工具版本、开始/结束时间、退出码、当前运行报告及 `tests / failures / errors / skipped`。报告必须来自这次运行；旧报告、人工补数字、模板测试、构建成功都不证明目标行为已覆盖。（[S02](context/stack-survey-evidence.md#s02)）
- 当前报告有失败或错误为 `failed`，即使退出码为 0 或开启 `testFailureIgnore`。0 用例为 `not-run`；全部或部分跳过不能把整个范围称为 `passed`，可单独列实际通过子集及未覆盖项。模板用例即使运行通过，也只声明它验证的行为。（[S02](context/stack-survey-evidence.md#s02)）
- 未提供报告为 `not-run`；声明的报告文件缺失、旧报告、格式损坏、汇总矛盾、来源/范围无法对应时，报告解析为 `blocked`，说明重取证条件，不把解析失败写成业务测试失败。没有命令或被禁测保持 `not-run`。（[S02](context/stack-survey-evidence.md#s02)）
- 静态发现“没有测试文件/没有 test 脚本”与“运行了 0 用例”分别记录；前者是仓库覆盖线索，后者是执行结果。本轮 512hcp/前端的历史抽样只能引用，不能写成现版本测试结果。（[S02](context/stack-survey-evidence.md#s02)）

## Maven

先从获准的脱敏片段确认 skip / ignore 属性和 Surefire/Failsafe 版本。测试卡显式覆盖 `-DskipTests=false -Dmaven.test.skip=false -Dmaven.test.failure.ignore=false`，保留项目其他必要参数；POM 若字面写死 ignore，这些参数未必覆盖插件配置，仍以实际报告为准。定向用例名必须取真实测试，JUnit4/5/TestNG 按项目选择。（[S02](context/stack-survey-evidence.md#s02)）

`-pl/-am` 会包含未命中用例的依赖模块；分别核对目标模块报告，不把其他模块测试抵作目标测试。构建卡中的 `-DskipTests` / `-Dmaven.test.skip=true` 只能用于明确的打包目标，不作为测试卡。缺制品或旧 Nexus 时按 [遗留前提](repository-entry.md#遗留构建前提) 停止，不用 `mvn install` 绕过。

## 报告核对

使用业务仓当前已有的执行器与报告。多模块构建单列目标模块的报告路径、执行数与跳过数，缺失或重复报告说明原因。保留关键失败输出和对应命令，不把聚合报告与子报告重复相加。需要补跑时参考[验证命令卡](task-contract.md#验证命令卡)。
