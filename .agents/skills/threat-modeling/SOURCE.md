# 来源与适配

- **OWASP Threat Dragon (Threat-Dragon-ng v2.6.x)**: 遵循 OWASP 官方 Threat Dragon v2 JSON Schema 数据结构规范，生成原生可编辑架构与数据流图。
- **STRIDE 方法论与 AppSec 威胁建模规范**: 遵循业内通用 STRIDE-per-element 原则（Flow: TID, Store: TRID, Process: STRIDE, Actor: SR）以及基于真实源码证据（注解、路由、加解密、DB交互）的威胁取证方法。
- **Threat Dragon Engine**: 本项目通用研发的轻量化威胁建模排版与构建引擎（位于各业务子仓库 `tools/threat_dragon_engine/`），支持六层架构分层排版、避障通道走线、双重健康度校验及 GUI 双向增量同步。
- **权威维护原则**: 只维护 `.agents/skills/threat-modeling/` 权威源；Claude 经 `.claude/skills` 相对软链接读取同一目录，不维护副本，见 [维护](../../../README.md#维护)。

## 本地改动

- 2026-10-21：HCP 引擎示例的模型输出路径改为外部 lab 的 artifacts/evidence，配合框架、评测与本地资料分离；方法与引擎实现未改。
