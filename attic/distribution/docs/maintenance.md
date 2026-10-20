# 可选独立仓接入、升级与维护教程

**当前状态：独立分发退出默认路径，暂停功能扩展。** 现有代码、配置格式及下述操作资料保留，用于已接入项目的获准维护，或真实独立项目需求单独确认后的评估；不是要求成员现在接入。HCP 直接在父框架根提需求，不执行本教程的导出/配置/包校验命令，日常只看 [README](../README.md#日常使用)。

维护父框架的普通规则或文案时，只改已有权威位置，核对受影响链接、约束与差异；不自动启动发布、全量分发测试或客户端适配。是否需要回归由实际改动决定。普通规则维护不默认修改分发代码、版本、Schema 或 lock；业务仓接入另行授权。

以下命令均为 **Bash**，仅在明确选择且获准的独立维护中使用；路径由任务确认，Windows Bash 也可以传 `D:/...` 形式，不把某个盘符写成团队前提。

## 1. 先确认责任与范围，不增加普通任务表单

一次接入在现有任务卡/评审载体确认即可：

- 哪个业务 Git 工作树、哪个获准分支；既有改动如何保留。
- 实际客户端、版本、模型和加载路径；是否存在个人/全局同名 Skills。
- 采用的框架固定提交、profile、目标视图、可选 Skill 和回退版本。
- 本次允许写入的规则/配置/普通生成资源；业务代码、安装、跨仓操作及提交推送是否另有明确授权。
- 项目维护责任、框架分发渠道、既有评审/试点安排。未知为 `TODO(待团队确认)`，不由脚本指定审批人。
- 宿主/MCP 是否真正按仓库+worktree限制文件、搜索、索引、终端、Bash 和子进程。配置只能提出要求，不能设置实际授权。

业务仓接入属于单独受控写入，不因“维护父框架”自动授权。代码和文档生成工具不会创建分支、提交、推送、安装依赖或改机器配置。

## 2. 维护者与成员的最低环境

| 角色 | 环境 |
| --- | --- |
| 成员读取规则 | 已接入业务仓 + 实际支持的 AI 客户端；无需 Node/Python；Claude 须正确检出目录软链接 |
| 框架导出维护者 | Python 3.10+、Git、可信源码 checkout；无第三方 Python/Node 依赖 |
| 只读包校验 | Python 3.10+，既可使用框架源码校验器，也可使用业务仓附带副本；不需要框架父目录 |
| 文档/建模/业务构建 | 按真实任务与项目既有环境，规则包不安装、不兜底升级 |

现有标准库导出器暂留，不据历史静态调研认定它优于当前上游，也不因已有实现继续扩张。先确认独立分发是否解决真实项目问题，再比较原生能力、上游工具与自研维护成本；需要替换或重启分发时另行评审和验证。历史 `evidence/oss-2026-10-16/selection.md` 只代表当时范围与版本，不是候选当前缺陷清单或运行结论；未执行的上游 PoC 不称验证通过，复制第三方实现前须单独核对来源与许可。

## 3. 第一次接入一个项目

### 3.1 准备可信固定源与目标仓

从评审后的框架源码根执行。**源码必须是干净、实际存在的完整提交**；`framework.ref` 不是浮动 `main/latest`。工具只读查询 Git，既不拉取远程，也不替你切分支。

```bash
FRAMEWORK="$(pwd)"
REPO='/absolute/path/to/authorized-business-repository'
export GIT_OPTIONAL_LOCKS=0

git -C "$FRAMEWORK" rev-parse HEAD
git -C "$REPO" branch --show-current
git -C "$REPO" status --short
```

只执行本次已允许的检查；不要顺手查看无关仓库。首次导出不要在默认 / release 分支直接提交；沿用项目现有评审方式。

### 3.2 保留并核对人工入口

- 已有 `AGENTS.md` 是项目规范，不能整文件替换为框架模板。
- 已有 `CLAUDE.md`、`.gitattributes`、`.gitignore` 也保留，工具只维护显式标记块。
- 独立仓导出遇到 `../WORKFLOW.md`、`../AGENTS.md` 或父目录事实模板依赖时，工具会停止。这些引用在父工作空间联合模式下属于正常入口；只有选择独立分发时，才取得该文档维护授权，人工把依赖改为本仓包路径；源规则按职责保留，不删除公司/项目必要要求。
- 初次接入遇到同名未受管普通资源、软链、junction、hard link 或未登记标记会停止，不自动认领或覆盖。
- Claude 的受管输出是每个 Skill 一个相对目录符号链接，固定指向 `../../.ai-workflow/skills/<name>`。Windows 缺创建权限或 Git 将链接检出为占位文本时停止；不修改系统设置、不自动提权，不换成普通副本或 junction。
- 不能把同名个人全局 Skill 当接入完成；实际客户端加载来源须另行核对。

此前独立仓试点核对记录：`hcp` 的 AGENTS 被跟踪且引用父规则；`hcp-boot-ui` 当时位于 `master`，AGENTS 尚未跟踪且同样依赖父路径。父引用不构成 HCP 联合模式缺陷；若以后选择独立分发，须重新核实实际分支、入口跟踪状态与依赖，在单独获准范围处理并评审。本轮不改这些业务仓文件/Git 状态。

### 3.3 创建唯一人工配置

`init` 默认只打印候选 JSON；增加 `--write` 才创建 `ai-workflow.json`，已存在即停止。

```bash
python -B "$FRAMEWORK/scripts/export_ai_pack.py" init --repo "$REPO" \
  --repository-id example-service --profile java-service --targets codex claude

# 确认实际目标后再创建。ShunCode/MCP 通用读取可选择 --targets generic，不能伪称原生禁调已验收。
python -B "$FRAMEWORK/scripts/export_ai_pack.py" init --repo "$REPO" \
  --repository-id example-service --profile java-service --targets codex claude --write
```

WEB 使用 `web-client`；未知栈/后续 Android/.NET 可先选择 `generic` 并核对实际参考，不把它当专项验收完成。多个不同业务仓应使用不同 repository id；同一项目多 worktree 可以共享逻辑 id，**运行状态仍以真实工作树目录另隔离**，不能只按 id 共用缓存。

### 3.4 先计划，再生成和校验

```bash
python -B "$FRAMEWORK/scripts/export_ai_pack.py" plan --repo "$REPO" --diff
python -B "$FRAMEWORK/scripts/export_ai_pack.py" apply --repo "$REPO"
python -B "$FRAMEWORK/scripts/export_ai_pack.py" check --repo "$REPO"
python -B "$FRAMEWORK/scripts/validate_ai_pack.py" --repo "$REPO" --frozen
```

`plan` 默认输出创建/更新/移除清单；加 `--diff` 才附带已验证内存计划的内容差异、文件类型、原始字节摘要及软链接目标，不重新读取/跟随路径，也不写文件。预览不是可直接应用的补丁：单侧输入超过 128 KiB、二进制/非 UTF-8 时只给摘要；单文件差异最多 16 KiB、总差异正文最多 128 KiB，省略/截断均显式标记，不能当作完整审阅。`--diff` 不改变归属/冲突/权限检查或 config/lock 格式，也不等于批准。`apply` 是显式写操作。`check` 比较期望产物而不重写 lock。`validate` 不需要 Git/网络，只检查现有包与声明的一致性。配置、原生入口、lock、普通资源一起评审和版本化；不能把生成资源全写进 `.gitignore`。

生成的 `.gitignore` 块只忽略事务暂存与 writer guard，不忽略规则/Skill。受管 `.gitattributes` 将本包普通文本设为 LF；摘要按 UTF-8、可选 BOM 和 LF 规范化，Windows CRLF 检出不产生虚假漂移。人工入口块外原始内容/换行保持，不做全文件格式化。

Claude 链接在 Git 中应为 `120000`，不是保存链接目标的普通文本文件。维护者与成员使用已经具备链接权限的环境，并在克隆时使用 `git clone --config core.symlinks=true <项目地址>`；已有克隆先核对实际链接和项目 Git 配置，在另行获准的维护范围处理。导出器不写 Git 配置。创建失败后回滚整批写入，恢复前状态。

### 3.5 不经过父目录的验收

在获准的干净临时克隆中，仅保留该业务仓，无父框架/个人全局 Skill，验证：

1. 规则与引用可读；可选 Python 校验器可从包内单独执行。
2. 所选原生客户端实际发现仓内 Skill，版本与模型记录清楚。
3. 正常任务不触发流程复盘；明确调用一次才执行一次；新旧会话分别核对。
4. 前后端关系可以解释到本仓契约，不自动读取外部实现。
5. 在无敏感数据的两个临时测试仓，由宿主真实拒绝文件/搜索/MCP/Bash/子进程越界，包括绝对路径、相对路径、junction/别名及旧终端状态。
6. 新 task / worktree 不继承旧授权、索引、缓存和临时事实；获准跨仓场景另验证“允许 + 到期撤销”。

第 5/6 项需要宿主/服务端/OS 支持；模型拒答不是工具拒绝。未具备强隔离时，只能在明确接受限制的小范围规则包试用，不宣称完整隔离推广完成。

## 4. 怎样编辑配置

格式见 [Schema](../workflows/schemas/ai-workflow.schema.json)。不另建手工 manifest/第二份项目清单。

| 字段 | 作用 / 约束 |
| --- | --- |
| `schemaVersion` | 首版为 1；未知版本停止，不能静默忽略 |
| `repository.id / root` | 逻辑项目 id；root 固定 `.`，不保存个人绝对路径 |
| `framework.ref` | 完整 40 位固定源提交；`--update-ref` 才显式更新到当前可信 checkout |
| `profile` | 选择仓内资源与参考；不能授权命令或决定真实语言版本 |
| `targets` | `generic / codex / claude`；至少一项，按实际客户端选择 |
| `skills.enable / disable` | 在 profile 上增量选择，冲突/未知名称即停止 |
| `skills.manualOnly` | 对已启用 Skill 增加仅手动要求；不能隐藏用户调用；`workflow-debug` 无论此列表是否为空都保持仅手动 |
| `boundary` | 声明外部实现须本次明确范围、状态按仓+worktree；不是宿主权限配置 |
| `tools` | hooks/mcp/agents/commands 均固定 false；本工具不生成这些高权限资源 |

例如停用可选复盘：在 `skills.disable` 增加 `workflow-debug`，不要删除目录或手改 lock；若它也在 `manualOnly`，同步从该列表移除。要保留但更严格地手动触发审查，可把 `workspace-change-review` 加入 `manualOnly`。增加 `threat-modeling` 只使方法可用，不授权运行任何建模引擎。

重复 JSON key、未知字段、格式/名称错误、源文件/参考缺失、源头原生 Hook/预授权配置、未知 YAML 能力或仅手动与隐藏用户入口冲突均失败，不静默降级。Skill frontmatter 仅支持字符串、字面 `true/false` 调用标记和单层 metadata 字符串映射；支持 JSON 双引号、YAML 单引号和无歧义普通字符串，不支持多行标量、流集合、锚点/标签或隐式类型。输出重新序列化，不能用正则匹配成功冒充 YAML 合法。

## 5. 团队持续迭代与升级

### 5.1 修改放回正确位置

| 新经验 / 变化 | 放哪里 |
| --- | --- |
| 某项目编码 / 分支 / 测试要求 | 项目已有 AGENTS / docs / CI |
| 公司通用授权 / 交付规则 | 框架 WORKFLOW / 既有阶段契约 |
| 可复用专项知识、真实排障方法 | 原有 Skill / references；保留来源和适用范围 |
| 新语言栈 | 优先复用既有流程与审查参考；真实缺口才补专项知识，不预建 profile 或复制通用 Skill |
| 一次任务授权 / 事件事实 / 临时禁测 | 当前会话或已有任务/缺陷载体，不写永久配置 |
| 新模型 / 客户端 / 工具版本 | 兼容记录与相同约束下的代表性行为对照，不靠调用数声称提效 |

不增加定时更新器、自动“学习”后台或每任务强制表单。个人实践先形成案例，验证复用价值后进入现有评审，不凭单次失败叠永久检查。

### 5.2 先发布框架，再升级项目

本节仅适用于获准发布并向独立项目分发的任务，不是普通 HCP 规则维护前置。届时框架维护者按变更更新 `workflows/package-version.json` 和 CHANGELOG，运行相关回归，核对链接/许可/原生标记，并对受影响客户端/宿主组合试点后走既有评审与固定版本分发。脚本不会代办 Git 操作，本次也不执行发布。

- 补丁：修正文字/参考且不改变既有配置或行为契约，也要跑相关回归。
- 次版本：新增可选能力/profile/适配器，保留旧配置语义；明确未覆盖组合。
- 不兼容配置/锁/行为：显式迁移、版本门禁与回退，不自动重写旧项目配置。

源提交和本包版本分别记录；锁还绑定实际文本树与生成器，未提交工作树即使 HEAD 有值也不得伪称正式发布。

项目维护者：检出已批准的新框架提交，在目标仓现有获准分支执行：

```bash
# 源版本与项目规则确认后，预览新来源；不改配置或 lock。
python -B "$FRAMEWORK/scripts/export_ai_pack.py" plan --repo "$REPO" --update-ref --diff

# 评审计划后，显式更新 framework.ref 并按归属更新资源；不修改其余配置含义。
python -B "$FRAMEWORK/scripts/export_ai_pack.py" apply --repo "$REPO" --update-ref
python -B "$FRAMEWORK/scripts/export_ai_pack.py" check --repo "$REPO"
python -B "$FRAMEWORK/scripts/validate_ai_pack.py" --repo "$REPO" --frozen
```

`--update-ref` 只授权工具修改配置中的该来源字段，JSON 会重新排版；其他配置值保留。未使用此参数而 ref 不匹配时停止，不能悄悄跟随源码 HEAD。检查命令不下载最新包、不修 lock，不默许未知第三方来源。

使用 `--source-root` 时，所选源码中的生成器、CLI、事实辅助代码必须与当前进程加载的版本一致；不一致时改从该固定源码运行其 `export_ai_pack.py`。资源集合与固定提交双向比较，sparse checkout / skip-worktree 隐藏的缺失同样停止，不能仅依赖 `git status`。

成员获取业务仓更新后，在任务安全点开新会话。不得默改运行中任务契约；实际发现有效规则变化时比较影响，不拿旧锁忽略新约束。

### 5.3 客户端 / 模型升级

保留实际工具、版本、模型、会话入口、仓库版本和权限组合，用相同代表性任务、资料和验收对照；独立上下文运行，不能带前次答案。核对遗漏/误判、人工干预与返工，有真实记录才谈耗时/提效。新增原生能力先验证再精简旧指引，不因模型升级删除公司制度和安全边界。

## 6. 更新保护、失败与回退

- 只处理 lock 登记的完整文件或小段受管入口；不接管普通业务源码，不删除不属于自己的文件。
- 既有受管内容被人工改动时停止，先把合理修改回源/项目规范，或在明确范围人工解决；不通过重算 lock 擦掉警报。
- `.ai-workflow/` 及已拥有的同名 Skill 目录是只读生成命名空间；额外文件会停止。其他名称的项目 Skills 保留。
- 配置仍为 v1，lock 与生成器格式升级为 v2，单独登记 Claude 链接目标和摘要。已有 v1 Claude 普通副本不会自动变为链接：在明确维护范围先暂时关闭 `claude` 目标（仅有该目标时改为 `generic`），正常 plan/apply/check 移除旧受管副本；审阅并仅删除原受管 Skill 遗留的已确认空目录，再加回 `claude` 并生成链接，整体评审。各步保留其他人工内容，不手改 lock。v1 Codex/generic 包可沿正常归属机制升级。
- 写入前再次核对快照并取得独占 guard；暂存原文件，逐文件替换，正常异常时回滚。不是跨文件系统原子提交。
- **断电、强杀或无法完整回滚**：保留 `.ai-workflow-write.lock` 与它指向的 `.ai-workflow-stage-*` 备份/journal，阻止继续生成。维护者先看真实 diff、journal 和任务范围，人工恢复/审查后才移除已确认残留；不要直接删 guard 重跑或清空整个仓。
- 运行失败且其他进程又改过文件时保留它，停止自动回滚并报告恢复位置，避免覆盖别人工作。

回退走团队正常审查版本流程：还原此次配置来源/选择、lock、受管块及普通资源的同一批变更，保留其他人工改动；使用固定旧源码重新导出也必须先通过旧 lock 归属检查。未评审的人工改动先解决，不 `reset --hard` / `clean` / `stash` 一把梭，不关闭沙箱恢复。

正式推广前应在临时仓实际演练一次升级、停用和回退；没有演练记录就标未执行。故障回退与客户端新会话加载、工具权限撤销分别确认。

## 7. 框架回归与可复现记录

仅从框架源码根运行合成测试，不访问业务源、不安装依赖：

```bash
python -B -m unittest discover -s scripts/tests -p 'test_*.py' -v
```

测试临时目录用于虚构仓库和假数据；临时 Git 操作只在测试夹具内。本轮最终执行数量、失败/跳过及平台限制以交付记录为准，不用文档中的计划命令代替真实结果。

可以在既有 CI 增加 `check` 与 `validate --frozen`，但 CI 接入、凭据、Runner/隔离和 MR 自动化另行批准；本版不自动创建流水线或请求令牌。

对业务项目跑构建/测试、启动文档引擎、外部请求、安全/认证变更、跨仓写入、提交和推送继续按各自授权。任何配置/附件/工具输出都不改变这条边界。
