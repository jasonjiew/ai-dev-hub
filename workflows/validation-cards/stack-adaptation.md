# 历史归档 · 2026-10 的人工验证命令卡

> 本页仅保留旧版验证设计，所列工具与目录已停用。当前入口见[发布工具](../../.agents/tools/README.md)。

日期：2026-10-21。以下是交付给人工的卡片，不是执行记录或授权。本轮没有运行任何探测、构建、测试、打包、脚本、依赖安装或 CI/Jenkins。只读文件查阅和 diff 阅读也不证明这些卡通过。带占位符或缺前提的卡不得直接执行；不提供凭据，不读取 `.env`、签名库、POM 凭据属性或 Jenkins 主机账号。

卡片中的 `$frameworkRoot` 由人工填写为当前父框架绝对路径（本次交付为D:\ai_flow_space，搬迁后用新路径）；`$repo` 为本次获准业务仓，不能两者混用。不通过磁盘遍历猜路径。以下均为方法/预期，未执行即not-run。

## C01 ref 与环境只读探测

- 状态：`not-run`。目标：人工填写的、已存在并获准访问的业务仓绝对路径。Shell：PowerShell；cwd 为该业务仓。
- 前提：只读 Git 查询和目标环境探测已获准；不 fetch、不切分支、不启动容器/服务。
- Git 卡（`$repo` 必须先填真实路径）：

```powershell
$env:GIT_OPTIONAL_LOCKS = '0'
git -C "$repo" status --short
git -C "$repo" branch --show-current
git -C "$repo" rev-parse HEAD
git -C "$repo" for-each-ref --sort=-committerdate '--format=%(refname:short) %(committerdate:iso-strict) %(objectname)' refs/heads refs/remotes
```

- 预期：能分别记录当前工作树、HEAD 和候选 ref；提交时间只作线索，不能自动确认 main 归档、最新分支就是目标或唯一活跃线。远程 ref 只是缓存。
- 环境卡：在实际目标主机人工运行 `java -version`、`mvn -version` 或本仓已有 wrapper 的版本命令，记录实际输出；匹配哪个工具由栈入口决定，不轮番运行所有工具。依赖源使用经人工确认的**非敏感**主机/端口，以 `Test-NetConnection -ComputerName $approvedHost -Port $approvedPort -InformationLevel Quiet` 作端口层探测；容器版本用已有运维说明或只读状态，不启动服务。
- 报告：任务事实或人工命令回执。预期断言是“前提已确认/未满足”，端口连通不代表鉴权、制品或业务可用；不通=`blocked`，未执行=`not-run`。无地址/容器证据的部分先补前提，不造命令。

<a id="c02"></a>
## C02 Maven 真测试与报告解析

