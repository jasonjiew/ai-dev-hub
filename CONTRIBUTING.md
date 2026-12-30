# 贡献指南（ai-dev-hub 1.3.0-beta）

本仓是团队 **Skill 与模板的发布源**，不再作为父工作目录。所有共享 Skill 仅维护在 `.agents/skills/`，不再维护 `.claude/`、`.agent/` 或 `.trellis/` 镜像。

## 1. 先判断改动放哪里

| 内容类型 | 维护位置 | 说明 |
| --- | --- | --- |
| 跨项目复用的检查点、工作流或文档写作方法 | `.agents/skills/<skill-name>/` | 优先完善已有 Skill；触发场景与目标明显不同再新增 |
| 业务仓专属的构建/单测命令、目录地图与安全护栏 | 对应业务仓根目录 `AGENTS.md` | 参考 [单仓速查模板](workflows/templates/project-agents.md)，不要写入本仓 |
| 通用 MR / 交接卡 / 单仓模板 | [模板索引](workflows/templates/README.md) | 脱敏后供各业务仓直接复制使用 |

## 2. 团队经验入库流程（防拍脑袋）

1. **先写经验卡**：同一类打回点或线上踩坑出现 ≥2 次时，按「场景｜检查点（可执行的一句话）｜反例（脱敏）｜依据｜状态」提交经验卡，初始状态为 `待确认`。
2. **选择最小防线**：优先消除架构中的错误入口/重复状态，再考虑类型、静态规则和真实行为测试；无法机械判断的业务决策、审批、合规要求继续由人和规范约束。用同一入口证明正例通过、真实脱敏反例被拒绝；缺证据不声称生效。按需复用 [经验固化卡](workflows/templates/experience-enforcement-card.md)，不新建审批流程。
3. **负责人确认**：由技术负责人核实依据、边界和防线证据，状态改为 `已确认` 后才允许合入正式 Skill。只有已验证且实际接入项目的自动防线才能替代等价重复文字。
4. **跨栈边界**：PC、移动端仅同步通用工程方法，不替其编造栈内实现经验。

## 3. Skill 编写硬规范

- **篇幅**：每个 `SKILL.md` ≤ 100 行，细则、模板、清单与样例放入同级 `references/`。
- **自包含**：Skill 目录内所有 Markdown 链接必须指向本 Skill 目录内部，禁止 `../` 逃逸到本仓其他目录。
- **触发精准**：YAML frontmatter 必须包含 `name` 与 `description`，写清何时触发及与相近 Skill 的分工边界；同步提供 `agents/openai.yaml` 供 Codex 展示。

## 4. 提交 MR 前自检

1. 运行 `python -B .agents/tools/eval_skills.py`，自动检查行数、元数据、目录外链接与失效链接。
2. 确认新增检查点均有明确依据。
3. 按 [README.md](README.md) 中的一条安装命令在空目录演练一次，确认 Gemini CLI / Codex / Claude Code 三端目录均可正常拷贝。
4. 新增或改变工程方法时，按需做 [Skill 实效对照](workflows/evals/behavioral-pilot.md)；静态校验不是实际触发或实效证明。
