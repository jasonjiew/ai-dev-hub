# AI Dev Hub

> 团队共享的 AI 研发父工作区（**v2.0 极简护栏版**）。拉取 `main`、放入独立业务 Git 仓、AI 打开父目录直接描述任务，不接管业务仓的 Git 与构建。

[架构与职责](workflows/architecture.md) · [授权边界](POLICY.md) · [单仓速查模板](workflows/templates/project-agents.md) · [跨仓交接卡](workflows/templates/handoff-card.md) · [GitLab MR 模板](workflows/templates/gitlab-mr-template.md) · [变更记录](CHANGELOG.md)

## 快速开始

1. 克隆或拉取 `main`；将需要处理的独立业务 Git 项目放到根目录，各自保留 `.git`。
2. 在 Codex、Claude Code、Antigravity 或 Cursor 中，把工作目录选为本仓库根目录（Windows 下如需当前会话临时注入 `AI_DEV_HUB_HOME` 与 `doc-tool`，可运行 `.agents/tools/hub-env.cmd`，不写全局环境变量）。
3. 直接用自然语言描述目标。日常开发、查询与小改直接按根目录 `AGENTS.md`（≤80 行常驻内核）执行，无需初始化流程或手动输入阶段命令。
4. 缺 Python 或禁止运行命令时，AI 自动降级为只读检查仓内配置并在交付中标明 `not-run`，见 [Python 与降级](workflows/python-runtime.md)。

## 工作区结构

```text
ai-dev-hub/                         ← AI 打开这里
├─ AGENTS.md                        ← v2.0 极简常驻内核（硬门禁 ≤80 行）
├─ CLAUDE.md / POLICY.md            ← Claude 入口（@AGENTS.md）与完整红线附录
├─ WORKFLOW.md / workflows/
│  ├─ stacks/                       ← 6 大技术栈避坑卡（含 Maven 防跳测、密文熔断）
│  ├─ templates/                    ← 单仓 AGENTS.md、跨仓交接卡、GitLab MR 模板
│  ├─ evals/                        ← Skill 正反触发与手动策略评测用例集
│  └─ context/                      ← 公司规范与调研依据
├─ .agents/
│  ├─ skills/                       ← 唯一 Skill 正文（7 个自动专项 + 5 个显式手动）
│  └─ tools/                        ← 零依赖工具：detect.py / test_truth.py / evidence.py / maintain.py / eval_skills.py / hub-env.cmd
├─ .claude/ / .agent/               ← 由 maintain.py sync-clients 生成的薄兼容入口
├─ .tools/                          ← 随仓可选工具（doc-tool、cg）
├─ .trellis/                        ← 仅复杂跨仓持久化任务按需使用（本地 tasks/workspace 不入库）
├─ _work/                           ← 本地脱敏跨仓交接卡（.gitignore 忽略，不入库）
├─ my-api/                          ← 独立业务 Git 仓
└─ my-app/                          ← 独立业务 Git 仓
```

根目录无配置时自动识别第一层业务目录；可选 `workflow.workspace.json` 用于缩小候选（格式见 [示例](workflow.workspace.example.json)），配置非法时直接报错询问，不静默回退。

## 一次任务怎么走（v2.0 双轨制）

- **日常单会话任务（90% 场景）**：直接由根 `AGENTS.md` 驱动——先用 `.agents/tools/detect.py` 探测技术栈、命令与安全护栏（无 Python 则直读配置），遵循“**代码优先于旧文档**”“**先例优先但安全护栏例外**”“**保原编码防炸 diff**”，按任务规模分级汇报（纯查询免模板、单点小改 1–2 句、复杂改动 4 段汇报）。
- **低频专项任务**：命中复杂排障、只读 MR 审查、WBS 计划、康尚正式需求（KF-2090）/健康云详设/故障报告（YMOP-RD-03-501）或 L3 威胁建模时，按需加载 `.agents/skills/` 中对应的 7 个自动专项 Skill。
- **跨仓 / 跨天复杂任务**：优先在父仓 `_work/` 创建 ≤15 行脱敏交接卡（[handoff-card.md](workflows/templates/handoff-card.md)）；确需持久化状态机与日志时，再显式调用 `hub-*` 与 `.trellis/tasks/`（详见 [执行工作流](.trellis/workflow.md)）。
- **真实验证底线**：构建与测试使用项目真实命令，支持通过 `.agents/tools/test_truth.py` 解析 JUnit XML、TRX 及 Jest/Vitest JSON 报告；退出码为 0、0 用例或跳过均不算 `passed`（见 [测试真相](workflows/test-truth.md)）。

<a id="可选能力准备"></a>
## 客户端入口与扩展

| 客户端 | 仓库入口与触发策略 |
| --- | --- |
| Codex | 原生读 `AGENTS.md` 与 `.agents/skills/`；手动 Skill 通过 `agents/openai.yaml` 的 `allow_implicit_invocation: false` 防止误触发 |
| Claude Code | `CLAUDE.md` 导入 `@AGENTS.md`；`.claude/skills/` 同步薄入口并保留 `disable-model-invocation: true` |
| Cursor / Antigravity | 原生读 `AGENTS.md` 与 `.agents/skills/`；`.agent/skills/` 保留兼容旧版 |

团队共享 Skill 只维护 `.agents/skills/`，项目专属规范与精确构建命令建议沉淀在各业务仓根目录的精简 `AGENTS.md`（参考 [单仓速查模板](workflows/templates/project-agents.md)），详见 [贡献指南](CONTRIBUTING.md)。

<a id="维护"></a>
## 维护与校验

```text
python -B .agents/tools/maintain.py sync-clients
python -B .agents/tools/maintain.py check
python -B .agents/tools/eval_skills.py
python -B -m unittest discover -s .agents/tools/tests -v
```

- `maintain.py check`：校验全仓 Markdown 断链/锚点、过期脚本引用、`AGENTS.md` ≤80 行硬预算、多端元数据与上游清单一致性（需要写入同步时加 `sync-clients --write`）。
- `eval_skills.py`：校验全部 12 个 Skill 的触发关键词、反触发边界以及 Claude/Codex 双端手动策略。
- 第三方来源与许可见 [来源说明](.trellis/SOURCE.md)；历史发布与升级策略见 [框架迭代](workflows/framework-evolution.md) 与 [1.0.0-beta 记录](workflows/releases/1.0.0-beta.md)。
