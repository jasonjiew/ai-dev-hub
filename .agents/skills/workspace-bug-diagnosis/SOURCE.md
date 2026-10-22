# 来源与适配

- 上游：[obra/superpowers](https://github.com/obra/superpowers)，MIT，固定提交 `bb92a77741419a4ab5f06e711a283343f1ada0c3`。
- 方法来源：[systematic-debugging/SKILL.md](https://github.com/obra/superpowers/blob/bb92a77741419a4ab5f06e711a283343f1ada0c3/skills/systematic-debugging/SKILL.md)、[root-cause-tracing.md](https://github.com/obra/superpowers/blob/bb92a77741419a4ab5f06e711a283343f1ada0c3/skills/systematic-debugging/root-cause-tracing.md)。
- 保留：先调查根因、正常对照、沿调用链反向追踪、单假设最小验证。
- 适配：增加独立仓库定位、脱敏证据和团队 baseline 衔接；以父流程处理确认边界。
- 本地改动（2026-10-17）：日志指令处理交 POLICY R-02，答复格式交父调查流，Skill 只保留方法。
- 未引入：启动 Hook、using-superpowers、强制调用链、固定失败次数、Bash 示例、诊断脚本、自动工作树或提交。
- 维护：仅修改 `.agents/skills/workspace-bug-diagnosis/`；客户端经 AGENTS.md 的场景链接读取同一目录，不维护副本，见 [维护](../../../README.md#维护)。更新上游时先审查差异与许可，不自动下载或执行。

## 本地改动（工作空间精简）

- 2026-10-21：适配独立父工作空间，按场景直接读取权威 Skill；公司引用调整到 workflows/context，无需 Claude 链接安装。
- 2026-10-21：依据团队 GitLab 调研，链接父工作区的 ref/入口/编码保护与测试报告规则；证据见 [调研摘录](../../../workflows/context/stack-survey-evidence.md)。未读取业务仓复核，未运行脚本或回归；原上游版本和许可不变。

2026-10-22：明确跨仓调用方必须属于本次获准范围；方法本身不扩大授权。