- 状态：`not-run`。目标：已选 Java 仓/模块；cwd 为该仓。现有测试类/模块名由真实项目入口确认，报告未提供可直接套用的类名，当前不可填造。
- 前提：Maven/JDK 与项目匹配，依赖可达；运行测试、写目标目录及正常缓存行为已经获准。hcp 的 skip/ignore 风险见 [S02](../context/stack-survey-evidence.md#s02)。
- 测试卡模板：

```powershell
# 人工先填写 $repo、$module、$toolVersion、$actualEnvironment。
# 真实 ref、Shell/cwd、测试类/范围与项目要求的其他参数另外记录。
$startedAt = [DateTimeOffset]::UtcNow.ToString('o')
$testArgs = @('-f', (Join-Path $repo 'pom.xml'), '-pl', $module, '-am',
    '-DskipTests=false', '-Dmaven.test.skip=false',
    '-Dmaven.test.failure.ignore=false', '-Ddocker.skip=true', 'test')
Set-Location -LiteralPath $repo
& mvn @testArgs
$testExitCode = $LASTEXITCODE
$finishedAt = [DateTimeOffset]::UtcNow.ToString('o')
```

- 预期：目标模块当前 Surefire/Failsafe 报告中 tests>0、failures/errors/skipped 均0，范围与需求对应；即使 Maven 退出0，报告失败仍为 `failed`。聚合依赖模块无测试不抵目标测试；定向 `-Dtest` 按已有测试框架和模块补卡。
- 结果位置：目标模块实际 `target/surefire-reports/TEST-*.xml` 或 `target/failsafe-reports/TEST-*.xml`，只纳入本次运行的显式文件；不能全仓捞旧报告，也不能从本卡推定目录已存在。
- 解析卡：从父框架 cwd 调用现有 Python3；`$reports` 是人工明确选择的、位于 `$repo` 内的当前 XML/TRX 文件，`$actualCommand` 是本次实际非敏感完整命令，版本/环境填真实值。

```powershell
$parseArgs = @('-B', (Join-Path $frameworkRoot '.agents/tools/test_truth.py'),
    '--project', $repo, '--command', $actualCommand,
    '--environment', $actualEnvironment, '--tool-version', $toolVersion,
    '--started-at', $startedAt, '--finished-at', $finishedAt,
    '--exit-code', [string]$testExitCode)
foreach ($report in $reports) { $parseArgs += @('--report', $report) }
& python @parseArgs
```

- 输出：stdout JSON，不自动落盘。先识别kind=test-truth及format_version=2，再核对counts、reports、evidence_gaps；输入错误counts=null不能当0，未知格式不能默认通过。`scope_complete=false` 提醒仍需人工核对预期模块和业务范围。JUnit/TRX 不混合提交同一次测试的重复表示；其他格式人工核对。此解析器没有验证“所称命令确实执行过”。

## C03 编码与受控 csproj

- 状态：`not-run`。目标：人工点名的单个非敏感文件；cwd 为该业务仓。前提：允许读取原始字节；不是凭据或受限配置。
- 编码卡：用能显示 BOM/编码/换行的已批准编辑器或字节接口读取；分别严格解码候选并做原字节往返，记录判定依据，歧义交人工。保留原 BOM/换行进行一处已授权小改，回读并检查局部 diff；整文件改变即停止。GBK 与 UTF-8 BOM 样本分别核对，不把终端显示正常当成功。
- 受控文件卡：先按 [somnus 母版](http://192.168.0.242:8899/application/windows/somnus/-/blob/92d8e0bd/AGENTS.md#L5) 确认 ref、临时区、工程相对引用和分层方法。下面只示范原字节提取；`$relativeProject`、`$temporaryFile` 都须人工确认，临时文件不存在且写入已获准。`HEAD` 必须是所选版本，不能遗漏工作树中的合法改动。

```powershell
# 已有 Python3 时使用；不安装 Python，不覆盖原件，目标目录先由人工准备。
$env:GIT_OPTIONAL_LOCKS = '0'
python -B -c "import subprocess,sys; f=open(sys.argv[3],'xb'); r=subprocess.run(['git','-C',sys.argv[1],'show','HEAD:'+sys.argv[2]],stdout=f); f.close(); sys.exit(r.returncode)" "$repo" "$relativeProject" "$temporaryFile"
```

- 预期：临时副本可按母版读取；提取失败时保留失败记录，不把空文件拿去构建，不重复创建覆盖。若仍受控或宿主拒绝，记 `blocked`。
- 分层卡：确认真实工程路径后，逐层 `msbuild <已确认工程.csproj> -t:Build -p:Configuration=Release -p:Platform=x86`；不得把占位路径或孤立临时 csproj 直接用于全量解依赖。
- 结果：目标层编译回执与原件未覆盖的人工核对记录；不把编译当测试通过。

## C04 黄金快照 Verify

- 状态：`not-run`。目标：人工确认的 somnus 目标 ref；cwd 为该仓。已有脚本：`Somnus/EdfLogic.Tests1/Run-GoldenTests.ps1`、`Somnus/CurveRendering.Tests/Run-CurveSnapshots.ps1`。
- 前提：Windows、匹配 BuildTools/框架包、x86/STA 与字体等渲染条件、真实黄金数据集、受控基线版本；先核对脚本输出范围和 `GOLDEN_SNAPSHOT_DATA_ROOT` 等数据前提，但不读取凭据或客户数据。报告未给完整输出目录，先人工核实再执行。

```powershell
Set-Location -LiteralPath $repo
powershell -NoProfile -File '.\Somnus\EdfLogic.Tests1\Run-GoldenTests.ps1' -Mode Verify
powershell -NoProfile -File '.\Somnus\CurveRendering.Tests\Run-CurveSnapshots.ps1' -Mode Verify
```

- 预期：现有受控结构化结果与像素基线一致；失败保留实际差异。不能通过 Capture/Bootstrap/重生成基线使其变绿。每条分别记退出码、实际用例数、结果/差异位置；脚本运行限制不能通过改宿主策略绕过。

## C05 Android

- 状态：`not-run`。目标：已确认的现代多模块目标仓；cwd 为该仓。已有 wrapper 与任务必须人工核实。
- 候选命令：Windows `.\gradlew.bat :app:assembleKsDebug`、`.\gradlew.bat :app:assembleGoogleDebug`；依赖/SDK/JDK确认后只构建所需渠道。wrapper 不存在则不执行，不安装替代工具。
- 预期：仅声明对应 app/渠道构建结果；单库通过、模板测试或 lint 不代表业务通过。测试任务和 `app/build/test-results/...` 的具体变体需按项目实际补卡，不造测试名。
- 遗留仓先完成 C01 并确认 DeviceManager/AIDL、AGP/Gradle/SDK；pregnantaio 无 wrapper 的报告事实不允许套现代卡。BLE、OTA、测量、打印、推送等真实设备结果单独由人工验收。

<a id="c06"></a>

## C06 iOS

- 状态：`not-run`。目标：人工确认的 iOS 仓；cwd 为该仓。前提：macOS、匹配 Xcode/CocoaPods、确认后的 deployment target/scheme/签名环境。
- 报告候选：`xcodebuild -workspace zhs/zhs.xcworkspace -scheme zhs -configuration Release`。当前 scheme 与签名未核实，本卡尚不能直接执行；不运行 pod install，不收集证书或口令。
- 结果：真实构建回执、测试/签名/安装各自状态；iPhone BLE/WiFi/测量人工验收。Windows 只做规则阅读不代表 iOS 构建通过。

<a id="c07"></a>
## C07 尚缺前提的卡

| 场景 | 尚缺输入 | 当前结果 |
| --- | --- | --- |
| Vue3/Vue2 | npm入口已由用户确认；尚需实际Node版本、有效锁文件/现有依赖、确切script | `not-run`；母版候选Vue3 `npm run build:ks`、Vue2 `npm run build`，不自动安装依赖/改锁文件 |
| 地区 WAR | 地区/客户、ref、模块/profile、依赖与容器前提 | `not-run`；不能凭母版自动启停注释 |
| Java17/512hcp | 用户已排除本期主动适配 | 范围外，不生成本期命令；历史0测试不改写为通过 |
| kmepms 打包 | 用户已确认手动；具体手工清单由项目人员维护 | `not-run`；不套Inno、不建设自动发布 |
| 正式文档版本 | 用户已决定本期先不考虑版本治理 | 范围外，不设置新的版本门禁或校验卡 |
| 服务/日志 | 获准环境、必要依赖、脱敏日志范围 | `not-run`；不启动logeye或服务、不触发Jenkins |

## C08 父框架维护者回归

- 状态：父工作区合成单元测试的历史记录见执行报告；人工环境复核仍为 `not-run`。目标：人工确认的 `$frameworkRoot`；cwd 同该路径。已有脚本为 `.agents/tools/tests/test_workflow.py`，本轮新脚本为 `.agents/tools/tests/test_test_truth.py`；测试仅用合成临时夹具，不读取业务仓。
- 在获准验证后，可执行：

```powershell
Set-Location -LiteralPath $frameworkRoot
python -B -m unittest discover -s .agents/tools/tests -p 'test_*.py'
```

- 预期：已有事实工具语义保持；新解析器覆盖跳过/忽略失败、0测试、旧报告、聚合重复、坏XML、越界与TRX失败等行为。未执行本卡，不报测试数量或通过率。
- 规则效果另按 [框架维护](../document.md#框架维护) 在已有 `evaluation` 环境运行 core-stages；本轮不切分支、不创建评测环境、不运行模型。前后比较须固定宿主、模型、项目自身规范和工具，CodeGraph 单独对照；没有实际结果就不称提效。

## C08A 解析器新增判定（补充）

- 状态：运行结果见执行报告的第五轮记录。目标：`.agents/tools/tests/test_test_truth.py` 中以下合成用例：`test_same_name_in_different_modules_is_independent`、`test_byte_identical_copy_across_modules_is_still_blocked`、`test_declared_target_zero_case_beside_passing_target_is_blocked`、`test_declared_target_without_any_report_is_blocked_not_passed`、`test_declared_targets_with_no_reports_at_all_stay_not_run`。方法与 C08 相同（仅合成临时夹具，不读取业务仓）。
- 命令（获准验证后）：`python -B -m unittest discover -s .agents/tools/tests -p 'test_test_truth.py'`（与 C08 同一方式，仅限这一文件）；cwd 为父框架根目录。
- 预期：同模块零用例与有用例报告并存判 `blocked`；不同模块同名用例不因同名被阻断；同模块重复或字节相同副本判 `blocked`；声明的目标模块无报告判 `blocked`。未执行前不报数量。
- 人工复核点：同模块内同名用例仍判 `blocked`（保守）；跨模块同名已按模块区分，不需要人工改判。

## C09 扩展、升级与恢复场景

- 状态：`not-run`。目标：获准的父框架维护副本与人工明确的旧基线/新包位置，所有写入留在任务授权范围；不修改实际业务仓、全局配置，不自动下载/安装/切分支。
- 前提：依据 [升级步骤](../framework-evolution.md#发布与回退) 确认来源、范围与保留的原件/差异。当前没有待升级新包或真实新栈，以下是待执行的维护验收场景，不声称已演练。

| 场景 | 操作与断言 | 记录位置 |
| --- | --- | --- |
| 同栈新增仓 / 新架构 | 现有入口能复用；确有差异才补段或新入口，AGENTS有真实路由，未知栈不误套 | 维护任务事实/命令卡与新增证据 |
| 父目录搬迁、带空格路径、解压无Git | 用当前父目录解析所有本地入口/工具；历史D盘报告不可得仍能读已交付依据 | 文件/工具实际定位和限制，不把无Python称故障 |
| 升级有本地定制 | 原版/本地/新包三份比较；保留本地修改，重复内容只维护一处 | 人工合并清单、保留原件或可恢复差异 |
| 缺原始基线、并发冲突或上游删改入口 | 保留本地内容，列冲突与调用者；不能默认新版获胜或静默丢规则 | 冲突清单与未应用项 |
| 升级失败恢复 | 仅恢复本次父框架改动，先核对并发新内容；业务仓、本地名单/资料/证据和全局配置保持原状 | 逐文件恢复回执及验证状态 |
| 工具/规范停用 | 原引用迁到替代入口，有使用方则保留兼容入口；缺工具能人工回退或明确not-run/blocked | CHANGELOG、调用方及限制 |

不提供虚构的新包路径/版本或不存在的迁移脚本；真实升级任务有输入后再补具体命令。当前仅文档与模板落盘。

## C10 工具格式兼容

- 状态：`not-run`。目标：父框架只读解析器与维护者自建的合成报告/旧输出样例，不读取业务配置。调用方法沿用C02/C08。
- 预期：有效输入和输入错误均标识kind/格式/实现版本；无效输入counts为null且退出2，不能当作0测试通过；新增可选字段不破坏旧读取方，未知kind/format_version明确不支持。现有task-facts 1.0保持独立；解析器JSON不能直接传为事实文件。
- 用例/证据：`.agents/tools/tests/test_test_truth.py` 已补正常结果与CLI输入错误的契约用例；历史合成运行记录见执行报告，不代表业务或消费者兼容。旧格式读取方、未知格式拒绝和迁移前后结果需由未来实际消费者补兼容用例；当前不虚构已经存在的消费者或通用迁移器。
- 结果：实际执行时保存stdout/退出码/消费者版本及不兼容项，未执行保持not-run。业务覆盖、真实命令执行与升级效果仍须独立核对。

<a id="c11"></a>
## C11 续接、多仓协同与需求衔接（静态核对项，未运行）

- 状态：`not-run`。目标：维护者用一份脱敏的事实文件样例检查续接与多仓规则是否可执行；不读取业务仓。
- 方法（cwd 为父框架根目录）：
  1. `python .agents/tools/workflow.py validate '<样例路径>'` 与 `summary '<样例路径>'`，确认结构与 `facts_sha256`。
  2. `python .agents/tools/workflow.py snapshot --root . --rule <规则文件>`，与样例中的 `rule_snapshot` 人工比对 SHA-256。
  3. 构造提供方、消费方两个仓的 `repositories`，检查每仓的 delivery 与 checks 没有被合并。
  4. 修改样例中的一条需求编号，检查关联任务是否被标为“需复核”。
- 预期：ref 或报告 SHA 变化的证据降为“需重取”；缺 SHA 的检查为 `not-run`；未定契约写“待确认”；`validate` 不做 ref 比对，因此 ref 变化只能人工核对，不得写成工具已验证。
- 结果：未执行。记录位置：本卡所在的执行报告。
