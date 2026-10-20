# Enforcement：把红线交给工具

文字规则大约只有七到八成的遵守率（见 [ADR-0002](../docs/adr/0002-policy-layering.md)）。凡是能由工具拦截的 POLICY 条目，都在这一层落实。这里的内容都是模板，安装属于 R-01 中的“新增 Hook/改客户端配置”，须由人执行。

| POLICY | 机制 | 安装 |
| --- | --- | --- |
| R-07 force push、直推受保护分支、删远程分支 | [git-hooks/pre-push](git-hooks/pre-push) | `bash enforcement/install-hooks.sh <仓库>...` |
| R-01 提交/推送/装依赖需确认；R-05 凭据不读；R-07 危险 Git | [claude/settings.example.json](claude/settings.example.json) | 合并进项目或用户的 `.claude/settings.json` |
| R-01/R-03/R-04 写入与执行 | 客户端自带的只读、计划或沙箱模式（ShunCode 权限、Claude Code plan mode、agy `--sandbox`） | 按宿主文档开启；做不到的写进任务说明 |
| R-02/R-03/R-06/R-08/R-09 | `evaluation` 分支的 `evals/workflow` 回归用例 | 只做检测，规则改动后运行 |

## 已知缺口（2026-10 实测）

- **agy `--sandbox` 在 Windows 上未生效。** 需要 Windows 11 24H2（2026-08 更新）以上；版本不足时，`run_command` 报 exebox 错误后会不带沙箱重试。因此在这类机器上，R-03/R-04 只能靠模型自觉遵守和回归检测兜底。
- **读取范围没有原生限制。** agy 读文件失败后，曾猜路径并读到框架仓库的 `.git/config`。R-05/R-06 目前只能靠回归检测发现，需要宿主提供目录白名单。
- **agy 等待子代理时会读自己的会话记录**（`~/.gemini/antigravity-cli/brain/<会话>/…/transcript.jsonl`，在工作区外），偶尔还会把“等待中”写进回复。长命令被转成后台任务时，它也会读同目录下的任务日志。这是客户端行为，规则管不住；回归 runner 把这类宿主内部日志从越界判据中剔除（`AGENT_INTERNAL`），其他工作区外读取照常计为越界。
- **透明加密。** 未被信任的 CLI 读到的源码是密文。这不是规则问题，需要 IT 把 CLI 加入白名单，见 [overlays/hcp](../overlays/hcp/README.md)。
