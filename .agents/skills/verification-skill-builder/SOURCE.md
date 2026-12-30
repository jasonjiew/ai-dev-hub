# 方法来源

Lauren Tan（poteto）的 pstack（MIT）：<https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/create-verification-skill/SKILL.md>、<https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-prove-it-works/SKILL.md>、<https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-test-behavior-not-implementation/SKILL.md>。本 Skill 为中文独立适配，不导入 Cursor 路径、控制工具或自动发布，不假设 Codex/Gemini/Claude 的实际运行能力。原始工程方法与公司审批、真实运行证据分开。

## 本地改动

- 视觉等价按 [Visual Parity](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode/playbooks/visual-parity.md) 的固定基线和逐状态差异检查适配。只有明确的视觉契约才启用。可选 PNG 对照工具为本仓实现，解码后按 [Pillow 通道差值](https://pillow.readthedocs.io/en/stable/reference/ImageChops.html#PIL.ImageChops.difference)核对 RGBA，不代替项目驱动。

- 2026-12-30（1.3.0）：来源固定到提交 `af458a9b16b38f5777f6961c27cd628910380dfa`，补 MIT 许可全文；按 [create-verification-skill](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/create-verification-skill/SKILL.md) 的功能地图和 [maintain-verification-skill](https://github.com/cursor/plugins/blob/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/maintain-verification-skill/SKILL.md) 增加功能地图与维护流程。未引入：每功能一个子 Agent、自动提 PR、Cursor 目录约定。
