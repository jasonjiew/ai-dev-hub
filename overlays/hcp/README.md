# Overlay：HCP 工作空间

## 默认项目

根目录没有 `workflow.workspace.json` 时，候选项目为根目录下实际存在的 `hcp`、`hcp-boot-ui`，两个都不存在就问用户。配置文件存在时以它为准，包括 `projects: []`。

本机采用分离布局：上述默认选择仅适用于根目录确实存在候选仓的工作空间。外部业务仓在 `D:/ai-workflow-lab/business/`，工具在 `D:/ai-workflow-lab/tools/`；任务中显式给出绝对路径并授权访问。`local-config/workflow.workspace.json` 不会被框架自动加载。

## 项目职责

| 目录 | 职责 |
| --- | --- |
| `hcp` | 后端实现，有自己的 AGENTS 与 Git |
| `hcp-boot-ui` | WEB 前端实现 |
| `hcp-docs` | 需求与设计文档的权威来源和回写位置；框架不复制其业务规格 |
| `doc-tool` | 文档生成/检查工具，用法见 [company/document-toolchain](../company/document-toolchain.md) |

这些是本工作空间的实例，不是其他项目必须具备的目录。PC（C#/.NET）与 Android 项目沿用各自已有文档与 Git，不强制归入 `hcp-docs`；旧文档中的“WEB(PC)”不作为 .NET 判断依据。

## 已知宿主问题（2026-10）

- 本机透明加密（Esafenet）会加密受信进程写出的源码文件；未被信任的 AI CLI（如 agy）读取这些文件得到密文，表现为 “unsupported mime type application/octet-stream”。此时按 R-06 报告“读不到”，不要猜路径或改读其他目录。需要让 CLI 读真实代码时，由 IT 将该 CLI 加入加密白名单。
- Windows 上 agy 的 `--sandbox` 可能不生效（见 [enforcement](../../enforcement/README.md#已知缺口2026-10-实测)）。这时按只读/禁测指令约束自己，并告知用户。
