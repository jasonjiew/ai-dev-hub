# 来源与适配

- [github/awesome-copilot](https://github.com/github/awesome-copilot)，MIT，固定提交 `f25421d3f1b8b3bb217f78a7c0567cf7ec117cd8`；采用其 [.github/skills/code-review/SKILL.md](https://github.com/github/awesome-copilot/blob/f25421d3f1b8b3bb217f78a7c0567cf7ec117cd8/.github/skills/code-review/SKILL.md) 中证据验证、具体可行动发现及功能重叠判断方法。
- [obra/superpowers](https://github.com/obra/superpowers)，MIT，固定提交 `bb92a77741419a4ab5f06e711a283343f1ada0c3`；采用其 [verification-before-completion/SKILL.md](https://github.com/obra/superpowers/blob/bb92a77741419a4ab5f06e711a283343f1ada0c3/skills/verification-before-completion/SKILL.md) 中声明必须对应实际命令与输出的证据方法。
- 适配：移除 awesome-copilot 仓库投稿规则、GitHub MCP 要求及通用提示词；衔接 GitLab MR、独立仓库、hcp-docs baseline、现有 OpenSpec 与 doc-tool。
- `scripts/collect-git-evidence.ps1` 是本项目少量自研的只读适配器，不是上游原文件。它把重复 Git 取证固定为显式单仓库查询，便于多工具共用，无自动 Hook、依赖安装、提交或网络操作。
- 不复制 quality-playbook、review-and-refactor、自动提交 Hook 或整个审查框架。
- 只维护 `.agents/skills/workspace-change-review/`；Claude 副本逐字节同步。上游更新需审查差异、引用范围、许可证和风险，不自动覆盖。
