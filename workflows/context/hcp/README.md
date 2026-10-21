# HCP 项目说明

## 适用范围

只在任务涉及根目录下的 HCP 工程时使用这些约定。工程选择遵循 AGENTS.md，不固定项目名单，也不要求外部 lab 目录。业务仓保留自己的 Git，文档工具通过已确认的可信 CLI 路径使用。

## 项目职责

| 目录 | 职责 |
| --- | --- |
| `hcp` | 后端实现，有自己的 AGENTS 与 Git |
| `hcp-boot-ui` | WEB 前端实现 |
| `hcp-docs` | 需求与设计文档的权威来源和回写位置；框架不复制其业务规格 |
| `.tools/doc-tool` | 随仓文档生成/检查工具，用法见 [company/document-toolchain](../company/document-toolchain.md) |

这些是本工作空间的实例，不是其他项目必须具备的目录。PC（C#/.NET）与 Android 项目沿用各自已有文档与 Git，不强制归入 `hcp-docs`；旧文档中的“WEB(PC)”不作为 .NET 判断依据。

## 已知宿主问题（2026-10）

- 本机透明加密（Esafenet）会加密受信进程写出的源码文件；未被信任的 AI CLI（如 agy）读取这些文件得到密文，表现为 “unsupported mime type application/octet-stream”。此时按 R-06 报告“读不到”，不要猜路径或改读其他目录。需要让 CLI 读真实代码时，由 IT 将该 CLI 加入加密白名单。
- 宿主无法执行隔离或权限限制时如实说明，继续遵守本次只读、禁测和范围要求，不把提示词约束称为硬隔离。
