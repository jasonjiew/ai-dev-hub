# ai-dev-hub

团队 AI 研发工作区父项目，集中管理研发流程、AI 行为约束和共享 Skills。业务代码与需求/详设 baseline 由独立子仓库维护。

## 快速开始

维护者发布父项目后，新成员在选定父目录中克隆：

```powershell
git clone http://192.168.0.242:8899/application/ai/ai-dev-hub.git
Set-Location ai-dev-hub
```

已有工作区直接从根目录启动工具。克隆前检查同名目标；认证信息通过凭据管理器提供，不写入 URL 或共享文件。

| 工具 | 启动方式 |
| --- | --- |
| Codex CLI | 根目录执行 `codex` |
| Claude Code | 根目录执行 `claude` |
| Cursor IDE | 根目录执行 `cursor .` |
| 桌面及其他 IDE | 将工作区根目录设为项目或会话目录 |

新会话应核对父 `AGENTS.md` 与 Skills 的实际来源。目录存在不等于已加载；从子目录启动且未确认父内容完整时，返回根目录重启。

### 子仓库接入

四个独立仓库在根目录下并列放置，不使用 submodule/subtree。remote 确认后再克隆；已有目录先检查，保留文件、分支与未提交改动。

| 目录 | 职责 | remote |
| --- | --- | --- |
| `hcp/` | 业务仓库，Java 试点候选 | TODO(待团队确认) |
| `hcp-boot-ui/` | 业务仓库，WEB 试点候选 | TODO(待团队确认) |
| `hcp-docs/` | 需求/详设 baseline，沿用既有版本管理 | TODO(待团队确认) |
| `doc-tool/` | 文档工具，实际能力待核实 | TODO(待团队确认) |

子仓库技术栈、规则、构建/测试入口、评审规范与 OpenSpec 位置以接入后的实际检查为准。父 `.gitignore` 忽略上述四个目录；Git 忽略不构成 AI 访问隔离或写权限控制。

2026-10-14 已只读确认四个目录重新接入，`hcp` 与 `doc-tool` 有既有 OpenSpec；根规则及 baseline 版本差异见 [融合记录](evidence/oss-2026-10-14/research.md)。构建、测试和出稿尚未执行。

## 目录与权威来源

```text
工作区根目录/
├─ AGENTS.md           # AI 规则与场景路由
├─ WORKFLOW.md         # 研发流程与交付底线
├─ workflows/          # 按需展开：变更/调查/文档流、事实契约、工具链
├─ scripts/workflow.py # 标准库只读事实校验/摘要、规则快照、能力发现
├─ README.md           # 项目使用说明
├─ CLAUDE.md           # 仅 @AGENTS.md
├─ .gitignore
├─ .gitattributes      # 保留 Skills 原始字节
├─ .agents/skills/     # Skills 唯一权威源
│  ├─ requirement-doc-writer/
│  ├─ design-doc-writer/
│  ├─ workspace-bug-diagnosis/
│  ├─ workspace-change-review/  # 含只读 Git 取证脚本
│  ├─ threat-modeling/          # OWASP Threat Dragon & STRIDE 威胁建模与风险台账
│  └─ fault-analysis-report-writer/  # 技术评审稿 / NACC 正式稿
├─ .claude/skills/     # Claude 兼容副本
└─ evidence/           # 来源、兼容与验证；templates/为示例，tasks/为真实任务
```

规则与流程分别维护在 `AGENTS.md`、`WORKFLOW.md`；前后端编码约束分别维护在 [后端 AGENTS](hcp/AGENTS.md)、[前端 AGENTS](hcp-boot-ui/AGENTS.md)。工具入口只处理发现路径和兼容差异。Skills 只维护 `.agents/skills/`，禁止独立修改兼容副本或复制另一工具的权限配置。父项目不保存业务代码或业务 spec。

## 日常使用

