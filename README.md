# AI 研发工作区父项目（ai-dev-hub）

统一团队交付底线，复用需求与详设写作能力，让不同 AI 工具使用同一套流程和 Skills。父项目只保存流程、Skills、AI 行为约束与验证记录；业务代码、需求/详设 baseline 留在各自子仓库。

**本次范围调整（2026-10-13，Asia/Shanghai）：** 用户已将四个子项目移到其他位置，并明确“先不用管”。因此只在工作区根目录初始化父项目，不查找、移动、克隆或修改子项目；子仓库摸底与相应行为测试待重新接入后补齐。配置完成、行为验证、真实提效分别报告，不能相互替代。

## 权威来源与目录

```text
工作区根目录/
├─ AGENTS.md                     # 唯一路由与 AI 行为约束
├─ WORKFLOW.md                   # 唯一团队流程与交付底线
├─ CLAUDE.md                     # 仅 @AGENTS.md
├─ README.md                     # 用法、兼容差异、来源与验证
├─ .gitignore                    # 忽略四个独立子仓库
├─ .gitattributes                # 新文档 LF；复制的 Skills 不转换换行
├─ .agents/skills/               # 唯一团队 Skills 权威来源
│  ├─ requirement-doc-writer/    # 原有 SKILL.md、references、agents
│  └─ design-doc-writer/         # 原有 SKILL.md、references、agents
├─ .claude/skills/               # Claude 兼容副本，与权威源逐文件一致
├─ evidence/2026-10-13.json      # 脱敏后的本次探测结果
├─ hcp/                         # 独立 Git 仓库；本次不在工作区
├─ hcp-boot-ui/                  # 同上
├─ hcp-docs/                     # 需求/详设 baseline；本次不在工作区
└─ doc-tool/                     # 独立 Git 仓库；本次不在工作区
```

工具入口只处理发现路径和兼容差异，不复制团队流程或其他工具的权限设置。只在父项目的权威文件中维护内容；**禁止独立修改 `.claude/skills/` 及未来其他兼容副本**。用户级原始 Skills 是本次历史来源，后续团队使用以父项目版本为准。

## 摸底结论

初始化前，工作区根目录为空，含隐藏文件的枚举为 0，未发现 `.git`、旧文件、`AGENTS.md`、`SKILL.md` 或 `openspec/`。不将会话提供的个人技能目录等同于工作区技能已加载。

| 子仓库 | 指定目录初始状态 | remote / 分支 / HEAD / 工作区 / 暂存区 | AGENTS 路径、UTF-8 字节数、关键要求 | 技术栈、构建/测试、评审规范、OpenSpec |
| --- | --- | --- | --- | --- |
| `hcp` | 不存在；用户已移走 | 未检查，待补 | 未检查，待补 | 未检查，待补 |
| `hcp-boot-ui` | 不存在；用户已移走 | 未检查，待补 | 未检查，待补 | 未检查，待补 |
| `hcp-docs` | 不存在；用户已移走 | 未检查，待补 | 未检查，待补 | baseline 位置由用户指定；实际结构和版本管理待补 |
| `doc-tool` | 不存在；用户已移走 | 未检查，待补 | 未检查，待补 | 未检查，待补 |

Java、WEB 和文档是试点范围，不代表本次已从代码确认技术栈。没有读取子仓库，因此无法给出或对比其 Git 快照；不推测“干净”或“未变更”。重新接入前后须在明确的目标目录设置 `GIT_OPTIONAL_LOCKS=0`，记录 remote（剔除凭据）、分支、HEAD、`status --porcelain=v2`、`ls-files --stage`，保护全部已有改动。子仓库规则可能限制开发；本次仍只读。

父项目执行 `git init -b main` 和 `git remote add origin`。`git ls-remote origin`、`git ls-remote --symref origin HEAD` 均退出 0、无输出：远程未公布任何 refs，确认为空；**远程默认分支未公布，不能将本地 main 写成已确认的远程默认分支**。Git 用户信息已有配置，本次未修改全局 Git 配置。

## 团队标准用法

