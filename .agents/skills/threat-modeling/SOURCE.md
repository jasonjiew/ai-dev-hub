# 来源与适配

- **OWASP Threat Dragon (Threat-Dragon-ng v2.6.x)**: 遵循 OWASP 官方 Threat Dragon v2 JSON Schema 数据结构规范，生成原生可编辑架构与数据流图。
- **STRIDE 方法论与 AppSec 威胁建模规范**: 遵循业内通用 STRIDE-per-element 原则（Flow: TID, Store: TRID, Process: STRIDE, Actor: SR）以及基于真实源码证据（注解、路由、加解密、DB交互）的威胁取证方法。
- **Threat Dragon Engine**: 团队研发的轻量化威胁建模排版与构建引擎（位于对应业务子仓库 `tools/threat_dragon_engine/`），支持六层架构分层排版、避障通道走线、双重健康度校验及 GUI 双向增量同步。
- **维护原则**: 本目录为自包含发布源，安装到用户级 Skill 目录后直接使用，不依赖外部仓库链接。

## 本地改动

- 2026-10-21：HCP 引擎示例使用获准的本地证据目录；路径随当前布局维护，方法与引擎实现未改。
- 2026-12-21：1.2.0 自包含改造，移除指向 Skill 目录外的相对链接。
