# 来源与适配

## 已有来源保持

- [github/awesome-copilot](https://github.com/github/awesome-copilot)，MIT，固定提交 `f25421d3f1b8b3bb217f78a7c0567cf7ec117cd8`；证据验证、具体可行动发现与功能重叠判断，原来源为 [.github/skills/code-review/SKILL.md](https://github.com/github/awesome-copilot/blob/f25421d3f1b8b3bb217f78a7c0567cf7ec117cd8/.github/skills/code-review/SKILL.md)。
- [obra/superpowers](https://github.com/obra/superpowers)，MIT，固定提交 `bb92a77741419a4ab5f06e711a283343f1ada0c3`；[verification-before-completion](https://github.com/obra/superpowers/blob/bb92a77741419a4ab5f06e711a283343f1ada0c3/skills/verification-before-completion/SKILL.md) 的声明与执行证据对应方法。
- 旧 MIT 通知继续保留在 [LICENSE.txt](LICENSE.txt)。Git 取证脚本是原有少量本地适配代码，本次不修改；不安装 Hook 或审查运行框架。

## 本次按需参考

| 本地文件 | 固定上游来源与许可 | 适配边界 |
| --- | --- | --- |
| references/java.md | [java8.md](https://github.com/awesome-skills/code-review-skill/blob/4850184dfd7765ea7b3c5c4e9b6cf8e0815ee7cb/reference/java8.md)，MIT | 保留版本、事务/异步/错误风险；不把 JPA 当作所有项目的数据层 |
| references/web.md | [vue.md](https://github.com/awesome-skills/code-review-skill/blob/4850184dfd7765ea7b3c5c4e9b6cf8e0815ee7cb/reference/vue.md)，MIT | 按真实 Vue 版本筛选，补通用 WEB 契约，不要求框架升级 |
| references/android.md | [kotlin.md](https://github.com/awesome-skills/code-review-skill/blob/4850184dfd7765ea7b3c5c4e9b6cf8e0815ee7cb/reference/kotlin.md)，MIT | 协程/Flow/监听器方法；Java 与 SDK/平台边界为本地补充，不强推 Compose/架构分层 |
| references/dotnet-desktop.md | [csharp.md](https://github.com/awesome-skills/code-review-skill/blob/4850184dfd7765ea7b3c5c4e9b6cf8e0815ee7cb/reference/csharp.md)，MIT | 只借鉴异步/取消/资源原则；本地补充桌面 UI 和旧框架，纠正一律判死锁/禁 async void 的过度概括 |
| references/error-handling.md | [silent-failure-hunter.md](https://github.com/anthropics/claude-plugins-official/blob/641d925db5a662e72f8650cb1b7670a59dab1abc/plugins/pr-review-toolkit/agents/silent-failure-hunter.md)，Apache-2.0 | 方法精简适配，移除专属日志、强制 Agent 调用、绝对评级和长输出模板 |
| references/test-quality.md | [pr-test-analyzer.md](https://github.com/anthropics/claude-plugins-official/blob/641d925db5a662e72f8650cb1b7670a59dab1abc/plugins/pr-review-toolkit/agents/pr-test-analyzer.md)，Apache-2.0 | 行为/契约覆盖与回归风险，移除固定评分及形式化输出，不代替实际执行 |
| references/architecture-simplicity.md | 团队 [ks_skills](http://192.168.0.242:8899/application/ai/ks_skills.git) 的 `backend-architecture-simplicity-review`，固定提交 `f41ccaa69743f7b576dc51db0e29b3d4e22ddb7a`；团队自研，未单列 LICENSE | 本地重新编写复杂度与复用检查，保留职责/调用链对照和框架适配的防误报方法；不复制 HCP 分支快照、固定阈值、自动触发及整套门禁输出 |

这些是本地精简改编，不是完整上游 Skill/Agent 的安装，也不是自动委派能力。未引入依赖、自动审查服务、GitHub 专用 CLI、注册表或初始化系统；未宣称 Android/PC 实际接入验收通过。

## 本地按需整理（2026-10-16）

`references/evidence-and-handover.md` 由原 SKILL 的取证、独立审查交接与交付材料章节下沉并修正相对路径；沿用原章节的 MIT 适用范围，无新增上游、固定版本或许可变更。

## 许可与维护

- SKILL.md、原脚本及四份技术栈参考按 MIT；两份 Anthropic 方法参考按 Apache-2.0，包元数据因此列出 `MIT AND Apache-2.0`，不重新许可旧文件。
- [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) 保留新增来源的完整 MIT 与 Apache-2.0 文本；既有 LICENSE.txt 和通知不删除。原文未提供的桌面/平台检查属于本地适配，不冒充上游内容。
- 只维护 `.agents/skills/workspace-change-review/`；客户端经 AGENTS.md 的场景链接读取同一目录，不维护副本，见 [维护](../../../README.md#维护)。上游更新要重新审查适用版本、差异、许可和风险，不自动覆盖。
- 来源清单和完整许可只在维护时加载，不注入日常审查；常规审查只加载当前有关参考。

## 本地改动（工作空间精简）

- 2026-10-21：适配独立父工作空间，按场景直接读取权威 Skill；公司引用调整到 workflows/context，无需 Claude 链接安装。
- 2026-10-21：依据团队 GitLab 调研，链接 ref/入口/编码保护与测试证据核对；证据见 [调研摘录](../../../workflows/context/stack-survey-evidence.md)。未宣称任何栈构建、真实设备或模型行为已验证；原来源和许可保持。

2026-10-22：Git 取证参考按宿主 Shell 调用，不再强制经 Bash；原取证脚本保持不变。
