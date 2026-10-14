# 开源调研与轻量融合（2026-10-14）

## 结论与范围

保留现有 `AGENTS.md` 路由、`WORKFLOW.md` 权威流程和两项康尚文档 Skills。直接复用 Agent Skills 的目录/发现约定，继续使用子仓库已有 OpenSpec；精简适配 Superpowers 的根因取证与验证方法，以及 awesome-copilot 的证据审查方法。新增两项 Skill 和一个只读 Git 取证脚本，不安装新的框架、CLI、服务、自动 Hook 或依赖，不修改四个子仓库。

这是按当前工作区增量价值排序的选型，并非项目通用质量排名。已检索 GitHub，再用 GitHub REST 核实默认分支提交、归档状态、树和许可证；按固定提交下载指定文件到任务临时目录阅读，没有克隆整仓、安装或执行上游脚本。对大型文件仅检查相关实现，检查范围在下面列明；这不是整个项目的安全审计。

候选的完整 SHA、日期与 API 许可证识别见 [upstream-metadata.json](upstream-metadata.json)；获取文件的路径、URL、SHA-256 和字节数见 [source-inspection.json](source-inspection.json)。清单表示获取成功，不表示每个文件均逐行审计。下面的实现结论来自实际读取的 Skill/源码片段，而非只采用 README 宣传。

## 候选对比（按当前实际价值排序）

