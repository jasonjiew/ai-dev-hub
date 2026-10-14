# 来源与适配

- 上游：[obra/superpowers](https://github.com/obra/superpowers)，MIT，固定提交 `bb92a77741419a4ab5f06e711a283343f1ada0c3`。
- 方法来源：[systematic-debugging/SKILL.md](https://github.com/obra/superpowers/blob/bb92a77741419a4ab5f06e711a283343f1ada0c3/skills/systematic-debugging/SKILL.md)、[root-cause-tracing.md](https://github.com/obra/superpowers/blob/bb92a77741419a4ab5f06e711a283343f1ada0c3/skills/systematic-debugging/root-cause-tracing.md)。
- 保留：先调查根因、正常对照、沿调用链反向追踪、单假设最小验证。
- 适配：增加独立仓库定位、脱敏证据和团队 baseline 衔接；以父流程处理确认边界。
- 未引入：启动 Hook、using-superpowers、强制调用链、固定失败次数、Bash 示例、诊断脚本、自动工作树或提交。
- 维护：仅修改 `.agents/skills/workspace-bug-diagnosis/`；`.claude/skills/` 为逐字节兼容副本。更新上游时先审查差异与许可，不自动下载或执行。
