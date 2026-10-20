# attic/distribution：已暂停的独立仓分发

这里冻结存放独立仓分发相关的全部内容，见 [ADR-0001](../../docs/adr/0001-pause-distribution.md)：

- 代码：`ai_pack.py`、`export_ai_pack.py`、`validate_ai_pack.py`
- 测试
- 配置与 schema：profiles、ai-workflow schema、package-version
- 文档：维护教程、v0.2 架构文档

核心规则不再引用这些内容，日常任务也不读。

## 重新启用的条件

满足以下三项，才考虑重新启用：

1. 有真实的独立项目需要只克隆业务仓就能使用本工作流。
2. 已评估宿主的原生能力（Claude/Codex 插件、Skills 市场）和直接引用父仓的成本。
3. 维护者单独获得授权。

## 启用步骤

1. 把文件 `git mv` 回原来的位置：`scripts/`、`scripts/tests/`、`workflows/profiles/`、`workflows/schemas/`、`workflows/package-version.json`、`docs/maintenance.md`。`ai_pack.py` 依赖 `scripts/workflow.py`，要放在同一目录。
2. 用 `scripts/tests` 跑测试。
3. 在 AGENTS 路由中加回入口，并跑 `evals/workflow` 回归。
