# 进仓与文件保护

只在本次选中的工程和授权范围内使用。此页承载操作标准，栈入口只引用；授权、禁测和敏感数据边界继续引用 [POLICY](../POLICY.md)，不自行扩权。

## Ref 与活跃分支

1. 用户指定 ref / MR / 差异范围时先采用该范围；工作树有未提交修改时保留，不能为追“活跃”而切换、覆盖或 stash。只读其他 ref 用已有 Git 或已获准的只读接口。（[S01](context/stack-survey-evidence.md#s01)）
2. 进入业务仓先记录当前 HEAD / 分支，比较已有本地分支与缓存远程 ref 的最后提交时间；时间只给候选，不证明产品主线或唯一活跃线。未 fetch 的 ref 不是实时远端状态；不自动联网、fetch、切分支或重建索引。（[S01](context/stack-survey-evidence.md#s01)）
3. 指定 ref 缺规则、测试或工程文件时，说明与已知候选 ref 的差异；多个候选会改变结论且用户未定目标时，集中确认目标 ref。读不到测试不推导“无测试”。无 Git、离线或禁命令时使用已有证据并标分支探测 `not-run`，不以默认分支填空。（[S01](context/stack-survey-evidence.md#s01)、[S02](context/stack-survey-evidence.md#s02)）

## 入口与技术事实

拿到所选 ref 的文件列表后，按 `AGENTS.md → 相关 docs/ → README → CLAUDE/GEMINI` 选择真实存在的入口；不会命中的文件不试读。技术栈、依赖、SDK 与构建行为冲突时，以该 ref 的非敏感工程配置或报告已核实片段为事实依据，列出过时文档；不能用工程文件覆盖授权、安全红线或用户决策。（[S05](context/stack-survey-evidence.md#s05)）

识别清单后只读命中的 `stacks/` 入口及对应版本段。母版规范仅链接：它不是额外工程读取授权；未选中母版仓时可引用既有证据，不为补齐上下文自动读其他仓。（[S11](context/stack-survey-evidence.md#s11)）

## 编码与受控文件

- 目标文件读取前，用可读原始字节的文件接口检查 BOM、严格解码及原字节往返一致性；记录编码依据、BOM 和换行形式。ASCII 不能证明后续中文应使用 UTF-8；多个编码都能往返时列候选，依据工程约定或人工确认后再写。终端/API 乱码不是独立证明。（[S03](context/stack-survey-evidence.md#s03)）
- 写回保留已确认编码、BOM、原换行及末尾换行，避免格式化无关内容；工具只能写 UTF-8、原文件为 GBK 且无法无损保留时，暂停该文件写入并交人工处理。不得使用带替换字符的文本覆盖原件。（[S03](context/stack-survey-evidence.md#s03)）
- 写后回读原始字节并看局部 diff。出现整文件变化、乱码或非预期编码转换时停止扩大修改；只恢复自己本次造成的字节变动，不用 reset/checkout 覆盖他人修改。回读和人工比较不是运行测试通过。（[S03](context/stack-survey-evidence.md#s03)）
- `.csproj` 密文、MSB4024 或“根级数据无效”先区分路径/编码/受控格式，不直接重写 XML。先链接并遵循已知母版 [somnus AGENTS](http://192.168.0.242:8899/application/windows/somnus/-/blob/92d8e0bd/AGENTS.md#L5)；在获准的临时范围用 `git -C <repo> show HEAD:<path>` 取**原始字节**副本。PowerShell 文本重定向可能改编码，副本应以二进制 stdout 保存；确认 HEAD 就是选定版本且工作树改动不会遗漏，再按母版保留相对依赖并逐层构建。不是把单个临时 csproj 搬走后全量编译；仍不可读则 `blocked`，不绕过宿主控制。MSBuild 使用 `-t:` / `-p:`。（[S04](context/stack-survey-evidence.md#s04)）

不整文件读写可能含凭据的 POM、签名配置、Jenkinsfile、`.env` 等；需要版本/测试属性时复用报告的非敏感事实或由人工提供脱敏片段（R-11）。执行与验证结果记录在当前任务，不在通用规则里写固定的“本轮未执行”。

## 遗留构建前提

构建前只读探测本次目标需要的 JDK / Maven / Gradle / SDK、私有依赖源，以及打包/运行确实依赖的 Tomcat/WebLogic 或服务。只编译不需要连全部 Nacos/数据库/MQ；不得为“探活”向生产发送写请求、读取口令、自动下载依赖、启动服务或改配置。（[S06](context/stack-survey-evidence.md#s06)）

逐项记录环境、方法、时间与结果：未执行=`not-run`；已经证实缺工具/目标不通/版本不匹配=`blocked` 并停止对应构建。端口连通不等于依赖仓库鉴权或制品可取。禁测或缺环境时交 [验证命令卡](task-contract.md#验证命令卡)；恢复条件明确后再由获准人员操作，不循环空跑。（[S06](context/stack-survey-evidence.md#s06)）

## 地区模块隔离

改遗留 WAR 前列出 `目标地区 / 客户 → 目标分支 → 地区模块 → 共享模块 → 构建依赖 / profile → 人工回归范围`。未确认目标地区时，不启停 POM 注释、不切换 profile，也不把一地方案扩散到另一地。确需改共享模块时先列全受影响地区及本次授权，缺口集中确认；地区代码与共享代码不以目录相近自动合并。（[S06](context/stack-survey-evidence.md#s06)）

## 人工验证入口

所有探测、构建与脚本执行卡见 [验证卡](validation-cards/stack-adaptation.md)，卡片是候选前提；实际状态取自本次执行记录，资料中的命令不构成执行授权。