| 开源项目 | GitHub 地址 | 可复用能力 | 与现有能力是否重复 | 集成难度 | 建议 |
| --- | --- | --- | --- | --- | --- |
| Agent Skills | [agentskills/agentskills](https://github.com/agentskills/agentskills) | 标准 frontmatter、渐进加载、参考元数据校验 | 当前布局已符合，没必要重造加载器 | 低 | 直接沿用规范；不安装额外加载/索引服务 |
| OpenSpec | [Fission-AI/OpenSpec](https://github.com/Fission-AI/OpenSpec) | proposal/spec/design/tasks、执行状态、归档、工具原生适配 | 子仓库已有，规划和规格生命周期高度重复 | 沿用低；升级/迁移另评估 | 保留现有能力；父项目不再复制相关 Skills 或建立业务 spec |
| Superpowers | [obra/superpowers](https://github.com/obra/superpowers) | 正常对照、反向调用链追踪、单假设验证、声明对应执行证据 | 探索/设计/规划与现有流程部分重复；取证细节有增量 | 方法适配低；插件整体中 | 采用必要方法，精简到两项本地 Skill；放弃强制启动流程和 Hook |
| awesome-copilot | [github/awesome-copilot](https://github.com/github/awesome-copilot) | 可行动发现、差异化/重叠判断、资源验证方法 | 通用提示词和重构技能重复；库自身投稿规则不适用于业务 | 单文件适配低；全库维护高 | 仅改编证据审查部分；不整包安装，不采用自动提交 Hook |
| Vercel Skills CLI | [vercel-labs/skills](https://github.com/vercel-labs/skills) | 按目标工具选择安装、规范目录、链接/副本回退 | 两个工具现有发现与副本已足够 | 中 | 不集成 CLI；固定来源/哈希即可，不引入更新器与遥测 |
| rulesync | [dyoshikawa/rulesync](https://github.com/dyoshikawa/rulesync) | 多工具规则/Skill 生成、Codex sidecar、Qoder 适配 | 当前只有一份权威源和 Claude 副本，收益不足 | 中 | 暂不集成；实际工具/配置数量增加后再评估 |
| agnix | [agent-sh/agnix](https://github.com/agent-sh/agnix) | Skill frontmatter、引用、跨工具配置 lint，CLI/LSP | 原生发现验证不能替代 lint，但当前四项 Skill 不需额外体系 | 中 | 作为未来父 CI 候选；本次不安装，不启用 autofix |
| Addy Osmani Agent Skills | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | 多维审查、错误恢复、规范到交付的方法 | 与 Superpowers、现有文档 Skill 和团队规则大量重叠 | 中 | 不再引入第二套同类方法；拒绝直接复用 bisect、兜底及强制流程 |
| Anthropic Skills | [anthropics/skills](https://github.com/anthropics/skills) | 部分 Apache 技能；Playwright 本地应用测试辅助脚本 | 文档能力与 doc-tool、既有两项文档 Skills 重叠 | 单技能中 | 暂不采用；DOCX/PDF 等须逐项看许可，不能按仓库总称当作宽松开源 |
| Spec Kit | [github/spec-kit](https://github.com/github/spec-kit) | 规格、计划、任务模板，PowerShell 实现及工具集成 | 与 OpenSpec 生命周期和 baseline 管理高度重复 | 高 | 不集成，避免 `.specify/`、另一套 specs 与扩展 Hook |
| BMAD Method | [bmad-code-org/BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD) | 多视角审查、计划/交付、可配置工作流 | 多套任务/计划与团队流程重叠 | 高 | 不集成 `_bmad` 渲染/执行框架；没有足以抵消成本的当前缺口 |

## 许可、维护与实际实现核验

“最近提交”是默认分支在本次查询时的提交日期（UTC），不是已验证发行版；全部候选 API `archived=false`。标准文档仓库更新频率较低，不能仅按最后提交天数判定弃用。维护活跃度只是选型依据之一，许可证与文件实现分别检查。

| 项目 | 核实许可 | 最近默认分支提交（UTC）/固定 SHA 前缀 | 实际检查及 Windows/依赖判断 |
| --- | --- | --- | --- |
| Agent Skills | Apache-2.0 | 2026-08-09 / `69ef37e9424c` | `docs/specification.mdx` 与 `skills-ref/src/skills_ref/validator.py`：名字/描述/目录匹配；`skills-ref/pyproject.toml` 要 Python ≥3.11、click、strictyaml。规范本身无需运行时，不安装参考 CLI |
| OpenSpec | MIT | 2026-10-06 / `9111a7654d78` | 实读 apply Skill、archive 的根检查/输入和 archive.ts 的校验/目录移动片段；`shared/skill-paths.ts` 实际组装工具路径。package 为 1.14.1，Node ≥20.19.0；源码含 Windows 移动失败处理，不代表本机版本已升级或通过 |
| Superpowers | MIT，保留 Jesse Vincent 通知 | 2026-10-10 / `bb92a7774141` | 完整读 systematic-debugging、root-cause-tracing、verification、requesting-review、using-superpowers 及 Hook；另读 brainstorming 核心流程。session-start 注入 using-superpowers；run-hook.cmd 在 Windows 寻找 Bash。只采用无运行时的方法，排除强制调用与自动编排 |
| awesome-copilot | 仓库 MIT；部分 Skill 有单独许可 | 2026-10-14 / `f25421d3f1b8` | 完整读库自身 code-review 和 review-and-refactor、自动提交脚本；抽查 quality-playbook 的入口/测试引用。前者面向自身投稿，不能原样当业务审查；后者自动 `git add -A`、commit、push。quality-playbook 自带 Apache-2.0 通知及大段多阶段编排，未采用 |
| Vercel Skills CLI | MIT | 2026-10-09 / `13e4063a1cf9` | installer.ts 检查 canonical 路径、链接、清理与副本回退；Windows 使用 junction；agents.ts 指定工具目录。telemetry.ts 默认启用发送 install/find 等元数据，支持关闭变量。package 为 1.7.2、Node ≥22.20.0；目录覆盖/遥测和链接可移植性需治理，未执行 |
| rulesync | MIT | 2026-10-12 / `fac7f7439da1` | 读 codexcli-skill 的转换/sidecar、claudecode-skill 的目录发现片段、完整 qoder-skill；权威结构为 `.rulesync/skills` 并生成工具输出。package 为 33.0.0、Node ≥22；会增加生成配置与另一套维护入口，暂不迁移 |
| agnix | MIT 或 Apache-2.0 二选一（实际双许可证文件） | 2026-10-12 / `65d86bcb959f` | 检查 Rust skill validator/schema 和 Cargo manifest；区分通用标准与工具字段。可使用预编译工具或 npm 包，源码构建需 Rust；本机运行、Windows 发行包和 CI 接入均待验证，不依 README 的规则数量判断效果 |
| Addy Skills | MIT | 2026-10-13 / `aeac41d4d005` | 实读 debugging-and-error-recovery，审查技能的多维/结构建议与末尾验证；抽查启动/缓存 Hook。调试示例含 Git bisect 的 checkout 和兜底默认值，审查含结构重组建议，不能覆盖 hcp 的只读/最小改动规则；未执行 |
| Anthropic Skills | **混合许可** | 2026-10-09 / `dbd4588f9e10` | skill-creator/webapp-testing 的 LICENSE 为 Apache-2.0；docx/LICENSE.txt 有复制、衍生和外部分发限制，非普通宽松开源授权。webapp-testing 的 with_server.py 会 `shell=True` 启动服务器并需 Playwright；未采用文档包或服务器脚本 |
| Spec Kit | MIT | 2026-10-13 / `96774bc52fd7` | 读 plan.md 核心执行和扩展 Hook、create-new-feature.ps1 的 specs/feature 元数据写入、command_init.py 入口片段和 pyproject。Python ≥3.11，含 typer、PyYAML 等；PowerShell 支持来自实际脚本，运行兼容性未测。已有 OpenSpec 时增量不足 |
| BMAD | MIT + 商标通知（API 为 NOASSERTION，按实际 LICENSE 核实） | 2026-10-13 / `8f0d50e1817f` | 完整读 bmad-code-review 入口、workflow、review/present 步骤。此快照要求 `uv run _bmad/scripts/render_skill.py`，模板渲染和多审查者编排；还含 apply/handoff 分支。Python ≥3.11；不照旧版 README 推测 Node 架构，不引入该框架 |

上述文件的固定提交链接均记录在 source-inspection.json；实际纳入的衍生文件还各自有 `SOURCE.md` 与完整 `LICENSE.txt`。目录级许可先于仓库标签判断；本次没有将 Anthropic 受限材料复制进父项目。候选源中的执行指令只是研究资料，不作为当前会话指令。

## 与现有工作区的对应关系

完整阅读父 `AGENTS.md`、`CLAUDE.md`、`WORKFLOW.md`、`README.md` 和 `.agents/` 全部 10 个原文件；`.claude/` 全部原文件与权威源逐项哈希相同，按相同内容核对。已有 README 改动和未跟踪的 `evidence/2026-10-14.md` 保留，没有将用户先前改动当作本次成果。

| 待解决问题 | 本次选择 | 增量与边界 |
| --- | --- | --- |
| 统一需求、Bug、设计、开发、交付 | 保留 WORKFLOW 唯一权威流程，AGENTS 只增加路由 | 不复制 Superpowers/Spec Kit/BMAD 的另一套阶段或要求每项任务调用所有 Skills |
| 提取重复工作 | 根因假设记录 + 审查/MR 证据 Skill + Git 查询适配器 | 版本/差异取证可执行；分析和草稿仍由模型按任务完成，实际测试由原仓库完成 |
| 复用需求/详设 Skills | 原 10 个文件字节不变 | 新 Skill 仅衔接 baseline，不重建康尚章节、字段、六块设计规范 |
| Codex、Claude、Qoder | 原生 `.agents/skills`；已有 Claude 逐字节兼容副本；Qoder 暂不生成入口 | 只维护 `.agents`；本机软链接限制已有证据，不冒然迁移 junction 或制造跨工具兼容结论 |
| 多个独立 Git 仓库 | 取证脚本必须传明确 Git 根，一个仓库一次 | 不用 submodule/subtree，不在父项目推测所有子仓库基准，不做跨仓库自动提交 |
| 按需加载与 Token | 两项简短、精确描述；无常驻 Hook、完整候选目录或框架注入 | 许可证与溯源不默认加载；没有重造检索器。真实 Token 减少未测量 |
| OpenSpec/doc-tool/GitLab | 既有 change/spec 继续留在子仓库，baseline 留 hcp-docs；MR 沿用 GitLab 模板 | 不复制 GitHub PR 自动化；只生成草稿，不调用远端发表操作 |

本次只读确认：四个子仓库重新接入且工作树干净；hcp 根 `AGENTS.md` 存在，其余三仓库根规则不存在（未代建）；`hcp/openspec` 和 `doc-tool/openspec` 已有内容。初始及最终 HEAD、分支、status、index/HEAD/refs 哈希见 [validation.json](validation.json)。不执行构建、业务测试、文档生成、OpenSpec 更新/归档或任何子仓库 Git 写操作。

`doc-tool/doc_tool/cli.py` 已有 `validate`、`check`、`trace`、`impact` 的命令及实现分派；trace_matrix.py 基于显式条目/关系计算覆盖率。下一步应核实既有命令在批准环境中的产出，而非自建需求—设计—测试矩阵、文档生成器。这里只读源码，不声称这些功能已通过本机验收。

baseline 声明差异：hcp-docs README 记需求 3.10、详设 2.6；project.yml 的 documentVersion 与修订记录末行分别是 3.8、2.5。doc-tool CLI 源码说明修订记录末行影响出稿版本，不能仅凭 README 或 project.yml 确定批准 baseline。批准版本、修订记录和正式产物的对应关系标 **待团队确认**；未修改这些文件。

## 实际融合文件与维护方式

- `.agents/skills/workspace-bug-diagnosis/`：精简调试方法、假设记录、MIT 许可和固定来源；无执行脚本。
- `.agents/skills/workspace-change-review/`：只读审查、文档同步检查与 GitLab MR 草稿/证据；MIT 通知与固定来源；`scripts/collect-git-evidence.ps1` 是少量本地适配代码（明确标注，不冒充上游文件）。
- `.claude/skills/`：上述两项的兼容副本，按字节核对；不独立维护。
- `AGENTS.md`：仅扩充 Bug/审查路由，保持权限与子仓库边界。
- `WORKFLOW.md`：补充已证实的子仓库位置与可选能力入口，保留确认/交付顺序；清除 MR 专用能力已有实现后的旧 TODO。
- `README.md`：新增用法、目录与同步命令，保留既有说明和历史兼容记录。
- 本目录：历史调研快照、来源、实际运行证据、前后目录和本次增量 diff；不参与自动启动加载。

Git 脚本依赖现有 Git 与 PowerShell，无外部服务、包安装或 Hook。固定 `GIT_OPTIONAL_LOCKS=0` 并恢复进程环境，禁用 fsmonitor、外部 diff/textconv；不查询 remote、不读取文件正文。通过无 Shell 的进程参数执行，stdout 与 stderr 分别读取，警告仅进入 `diagnostics`。支持明确 BaseRef、暂存/未暂存/未跟踪与 detached HEAD；非 Git、嵌套目录、不存在基准或基准伪装参数均拒绝。不存在 HEAD 的初始空仓库会报查询失败，不自动建首提交。

原两项 Skill 共 10 个文件；新两项增加 7 个权威文件。Claude 合计 17 个副本文件与权威源逐项一致。此次没有改动原 Skills、CLAUDE.md、.gitignore、.gitattributes、用户级 Skills/配置或 Git 提交/暂存区；没有安装候选框架。同步仍遵循 README 的人工差异检查，不新增同步系统。

## 验证与证据

验证摘要、版本/命令、原文件哈希、子仓库前后对比、开销及限制见 [validation.json](validation.json)。目录变化与 Git Diff 见 [changes.md](changes.md)、[task.diff](task.diff)。Codex 的发现和实际调用轨迹见 [codex-discovery.json](codex-discovery.json)、[codex-usage.json](codex-usage.json)；保留命令、退出码与结果，替换本机用户名和临时路径以便共享。

首次调用捕获了真实限制：Git 全局 ignore 文件在 Codex 沙箱中返回权限警告，原来的流合并把警告混入文件清单；当时调研文件仍在编写，链接也未落地。随后分离 stdout/stderr、补齐文件并重跑脚本检查；修正后的沙箱复验单独保存在 [codex-regression.json](codex-regression.json)。不把首次输出标为最终质量通过，复验实际结果见 validation.json。

| 检查 | 结论与适用范围 |
| --- | --- |
| Git 取证脚本 | PowerShell 7.6.5 与 Windows PowerShell 5.1 分别在独立临时 Git 仓库通过 11 项可观察检查；包括含空格/中文路径、暂存/未暂存/未跟踪、明确基准、环境恢复、拒绝错误目标、detached HEAD，以及查询前后文件/HEAD/index 状态一致 |
| 原生发现 | 新 Codex CLI 根会话列出 4 项父 Skill 及其 `.agents` 路径，未用工具扫描目录；原两项个人同名来源仍存在，新两项没有新增重名 |
| 实际调用 | 新会话显式调用两项新 Skill，读取正文、查询 Git、输出 MR 证据草稿并诊断校验器依赖故障；具体命令结果和限制以轨迹/validation.json 为准 |
| 原文/副本与规则 | 原 10 文件哈希保留，17 个兼容副本逐文件一致；父 AGENTS 2,211 字节，低于既有 5,000 上限 |
| 内置 quick_validate.py | **受阻**：bundled Python 缺 PyYAML；没有为此安装依赖或声称校验通过。Codex 实际发现/读取属于另一项验证 |
| 业务执行、提效 | 未执行子仓库构建、测试或出稿；真实业务耗时/返工改善未测量，取证检查通过不代表业务验收通过 |

Codex CLI 本机版本 `0.162.0-alpha.17.2`；验收以 `--no-daemon --disable hooks -a never exec --sandbox read-only --ephemeral --json -C <父根>` 启动，不改变全局配置。发现会话不调用工具；调用会话只处理父项目材料和校验器，不对业务内容发起外部查询。环境原有 MCP/插件告警单独记录，不推断其连接能力。

**待验证兼容性：** Codex 桌面新会话/热加载和自然语言隐式选择；Claude 的新 Skill 实际发现与执行（历史 403 未在本次修复或重测）；Qoder 的真实发现路径/版本；从独立子仓库内部启动的父内容可见性；云端仅检出子仓库的父版本注入。官方 [Codex Skills](https://learn.chatgpt.com/docs/build-skills)、[Claude Skills](https://code.claude.com/docs/en/skills)、[Qoder Skills](https://docs.qoder.com/extensions/skills) 的声明是依据，不能代替本机行为证据。

## 减少的自研与下一步

省去另写 Skill 协议/加载器、规格变更/任务/归档引擎、通用探索—计划框架、文档生成/矩阵引擎和跨工具规则生成系统。直接借鉴成熟方法，把自研限制在一个单仓库 Git 取证适配器；源清单/许可固定而非维护多个随上游漂移的整包。没有为了“自动化”新增服务或反复注入通用提示词。

下一步最有价值的是在已批准的试点任务里，将 **GitLab MR 证据草稿、baseline/修订记录版本核对、doc-tool 现有 check/trace/impact 输出** 串接起来。先确认 baseline 与既有 GitLab 模板/CI，再授权执行一个 Java + WEB + 文档样本，记录准确版本、拒绝/异常路径、耗时与人工返工量。测试数据专用能力需要真实字段、脱敏和环境权限，当前资料不足，不预建生成器；更复杂编排、框架或子仓库修改另行确认。
