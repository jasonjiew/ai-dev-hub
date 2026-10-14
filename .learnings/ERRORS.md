# 工作区维护中的操作纠正

## [ERR-20261014-001] 规则文件与路径发现

**Logged**: 2026-10-14
**Priority**: low
**Status**: resolved
**Area**: docs

读取 doc-tool/AGENTS.md 及 pyproject.toml 时发现文件不存在，旧 WORKFLOW 声明“已有 AGENTS.md”不准确。只读发现同时确认 hcp-docs 无根规则，doc-tool 当前 CLI 已新增 capabilities 等命令，不能把旧整改计划当当前实现状态。

纠正：缺失如实记录、不代建；父流程已修正，工具调用参数以实际解析器/便携 capabilities 为准，源码存在不代表运行验收完成。批量文件搜索先限定目标与文件类型，避免 engine/deps 目录淹没结果。

## [ERR-20261014-002] apply_patch 同路径操作

**Logged**: 2026-10-14
**Priority**: low
**Status**: resolved
**Area**: config

一次补丁同时对 WORKFLOW.md Delete/Add 被工具以“multiple operations target”拒绝，未发生写入。已改为读取当前内容后用单一 Update 操作，保留可审阅差异，不使用删除再创建序列。

## [ERR-20261014-003] 宿主Python与YAML检查入口

**Logged**: 2026-10-14
**Priority**: low
**Status**: pending
**Area**: infra

系统Python3.13启动出现getpath Invalid argument；-E未解决。bundled Python可运行，但无PyYAML；借用已有系统site-packages的yaml目录也未提供safe_load/YAMLError，内置quick_validate未完成。未安装、复制依赖或修宿主配置，改作基本元信息/引用与独立行为检查并明确内置检查未通过。

建议由独立工具维护任务核对稳定运行时与完整PyYAML，而不是业务任务临时装包。父workflow.py保持标准库，不依赖该环境。
