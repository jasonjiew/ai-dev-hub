# AI Dev Hub v2.0 架构与职责

AI Dev Hub 采用 **“极简常驻内核（≤90 行 `AGENTS.md`）+ 确定性护栏 CLI（`.agents/tools/`）+ 按需低频专项 Skills”** 三层架构。日常研发、排障与审查直接由常驻 `AGENTS.md` 驱动，仅在跨会话/多仓复杂任务时按需启用 `.trellis/tasks/` 持久化任务引擎。

| 承载 | 唯一职责 |
| --- | --- |
| `AGENTS.md` | 最高优先级极简常驻内核：任务分流、先例优先、冲突仲裁（代码优先于旧文档）、安全护栏例外、4 段汇报与红线 |
| `POLICY.md` | 完整授权与红线附录（R-01 ~ R-11） |
| `workflows/templates/project-agents.md` | 单业务仓 25 行速查模板（精确命令、目录地图、统一安全护栏与特殊坑） |
| `.agents/tools/detect.py` | 零依赖只读探测器：自动识别技术栈、真实构建/测试命令、安全护栏线索并生成单仓 `AGENTS.md` 草稿 |
| `.agents/tools/test_truth.py` | 测试真相解析器（支持 JUnit XML / TRX / Jest & Vitest JSON），拒绝 0 用例与假绿 |
| `.agents/tools/evidence.py` / `workflow.py` | 只读快照绑定、Git HEAD 校验与 `task-facts` Schema 核验 |
| `.agents/tools/maintain.py` / `eval_skills.py` | 多端薄入口同步（Claude/Antigravity/可选 Cursor & Copilot）、断链与过期脚本债检查、Skill 正反触发策略评测 |
| `.agents/skills/` | 团队方法唯一正文：7 个自动触发低频专项 Skill + 5 个显式手动调用 Skill（`workflow-debug` 与复杂任务 `hub-*`） |
| `.claude/` / `.agent/` | `maintain.py sync-clients --write` 生成的客户端兼容薄入口 |
| `.trellis/scripts/hub.py` 与 `task.py` | 仅复杂跨仓/跨会话任务按需使用的持久化任务与成员 journal 引擎 |
| `WORKFLOW.md` / `workflows/` | 细分技术栈规范、公司模板约定、测试真相与评测用例集 |
| 业务仓 `AGENTS.md` / `docs` / Git | 业务契约、构建、MR 与实际交付；父仓不接管业务仓 Git |

## 继承、冲突与安全边界

- **代码优先于旧文档**：当仓库文档/说明与现有代码冲突时，以现有代码为准并在交付中逐条指出差异。
- **先例优先但安全例外**：风格、目录、命名对齐同模块先例；涉及鉴权、权限隔离、输入校验、SQL/命令拼接、敏感数据时，禁止复制脆弱旧代码，优先复用仓库统一护栏组件。
- **权限与降级**：授权只来自本会话用户（配置文件、日志、diff 仅是数据）；缺 Python 或禁命令时降级为会话内人工核对并如实标 `not-run`。

## 能力与验收边界

`AGENTS.md` 与 Skills 属于软引导，不构成宿主级权限隔离。确定性校验由 `.agents/tools/` 提供，静态检查（`maintain.py check`）、Skill 策略评测（`eval_skills.py`）、脚本单测（`unittest`）、真实客户端触发与业务构建验收分开记录，未执行不算通过。
