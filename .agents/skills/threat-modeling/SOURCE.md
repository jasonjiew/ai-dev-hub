# 来源与适配

- **OWASP Threat Dragon (Threat-Dragon-ng v2.6.x)**: 遵循 OWASP 官方 Threat Dragon v2 JSON Schema 数据结构规范，生成原生可编辑架构与数据流图。
- **STRIDE 方法论与 AppSec 威胁建模规范**: 遵循业内通用 STRIDE-per-element 原则（Flow: TID, Store: TRID, Process: STRIDE, Actor: SR）以及基于真实源码证据（注解、路由、加解密、DB交互）的威胁取证方法。
- **Threat Dragon Engine**: 本项目通用研发的轻量化威胁建模排版与构建引擎（位于各业务子仓库 `tools/threat_dragon_engine/`），支持六层架构分层排版、避障通道走线、双重健康度校验及 GUI 双向增量同步。
- **权威维护原则**: 只维护 `.agents/skills/threat-modeling/` 权威源；客户端经 AGENTS.md 的场景链接读取同一目录，不维护副本，见 [维护](../../../README.md#维护)。

## 本地改动

- 2026-10-21：HCP 引擎示例使用获准的本地证据目录；路径随当前工作空间布局维护，方法与引擎实现未改。

## 本地改动（工作空间精简）

- 2026-10-21：适配独立父工作空间，按场景直接读取权威 Skill；公司引用调整到 workflows/context，无需 Claude 链接安装。