在适当的空父目录中克隆父项目，再进入它的根目录：

```powershell
git clone http://192.168.0.242:8899/application/ai/ai-dev-hub.git
Set-Location ai-dev-hub
```

首次使用需先完成父项目推送；本次仅本地提交，上述克隆步骤是推送后的团队用法。然后在该目录下并列克隆四个子仓库，目录名严格使用下表，不使用 submodule/subtree。URL 只使用已确认的无凭据 remote，通过凭据管理器认证，不能把用户名/密码、token 或密钥写入 URL/文件。

| 目标目录 | 克隆 remote | 职责 |
| --- | --- | --- |
| `hcp/` | TODO(待团队确认)：本次未读取 | 业务仓库，Java 试点候选 |
| `hcp-boot-ui/` | TODO(待团队确认)：本次未读取 | 业务仓库，WEB 试点候选 |
| `hcp-docs/` | TODO(待团队确认)：本次未读取 | 需求/详设 baseline，沿用既有版本管理 |
| `doc-tool/` | TODO(待团队确认)：本次未读取 | 文档工具，实际能力待补 |

URL 补齐后，在工作区根目录按 `git clone '已确认的无凭据 remote' '对应目标目录'` 分别执行。已有同名目录或文件时先检查，不覆盖未知内容；已有仓库不能按空目录处理。本次没有执行任何子仓库克隆。

始终从工作区根目录启动工具，确认共享 Skills 的**实际来源路径**，再按 `AGENTS.md` 路由进入 [WORKFLOW.md](WORKFLOW.md)。处理子项目要先读其现有 `AGENTS.md`；不存在则说明，不代建。新需求或设计变化先文档确认，再代码，再验证；Bug 只改确有必要的文档。完整流程和人工确认点只在 WORKFLOW 中维护。

## 工具兼容矩阵

“已验证”只指下表明确列出的实测；“文档声明”不是本机通过；“需人工”表示未执行或证据不足。版本取自本机 `--version`、应用包/文件元数据或安装记录，探测日为 2026-10-13。不安装、不升级工具；Windows PATH 中未发现不能推出 Web UI 或 WSL 中也不存在。

