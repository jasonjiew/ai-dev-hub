# 来源与适配

- 上游：[obra/superpowers](https://github.com/obra/superpowers)，MIT，固定提交 `bb92a77741419a4ab5f06e711a283343f1ada0c3`。
- 方法来源：[systematic-debugging/SKILL.md](https://github.com/obra/superpowers/blob/bb92a77741419a4ab5f06e711a283343f1ada0c3/skills/systematic-debugging/SKILL.md)、[root-cause-tracing.md](https://github.com/obra/superpowers/blob/bb92a77741419a4ab5f06e711a283343f1ada0c3/skills/systematic-debugging/root-cause-tracing.md)。
- 保留：先调查根因、正常对照、沿调用链反向追踪、单假设最小验证。
- 适配：增加独立仓库定位、脱敏证据与验证命令卡要求。
- 未引入：启动 Hook、using-superpowers、强制调用链、固定失败次数、Bash 示例、诊断脚本、自动工作树或提交。
- 维护：本目录为自包含发布源，更新上游时先审查差异与许可，不自动下载或执行。

## 缺陷修复与性能诊断

方法取自 Lauren Tan 的 pstack，见 [MIT 许可](THIRD_PARTY_LICENSES.md)。

- [TDD](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/tdd/SKILL.md) 与已有 C-15 合并，增加失败原因核对和低成本回归路径。
- [Benchmark Checklist](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/benchmark-checklist/SKILL.md)、[Perf issue](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode/playbooks/perf-issue.md) 提供等量工作、交替测量及中位数与范围的依据。保守的区间判定为本地实现。
- [Runtime Forensics](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode/playbooks/runtime-forensics.md) 与 [Trace Forensics](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode/playbooks/trace-forensics.md) 区分现场采样与已有证据。本地只附只读摘要工具，不带自动挂接或在线注入。
- 采集示例见 [Node.js CPU profiler](https://nodejs.org/api/cli.html#--cpu-prof)，字段依据 [V8 Profiler Profile](https://chromedevtools.github.io/devtools-protocol/tot/Profiler/#type-Profile)。其他栈沿用项目工具。

## 本地改动

- 2026-10-22：明确跨仓调用方必须属于本次获准范围；方法本身不扩大授权。
- 2026-12-21：1.2.0 自包含改造，内联进仓与验证边界，移除指向 Skill 目录外的相对链接。
- 2026-12-30（1.3.0）：参考 Lauren Tan（poteto）pstack（MIT，固定提交 `af458a9b16b38f5777f6961c27cd628910380dfa`）的 [attack-the-premise](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-attack-the-premise/SKILL.md)、[fix-root-causes](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-fix-root-causes/SKILL.md)、[why](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/why/SKILL.md) 和 [bug-fix](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode/playbooks/bug-fix.md)，增加复现优先、前提检验、异常状态合法性判断、历史原因与同类排查；移除重复的授权说明，用户要求修复时可直接改。许可见 [新增来源许可](THIRD_PARTY_LICENSES.md)。
