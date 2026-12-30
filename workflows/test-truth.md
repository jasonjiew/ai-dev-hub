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

## 可选只读解析器

父工作区 `.agents/tools/test_truth.py` 只读显式列出的 JUnit XML / MSTest TRX / Jest-Vitest JSON，在 JSON 中输出计数、逐报告摘要和证据缺口；不运行测试，不扫描整个仓，不读取 POM/配置/日志正文，也不写文件。需要已有 Python3；基础工作流不依赖此工具。格式未覆盖时保留人工核对，不把“不支持”当“通过”。同一批报告中若有0用例报告而其他报告有用例，或同名用例跨报告重复出现（常见于汇总副本），解析为 `blocked`，不当作独立证据。具体运行结果记录在当前验证日志，不在规则正文固定状态。

参数为 `--project <获准工程绝对路径>`、可重复的 `--report <工程内报告路径>`、`--command <实际命令>`、`--environment <实际环境>`、`--tool-version <实际版本>`、`--started-at <含时区ISO时间>`、`--finished-at <含时区ISO时间>`、`--exit-code <真实退出码>`。报告须在工程内，避免以符号链接、重复路径重复计数；嵌套 JUnit 汇总不重复相加。有计数声明时与实际 testcase/result 对照；不接受 DTD/实体或报告来源时间不匹配。

退出码：0=所给报告及元数据支持该范围 `passed`；1=`failed/not-run/blocked`；2=输入错误。解析器不会验证用户传入的命令确实执行过，也不会证明报告对应指定业务行为或全部预期模块；mtime 检查只用于拒绝明显旧报告，不能代替执行日志与 scope 核对。请按任务契约补记录，不能凭它宣布整个任务通过。

合成测试的历史运行记录见执行报告，不属于本规则正文；它只证明解析器与合成夹具行为一致，不证明任何业务报告或业务测试结果，也未执行业务构建、真机或环境探测。可复制模板见 [验证卡](validation-cards/stack-adaptation.md#c02)。

**范围与模块（0.3.0）**：`--target-module <模块目录>` 可重复声明验收范围（模块取报告路径中 target/build/bin/obj/surefire-reports/failsafe-reports/TestResults/test-results 之前的目录名；根模块记为 `.`）。声明后：只有目标模块的报告决定结论；依赖模块的零用例报告列入 `scope.excluded_reports`，不否定目标证据；依赖模块的失败只列出、不改变目标结论，但命令非零退出仍判 `failed`；依赖模块的格式错误或重复副本仍使目标判 `blocked`（保守选择，需人工核对该模块报告）。目标范围内若同时存在零用例报告与已执行用例，判 `blocked`；目标范围内没有执行用例判 `not-run`。声明的目标模块若在已提供报告中没有任何在范围内的报告，判 `blocked` 并在 `evidence_gaps` 列出该模块；未提供任何报告时仍为 `not-run`。未声明范围时所有报告都计入范围。同名用例按模块区分，不同模块可合法同名；同一模块内重复的用例或字节相同的报告副本判 `blocked`（字节相同副本跨模块同样保守阻断）。

## 输出兼容契约

当前实现输出 `kind: "test-truth"`、`format_version: 2`、`parser_version: "0.4.0"`；这是未发布的本地工具标识，未经业务验收，`--tool-version` 仍指被测Maven/MSTest等实际工具，不能混填。此格式独立于task-facts的 `schema_version: "1.0"`，解析器JSON不能直接替换事实文件。

共同字段为 `kind / format_version / parser_version / status / reason / counts / reports / evidence_gaps / scope_complete`。输入无效时退出2、status为blocked、counts为null（未知而非0）、reports为空；有效输入保留原有计数与退出码含义。CLI参数缺失/用法错误仍由argparse退出2并写stderr，不保证有JSON，调用者须先识别是否收到可解析结果。

调用者先识别kind及format_version，仅消费已支持格式；未知格式或缺关键字段按证据不兼容处理，不填0或默认为passed。同一格式的可选新增字段可忽略，删改字段/类型/单位/判定时更新调用者与迁移说明，并提升格式版本。parser_version记录实现修订，不证明运行通过。

后续新增报告格式先补明确解析分支与失败/跳过/汇总用例，未知格式继续人工核对；不加入动态执行插件或自动改写原报告。扩展与升级方式见 [框架迭代](framework-evolution.md#4-工具与数据接口兼容)。实际回归结果见本次交付记录。

## 映射到任务事实（format 2）

- format 2 的计数键为 `total / failures / errors / skipped`，与 task-facts 的 `case_counts` 同名；内部 XML 属性名不对外。format 1 从未发布，本次直接升到 2，不做兼容读取。
- `status` 是**结论**，`executed_cases` 与 `exit_code` 是**实际观察**。未执行的 `not-run` 不得带执行数量或退出码；环境阻碍可保留非测试的失败退出码，但不能伪造执行数量；有计数证据的部分执行（例如 3 个用例、1 个跳过）可以记为 `not-run`，但 `case_counts`、`executed_cases`（= total − skipped）与 `exit_code` 必须一致并给出原因。
- 映射时 `case_counts` 直接取解析器的 `counts`；`version` 记录被测代码/制品版本；解析器的 `tool_version` 保留在来源记录中，不能用 Maven/MSTest 版本冒充代码版本；`environment` ← `environment`，`method` ← `command`，`source_ids` 指向报告来源。跨工具契约由 `test_workflow.py` 的 `test_parser_output_maps_to_facts_without_loss` 覆盖（合成输入）。