任务请求应包含目标仓库/模块、输入资料及版本、目标与验收条件、授权范围。处理子项目前先读其已有 `AGENTS.md`；不存在则说明，除非用户明确要求创建或完善该仓库规则，否则不代建。

Bug 调查优先复用已有缺陷/OpenSpec/task 记录；没有载体时使用 [Bug 记录模板](evidence/templates/bug-investigation.md)，在调查中持续记录假设、安全线索、版本和实际验证，交付时给记录链接。编码前核对职责归属、现有复用和必要改动点，见 [编码改动](WORKFLOW.md#编码改动)。本轮复盘、开源候选及落地范围见 [工具流与编码约束复盘](evidence/tool-flow-review-2026-10-14.md)。

八类场景入口见 [AGENTS 路由](AGENTS.md#场景路由)。[变更流](workflows/change.md) 处理新功能、重构、协议对接；[调查流](workflows/investigation.md) 处理 Bug 与安全整改；[文档流](workflows/document.md) 处理方案评审、文档维护/验证回复、培训复盘和故障报告。只加载所处阶段，不默认将其他场景套入新功能流程。

客户故障要求报告时默认出未定级/未批准技术评审稿，正式 NACC 归档另核对定级/签审证据。按 [事实契约](workflows/task-contract.md) 用单一 JSON 交接，分开实现、静态、运行、部署和客户恢复；模板与旧占位记录不当作真实执行。已有 [排除清单](evidence/legacy-exclusions.json) 保留历史文件并明确替代来源。

父工具命令只读、使用 Python 标准库，不执行事实中的命令、不安装依赖、不启动 Word/子仓库工具：

```powershell
python '<工作区绝对路径>/scripts/workflow.py' snapshot --root '<工作区绝对路径>' --rule 'hcp/AGENTS.md'
python '<工作区绝对路径>/scripts/workflow.py' validate '<任务事实文件绝对路径>'
python '<工作区绝对路径>/scripts/workflow.py' summary '<任务事实文件绝对路径>'
python '<工作区绝对路径>/scripts/workflow.py' doctor
```

事实一致性通过不代表故障已恢复。事实来源实例见 [本次故障导入](evidence/tasks/2026-10-14-ventilator-bind/incident-facts.json)，是历史证据迁入而非重新运行回归。工具部署与最终渲染边界见 [文档工具链](workflows/document-toolchain.md)；缺依赖交独立维护任务，禁止每份报告复制 engine/deps。

扩展新场景优先复用三类执行流，只加该场景特殊输入/验收，信息放 extensions；新增核心状态或报告闸门才升级 schema、校验和行为样例，不累加常驻规则。优化范围与实际校验见 [本轮交付记录](evidence/tasks/2026-10-14-workflow-optimization/changes.md)。

业务文档落点与确认顺序以 [WORKFLOW.md](WORKFLOW.md) 为准；Skill 不提供写入、提交或推送授权。

| Skill | 本项目权威入口 | 用途 |
| --- | --- | --- |
| `requirement-doc-writer` | [SKILL.md](.agents/skills/requirement-doc-writer/SKILL.md) | 需求增量、字段/行为规则及可测试验收 |
| `design-doc-writer` | [SKILL.md](.agents/skills/design-doc-writer/SKILL.md) | 详设增量或审查，以实际代码/接口为依据 |
| `workspace-bug-diagnosis` | [SKILL.md](.agents/skills/workspace-bug-diagnosis/SKILL.md) | 反向追踪根因、正常对照与单假设取证 |
| `workspace-change-review` | [SKILL.md](.agents/skills/workspace-change-review/SKILL.md) | 只读审查、baseline 同步检查、GitLab MR 草稿和验证证据 |
| `threat-modeling` | [SKILL.md](.agents/skills/threat-modeling/SKILL.md) | 基于真实代码证据的 STRIDE 威胁建模、Threat Dragon 原生模型与风险台账维护 |
| `fault-analysis-report-writer` | [SKILL.md](.agents/skills/fault-analysis-report-writer/SKILL.md) | 真实影响且要求报告时生成12章技术评审稿；正式 NACC 归档核实定级/审批；DOCX依实际授权，开发自查不用此模板 |

按任务选择 Skill，无强制调用顺序。核对同名 Skill 的来源路径，使用项目版本。Skills 包含原文与引用资源，不自带 DOCX 编辑/渲染能力；未知事实标 TODO，未执行的验证不得写成通过。

## Skills 维护与同步

更新权威源后，先审查副本差异和未知改动，再人工同步。原两项文档 Skill 的 10 个文件保持原始字节；新增两项 Skill 及其许可、来源、脚本同样只维护权威源，Claude 副本逐文件核对。

在根目录比较：

```powershell
$env:GIT_OPTIONAL_LOCKS = '0'
git -C . diff --no-index --quiet -- .agents/skills .claude/skills
$LASTEXITCODE
```

退出码 `0` 为一致，`1` 为有差异，其他值为比较失败。确认差异来源后同步：

```powershell
Copy-Item -LiteralPath '.agents/skills/requirement-doc-writer' -Destination '.claude/skills' -Recurse -Force
Copy-Item -LiteralPath '.agents/skills/design-doc-writer' -Destination '.claude/skills' -Recurse -Force
Copy-Item -LiteralPath '.agents/skills/workspace-bug-diagnosis' -Destination '.claude/skills' -Recurse -Force
Copy-Item -LiteralPath '.agents/skills/workspace-change-review' -Destination '.claude/skills' -Recurse -Force
Copy-Item -LiteralPath '.agents/skills/threat-modeling' -Destination '.claude/skills' -Recurse -Force
Copy-Item -LiteralPath '.agents/skills/fault-analysis-report-writer' -Destination '.claude/skills' -Recurse -Force
```

复制不会删除过期资源，需按文件清单处理并重新比较；随后开新会话验证实际加载。重名异内容的来源先列差异，等待人工选择，不覆盖未知内容。

支持共享路径的工具直接复用；其他兼容副本在确认团队实际使用与工具发现路径后建立。相对软链接需分别验证文件系统权限、Git 检出与工具跟随行为，详见 [兼容记录](evidence/2026-10-14.md#软链接检查)。不创建同步脚本、配置生成器或 `init.py`。

开源选型结果及新 Skill 的执行证据见 [调研与融合记录](evidence/oss-2026-10-14/research.md)。只提取固定提交中的必要方法，保留 MIT 通知；不运行上游安装器或 Hook。新增 Skill 的完整正文、许可证和溯源文件按需读取，启动仅新增名称、简短描述和路径；实际加载与开销以新会话证据为准。

Git 取证在明确的单仓库目录执行，输出到标准输出；从权威 Skill 目录调用：

```powershell
& '.agents/skills/workspace-change-review/scripts/collect-git-evidence.ps1' -RepoPath (Get-Location).Path
# 对已明确的子仓库使用其绝对根路径；已确认基准时追加 -BaseRef '<branch 或 commit>'
```

脚本不含构建、测试、出稿、网络访问或 Git 写操作。差异清单用于审查定位，实际 diff 与执行结果仍须按任务读取；没有 BaseRef 时不推定默认分支。

## 工具兼容摘要

版本为 2026-10-13 探测快照；工具约定路径不代表项目已建立相应目录。文档声明、实际发现与行为通过分别记录，升级或改变启动目录后重新验证。

| 工具 | 版本快照 | 工具约定入口 | 验收状态 |
| --- | --- | --- | --- |
| Codex CLI | `0.162.0-alpha.17.2` | `AGENTS.md`、`.agents/skills/` | 10-14 四项发现、新增两项显式调用通过；真实业务调用待验 |
| Codex 桌面 | `26.1007.2314.0` | `AGENTS.md`、`.agents/skills/` | 上下文可见，冷启动与行为待验 |
| Claude Code | `2.1.296` | `CLAUDE.md`、`.claude/skills/` | 请求 HTTP 403，运行失败 |
| Cursor IDE | `2.4.22` | `AGENTS.md`；共享/兼容 Skills 路径 | 静态证据，实际加载待验 |
| Antigravity CLI / IDE | `1.3.4` / `2.5.5` | `AGENTS.md`、`.agents/skills/` | 文档声明，行为待验 |
| Qoder IDE | `1.30.1`，CN 版本待核 | `AGENTS.md`、`.qoder/skills/` | 版本差异与共享路径兼容待验 |
| Trae 国际 / CN | `3.5.81` / `3.3.87` | CN 文档列 `AGENTS.md`、`.trae/skills/`、共享目录开关 | 本机开关与国际版兼容待验 |
| WorkBuddy | `5.7.6` | `AGENTS.md`、`.codebuddy/skills/` | 文档声明，行为待验 |
| Copilot CLI / dsh | 未发现可运行命令 | 文档列 `AGENTS.md`、`.agents/skills/` | 需人工；dsh 按实际预览版本验收 |

具体发现目录、官方来源、版本差异和软链接限制见 [兼容与验证明细](evidence/2026-10-14.md)。云端只检出子仓库时，父规则获取与版本固定方式为 TODO(待团队确认)，不能依赖本地父目录或个人 Skills。

## 初始配置验证摘要（历史记录）

以下是初始配置时的记录，不代表当前文件大小、Skill数量或本轮结果。详细证据：[初始配置记录](evidence/2026-10-13.json)、[兼容与行为记录](evidence/2026-10-14.md)；当前验证见本轮交付记录。

| 检查 | 结果 |
| --- | --- |
| 父 `AGENTS.md` ≤5,000 字节 | 通过：2,118 字节 |
| Skills 原文、资源与 Claude 副本 | 通过：10 个原文件的两份内容及哈希一致 |
| 四个子目录的父 Git 忽略规则 | 通过；不代表 AI 搜索或访问权限通过 |
| 初始父提交范围与凭据扫描 | 通过；未发现疑似凭据、子仓库内容或 gitlink |
| 定向读取忽略的子仓库、默认搜索与绕过 | 需人工 |
| 分析前先读子规则（含 dsh） | 需人工 |
| 从 `hcp` 启动的父规则/Skills 可见性 | 需人工 |
| 父 + 目标子规则 ≤20,000 字节 | 需人工，超限报告，不裁剪子规则 |
| 子仓库分支、HEAD、暂存区前后对比 | 需人工 |
| 子仓库 `.git` 写权限 | 需人工，另行授权 |

配置完成、行为验证、真实提效分别判断。真实研发试点尚无样本，耗时与人工返工改善未测量。

## 试点验收

样本、统计周期、阈值与责任人为 TODO(待团队确认)。Java + WEB + 文档试点检查：

1. 真实构建/测试、API/页面回归结果，可追溯到版本、环境与命令。
2. WORKFLOW 交付底线逐项有记录，包括安全检查、未完成项与不适用理由。
3. 代码/接口梳理、文档增量、测试数据和 MR 证据整理的实际耗时对比。
4. 人工修正项数、评审轮次和返工分钟数对比。
5. 固定父/子版本与输入，比较跨工具来源、规则遵守和结论/证据差异。

## 维护与发布

父项目变更应明确暂存文件清单，提交前审查差异并扫描待提交内容中的凭据。子仓库遵循其既有分支与评审规范，只读 Git 检查设置 `GIT_OPTIONAL_LOCKS=0`，命令明确指定目标仓库。

推送须用户确认。初次发布前检查远程与本地状态，再执行：

```powershell
git -C . push -u origin main
```

不使用 force push；远程新增内容时先评估整合。