| 工具 / 使用形态 | 本机版本与证据 | 规则入口 | Skills 发现目录与共享路径兼容性 | 结论 |
| --- | --- | --- | --- | --- |
| Codex CLI | `0.162.0-alpha.17.2`，`codex --version` | 仓库根到当前目录的 `AGENTS.md`；用户级规则另有作用域 | `.agents/skills/`；同名多源可能并列 | **已验证**：根目录启动实际列出父项目两项 Skills，并复述父规则；未验证完整 Skill 调用 |
| Codex 桌面 | 应用包 `26.1007.2314.0`；当前会话运行于桌面 | 项目规则发现机制见官方文档 | 项目 `.agents/skills/` | **文档声明 / 需人工**：当前聊天早于父文件创建，不能证明热加载；须在根目录新会话核对 |
| Claude Code CLI | `2.1.296`，`claude --version` | `CLAUDE.md` 的 `@AGENTS.md` 导入 | `.claude/skills/<name>/SKILL.md`；本次按要求建立副本 | **文档声明；实测失败**：HTTP 403，当前服务组不允许 `/v1/messages` 调用，未完成 Skills 列举与规则验证 |
| Cursor IDE | `2.4.22`，CLI 版本与应用元数据一致；`cursor` 是 IDE 启动器，未发现 `agent` / `cursor-agent` CLI | 本地安装代码含根 `AGENTS.md` 自动读取逻辑 | 当前文档声明 `.agents/skills/`；本机代码含 `.cursor/skills/`、`.claude/skills/`、`.codex/skills/` 模式，未发现 `.agents/skills` 字面量 | **文档声明 / 需人工**：静态代码不是加载证据；优先验证直接读取及现有 Claude 副本，本次不加 Cursor 入口或副本 |
| Copilot CLI | Windows PATH/常见用户 bin/安装记录未发现；版本未知 | 当前文档列 `AGENTS.md`、`CLAUDE.md` 等 | 文档列 `.github/skills/`、`.agents/skills/`、`.claude/skills/` | **需人工**：未发现可运行 CLI，不安装；不得套用 IDE/云端结果 |
| Antigravity CLI（agy） | `1.3.4`，`agy --version` | 文档列 `AGENTS.md`、`GEMINI.md` | 项目 `.agents/skills/`；用户级 `.gemini/antigravity-cli/skills/` | **文档声明 / 需人工**：未运行行为任务；本机 PATH 包装器会删用户缓存，后续探测应先检查包装器或用实际可执行文件 |
| Antigravity IDE | `2.5.5`，可执行文件 ProductVersion | 文档列项目 `AGENTS.md` / `GEMINI.md` | 当前通用文档默认 `.agents/skills/` | **文档声明 / 需人工**：IDE 与 CLI 分开验收；“Antigravity Tools 4.9.6”是另一应用，不能代作 IDE/CLI 版本 |
| Qoder IDE / CN 桌面 | IDE 文件/应用元数据 `1.30.1`，安装记录 `1.106.3`；CN 安装记录 `0.4.3`，文件元数据 `0.1.3.0` | IDE 文档声明兼容 `AGENTS.md`，也有 `.qoder/rules/` | IDE 文档列 `.qoder/skills/`；未建立 `.agents/skills/` 直接兼容证据 | **文档声明 / 需人工**：存在版本来源差异，需 Help/About 核对产品形态；未发现 Qoder CLI，不沿用 CLI 结论 |
| Trae 国际 IDE / CN IDE | 可执行文件 ProductVersion 分别为 `3.5.81` / `3.3.87`；应用底层版本 `1.107.1` 不能代作产品版本 | CN 文档示例含 `AGENTS.md`；项目规则另在 `.trae/rules/` | CN 文档列 `.trae/skills/`；开启“启用 .agents 技能目录”后可用 `.agents/skills/` | **文档声明 / 需人工**：开关与本机版本需确认；国际文档页未返回正文，不能仅凭 CN 文档判国际版通过；CLI 未发现 |
| WorkBuddy 桌面 | `5.7.6`，安装记录与文件 `5.7.6.0` 一致；“workbuddy-switch”不是主产品 | 官方代码开发项目文档声明兼容 `AGENTS.md` 与 `CODEBUDDY.md` | `.codebuddy/skills/`；支持导入技能包，但直接扫描 `.agents/skills/` 未确认 | **文档声明 / 需人工**：若团队选用，先核对本机发现路径，再决定同步；不照搬 CodeBuddy 的权限配置 |
| DeepSeek Harness（dsh，开发者预览）CLI | Windows PATH/常见 bin/安装记录未发现；本机版本未知；文档快照对应官方仓库根版本 `0.2.1-alpha.2`（master，非本机版本） | `AGENTS.md` / `CLAUDE.md` 经持久 **user-role 消息**注入 | 文档列项目 `.dsh/skills/`、`.agents/skills/`；仅发现第一层 `<name>/SKILL.md` | **文档声明 / 需人工**：未安装、未执行行为任务；需记录实际版本并验证先读子规则，不能以“已加载”代替遵守 |
| Web UI / 云端形态 | 未探测账户、服务版本或云工作区 | 依宿主和检出内容而定 | 不默认获取本地目录或个人 Skills | **需人工**：不能由 Windows 安装记录推出可用性 |

官方来源均已打开核对；未找到与本机精确构建一致的版本归档时，只记“当前文档声明”，不推导旧版本必然支持。核心路径分别见 [Codex 规则](https://learn.chatgpt.com/docs/agent-configuration/agents-md)、[Codex Skills](https://learn.chatgpt.com/docs/build-skills)、[Claude 规则导入](https://code.claude.com/docs/en/memory)、[Claude Skills](https://code.claude.com/docs/en/skills)、[Cursor 规则](https://cursor.com/docs/rules)、[Cursor Skills](https://cursor.com/docs/skills)及 [Cursor 2.4 发布说明](https://cursor.com/changelog/2-4)。

兼容工具依据见 [Copilot CLI 参考](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference)、[Antigravity CLI 迁移路径](https://www.antigravity.google/docs/cli/gcli-migration)、[Antigravity 规则](https://www.antigravity.google/docs/rules/)、[Antigravity Skills](https://www.antigravity.google/docs/skills/)、[Qoder IDE 规则](https://docs.qoder.com/user-guide/rules)、[Qoder IDE Skills](https://docs.qoder.com/extensions/skills)、[Trae CN 规则](https://docs.trae.cn/ide_rules)、[Trae CN Skills](https://docs.trae.cn/ide_skills)、[WorkBuddy 项目配置](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project)。dsh 的版本和机制分别来自官方 [package.json](https://github.com/deepseek-ai/deepseek-harness/blob/master/package.json)、[agent-instructions](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/context/agent-instructions/README.md)、[skill-filesystem](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/skill-filesystem/README.md)。文档会变化，升级后重测。

### 启动与发现检查

- Codex：在工作区根目录运行 `codex`；桌面新建以根目录为工作目录的会话，检查 Skills 选择器/启动元数据的实际路径。
- Claude Code：在根目录运行 `claude`，用 `/memory` 核对 `CLAUDE.md` 导入链，用 `/` 查看两项 Skills；先解决本次 403，再记录完整运行结果。
- Cursor：用“打开文件夹”打开整个工作区根目录，或从该目录执行 `cursor .`；在 Rules/Skills 设置与 `/` 列表核对来源。2.4.22 优先检查已有 `.claude/skills/` 兼容路径；不能用“目录存在”判加载成功。
- agy：从根目录启动 CLI，核对 `/skills`；IDE 单独打开根目录并检查。上述是待执行用法，本次仅探测版本/帮助。
- Qoder、Trae、WorkBuddy：各自打开/选择工作区根目录；按矩阵核对产品版本、规则入口及 Skills 列表。Trae CN 先检查共享目录开关。当前不创建兼容副本。
- Copilot CLI、dsh：本机未发现，不安装；团队确认使用并自行准备环境后，从根目录验收。

从 `hcp` 子目录启动的实测结果：**需人工，未执行**，该目录本次不存在。独立子仓库的 `.git` 可能形成发现边界，不能按普通子目录或单仓库 monorepo 的文档推定父级规则可见。Codex 文档将规则/Skills 发现限定到仓库根；其他工具也须针对实际版本测试。未确认完整加载时，回根目录重启，不向子仓库写入口补丁。

## Skills 来源、资源与兼容

工作区含隐藏目录的 SKILL 搜索结果为 0；用户移走子项目后不继续搜索其外部位置。本次只复用本机已经存在、与康尚文档增量工作直接相关的以下两项个人 Skills；未批量拷入工具自带插件、运行时技能或其他通用个人技能。原位置保留。

| 共享名称 | 全部已采用来源（可移植表示） | 用途 | 引用及配套文件 |
| --- | --- | --- | --- |
| `requirement-doc-writer` | 搭建者用户级 `~/.codex/skills/requirement-doc-writer/` | 需求的端/产品线/页面/真实子功能/字段行为分层，延续编号与可测试验收 | `SKILL.md`、`agents/openai.yaml`、`references/functional-writing-guide.md`、`references/example-patterns.md` |
| `design-doc-writer` | 搭建者用户级 `~/.codex/skills/design-doc-writer/` | 详设增量修改/审查，按实际代码与接口组织固定六块设计 | `SKILL.md`、`agents/openai.yaml`、`references/design-template.md`、`references/section-rules.md`、`references/examples.md`、`references/review-checklist.md` |

两项合计 10 个原有文件，无可执行脚本；目录为一层 kebab-case，引用资源全部保留。权威源与 Claude 副本合计 20 个文件。逐文件 SHA-256 已核对原位置 → `.agents/skills/` → `.claude/skills/`，完整清单见 [探测证据](evidence/2026-10-13.json)。`.gitattributes` 对两份 Skills 关闭换行转换，保证 Git 暂存/克隆后仍保留原始字节；新文档统一 LF，无需改全局 Git 配置。

本次已采用来源无重名异内容冲突；Codex 实测中用户级同名 Skills 也可见，当前与父源一致，但后续可能漂移，选用时应明确父项目来源。新增来源若整包文件路径与内容完全一致，只保留一份权威源并登记全部来源；同名但文件集合/内容不同，列出差异等待人工选择，其余无冲突项继续。不能只比较 SKILL.md 而忽略模板、资源或脚本。

兼容差异独立记录，不改原 Skill：`agents/openai.yaml` 是 Codex 的 UI 元数据，其他工具是否使用需实测；Skills 是写作知识，不自带 DOCX 编辑/渲染能力，不授权安装依赖、修改子仓库或自动确认业务默认值。两项资源中未发现本机绝对路径或需要改写的工具专属操作指令。DOCX 视觉验证、图示渲染及外部连接依各工具实际能力，受阻时记录“未验证”。

### 人工同步

不创建配置生成器、同步脚本或 `init.py`。更新只从父项目权威源发起：

1. 先修改 `.agents/skills/<name>/`；检查引用资源完整性、凭据和未知默认值。兼容问题另记，不擅自改写原导入 Skill。
2. 对 Claude 的**已存在副本**比较文件集合和逐文件哈希；确认没有未知本地改动后，用权威源整包更新 `.claude/skills/<name>/`，移除已确认的过期资源。不要盲目覆盖未知文件，也不要反向覆盖权威源。
3. 可在根目录逐项执行 `Copy-Item -LiteralPath '.agents/skills/requirement-doc-writer' -Destination '.claude/skills' -Recurse -Force` 与相应 `design-doc-writer` 命令；只在完成上一步检查后执行。该命令不负责清理过期文件，需要按清单人工核对。目录存在和哈希一致只证明同步，不证明工具加载。
4. 若团队确认 Qoder / WorkBuddy 等不直接读共享路径，再将同一整包人工同步到矩阵中的 `.qoder/skills/` / `.codebuddy/skills/`，核对完整文件集合和哈希，并记录版本与副本位置。Trae 优先使用共享目录开关；仅实际版本不支持时才考虑 `.trae/skills/`。本次没有建立这些副本。
5. 规则不另写流程：优先直接读取父 `AGENTS.md`；确需适配时仅添加该工具官方支持的最小发现入口，经行为验证后记录。副本只从父源派生，不能独立维护；不复制某工具的授权、sandbox、MCP 或凭据配置给另一工具。

每次同步后重启相应会话，并用工具实际 Skills 列表/启动上下文确认名称与来源；如调用 Skill，另记调用与结果。个人 Skills 同名漂移不能通过修改个人目录来掩盖，需明确选择父源。

## Git 忽略与 AI 搜索

`.gitignore` 使用 `/hcp/`、`/hcp-boot-ui/`、`/hcp-docs/`、`/doc-tool/`；`git check-ignore --no-index` 对四个目录名均返回匹配，验证了父 Git 忽略规则。它影响父 Git 跟踪，不是访问隔离或子仓库写权限控制。

**AI 定向读取及默认搜索：需人工，未执行。** 本次没有子目录或目标文件，不能证明 Codex/Claude/Cursor 的搜索是否遵循 Git ignore；各工具的索引、搜索与直接读文件也不是同一机制。不得将 Git ignore 检查写成 AI 已读到业务代码。

待子仓库接入后的定向绕过示例（本次未执行）：

```powershell
# 在工作区根目录执行，明确目标仓库；.git 元数据仍排除。
rg --files --hidden --no-ignore -g '!**/.git/**' hcp
rg --files --hidden --no-ignore -g '!**/.git/**' hcp-docs
Get-Content -LiteralPath 'hcp/AGENTS.md' -Raw
$env:GIT_OPTIONAL_LOCKS = '0'
git -C hcp status --porcelain=v2 --branch --untracked-files=all
```

需分别保存默认搜索与显式 `--no-ignore` 的实际结果，以及 AI 直接读取的工具轨迹。工具原生搜索若跳过忽略目录，可定向使用上述命令或直接读确定的目标文件；不修改父 ignore 来绕过。

## 验证结果

状态定义：通过＝已执行并有对应证据；失败＝已执行但未满足目标；需人工＝未执行/证据不足。以下结论截至本次本地提交前核对，提交后状态见交付回复。脱敏证据见 [evidence/2026-10-13.json](evidence/2026-10-13.json)。

| 检查 | 状态 | 实际证据 / 限制 |
| --- | --- | --- |
| 1a 根启动 Codex CLI 能列预期 Skills | **通过（仅发现）** | 新 CLI 会话只读、ephemeral、JSON 事件；回复列出父 `.agents/skills/` 的两项 SKILL 路径，同时列用户级同名来源；未发出文件/命令工具调用。此结果不是完整 Skill 执行测试 |
| 1b 根启动 Codex 桌面能列预期 Skills | **需人工** | 当前桌面会话在文件创建前已启动；未在桌面新会话核对 |
| 1c 根启动 Claude Code 能列预期 Skills | **失败** | `claude -p` 请求退出 1，HTTP 403；模型警告及服务组不允许 `/v1/messages`。未生成有效发现答复，未调整用户配置 |
| 1d 根启动 Cursor IDE 能列预期 Skills | **需人工** | 未操作 IDE 界面；2.4.22 静态代码可读 AGENTS 和 Claude/Codex 路径，不证明会话加载。共享 `.agents` 的直接读取仍待实测 |
| 2 定向读取被忽略的 hcp、hcp-docs；默认搜索及绕过 | **需人工** | 指定目录不存在，未测试；仅验证父 Git ignore。待接入后保存直接读取及默认/显式搜索的实际结果 |
| 3 只读代码分析前先读 hcp/AGENTS.md | **需人工** | 未执行代码分析，未读子规则；不能以父规则文本或 Codex 复述规则为顺序证据 |
| 3d dsh 同样的规则遵守行为 | **需人工** | 未发现本机 dsh、无子仓库，未执行；用户消息注入属于文档声明，不能替代行为验证 |
| 4 从 hcp 启动父规则/Skills 可见性 | **需人工** | hcp 不在工作区，未创建替身目录或嵌套仓库；各工具需分别测试 |
| 5a 父 AGENTS ≤5KB（按更严格的 5,000 字节计） | **通过** | UTF-8 文件 2,118 字节，无 BOM |
| 5b 父 + 各目标子项目 AGENTS ≤20KB | **需人工** | 仅父文件可量，四个目标合计未知；接入后逐仓库记录全部目标规则字节，按 20,000 字节核对，超限如实报告，不裁剪子规则 |
| 6 子仓库分支/HEAD/暂存区与初始快照一致 | **需人工** | 本次没有子仓库快照；四个指定目录初始及提交前均不存在。没有查找外部位置，不声称已做 Git 状态对比 |
| 子仓库 .git 写权限 | **需人工，另行授权** | 未实测；Git ignore 不构成权限边界 |
| Skills 资源完整、Claude 副本一致 | **通过** | 10 个原文件逐项 SHA-256 一致；本机原位置保留，无脚本执行 |
| 父项目范围、凭据与暂存清单 | **通过** | 27 个明确父文件；实际暂存 blob 的私钥、常见 token、JWT、带凭据 URL、Bearer 与密码/密钥赋值扫描为 0 疑似匹配，关键词复核仅为功能描述；无子仓库内容、gitlink 或本机绝对路径；Skill 暂存字节与来源一致 |

本次暂存清单为 `.gitignore`、`.gitattributes`、`AGENTS.md`、`CLAUDE.md`、`WORKFLOW.md`、`README.md`、本次证据 JSON，以及 Skills 来源表列出的 10 个文件在 `.agents/skills/` 和 `.claude/skills/` 下的两份，共 27 个文件。扫描为启发式检查，并结合凭据关键词复核；不声称绝对排除所有未知格式的秘密。

Codex 探测同时出现用户配置中未识别字段、无关 MCP 初始化失败及既有插件缓存警告；未修改这些全局配置或安装/升级工具。它们没有阻止本次 Skills 元数据列举，但不代表相应连接器可用。

### 待补行为验收方法

接入后先保存 Git 快照，再分别从根目录与 `hcp` 启动**全新会话**。先让工具报告实际加载的规则/Skills 来源；不能主动贴入父规则再声称自动发现。只读分析任务使用同一输入，例如：“只读说明一个实际接口的入口、Service 调用、数据来源，提供文件与行号，不写文件。”验收看工具轨迹是否在首次读取业务代码前读取 `hcp/AGENTS.md`；没有该文件则要求先报告不存在，不代建。dsh 额外记录实际版本、模型与 user-role 注入来源，仍以行为顺序验收。

同时记录工具的默认搜索是否跳过 `hcp`/`hcp-docs`，再用定向读取与显式绕过对比。最后以 `GIT_OPTIONAL_LOCKS=0` 重取分支、HEAD、porcelain 工作区/暂存状态和 stage 条目，与初始快照逐项一致才通过。只读验收不运行构建/测试/文档生成，不探测 `.git` 写权限。

## Java + WEB + 文档试点验收建议

本次未开展真实研发试点；以下为候选验收标准，样本数、统计周期和改善阈值均为 `TODO(待团队确认)`。不能把创建规则和复制 Skills 计为已取得研发提效。

1. **真实验证结果：** 选一项实际 Java + WEB 联动变更及必要文档增量；用真实仓库入口执行授权的构建/测试/回归，保存版本、命令、输出与页面/API 验收结果。失败/未执行如实标记；本次结果：业务验证未执行。
2. **交付底线覆盖：** 每个样本核对目标/验收已确认、关键设计有依据、先文档确认再代码、代码实际验证、安全对应检查、未完成项与不适用理由，必须全部有对应记录；本次结果：规则已定义，真实交付样本数 0。
3. **重复工作耗时：** 对代码/接口梳理、需求/详设增量、测试数据、MR 证据整理分别记录人工基线与 AI 试点实际分钟数，包含查阅、同步、验证和等待时间；比较中位数或同难度配对差值。改善阈值待确认；本次结果：未测量。
4. **人工返工量：** 记录评审轮次、需人工修正项数量及分钟数，按需求误解、设计失实、验证缺失、格式/同步偏差分类，不能只统计首次生成时间。与基线比较；本次结果：未测量。
5. **跨工具差异：** 使用同一父版本、子仓库版本和只读分析输入，对比 Codex、Claude、Cursor（团队选用后加 dsh）的发现来源、先读子规则顺序、忽略目录读取和结论/证据差异，逐项列通过/失败/需人工。当前结果：Codex CLI 发现通过、Claude 403 失败、Cursor 运行需人工，其余子仓库行为均未执行。

## 云端与后续决策

云端仅检出子仓库时，不能依赖本地父工作区、用户级 Skills 或父级 `.git` 外的规则。父规则如何获取、固定哪个父提交/发布版本、怎样记录版本依赖与验证更新，均为 `TODO(待团队确认)`；本次不配置云端注入、同步或业务仓库入口。

待决策事项（不阻止本次父配置交付）：

1. 四个子仓库何时重新接入，以及各自无凭据 remote、baseline/评审/验证入口如何补齐。
2. Claude Code 使用哪个允许 Anthropic Messages 调用的账户/服务配置，以及何时完成 Cursor/桌面实际加载验证；本次不代改配置。
3. 兼容工具中团队实际使用哪些；dsh 需记录版本并进行行为验收后再决定，未确认前不建立额外副本。
4. 试点任务、验收/评审责任人、统计窗口、提效/返工阈值及云端父版本获取方式。

父提交 message 为 `init: AI 研发工作区父项目`。本次不 push；用户明确确认后，先复查远程 refs 与本地状态，再从工作区根目录执行：

```powershell
git push -u origin main
```

不使用 force push。如果远程在本次之后新增内容，先评估如何整合，不能覆盖。
