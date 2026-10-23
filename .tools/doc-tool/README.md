# 随仓文档工具

团队下载或克隆整个工作流后，在 AI 客户端打开工作空间即可使用文档能力。Windows 10/11 x64 的固定入口为 `DocTool/doc-tool-cli.exe`；从工作空间根目录调用：

```bash
"./.tools/doc-tool/DocTool/doc-tool-cli.exe" --version
"./.tools/doc-tool/DocTool/doc-tool-cli.exe" capabilities --format json
```

无需系统 Python、pip、PATH、环境变量或初始化。AI 从当前工作空间定位完整入口，任意工作目录调用时使用该入口的绝对路径。`.agents/tools/workflow.py doctor` 只做静态发现，使用内置 CLI 本身无需运行它。

完整保留 DocTool 运行目录及 `_internal`，其中包含 Python 与依赖。正式 Word 目录、页码刷新使用本机 Microsoft Word。模板、正文和输出放业务文档项目或获准任务目录，调用约定见 [文档工具链](../../workflows/context/company/document-toolchain.md)。

## 固定来源

- 组件：DocTool 3.0.0，构建提交 `6efd341cebc7`，构建时间 `2026-10-15T04:20:09Z`。
- 上游便携包：`DocTool-3.0.0-portable.zip`，SHA-256 `5034a00c6136a185ec3bb392eb0f42b2c38a9ad59d2b512038208ccca81ab287`。
- 来源记录及逐文件摘要：[bundle.json](bundle.json)。保留上游包的 `DocTool/` 运行组件，排除 4 份打包临时/缓存/备份文件；不包含证书安装、诊断和启动辅助脚本。
- 许可：[MIT](LICENSE)，依赖许可：[THIRD_PARTY_LICENSES.txt](DocTool/_internal/THIRD_PARTY_LICENSES.txt)。

## 维护

维护者从可信发布包更新整个运行目录，并同步版本、许可、来源摘要和文件清单。只替换 exe 会造成运行库版本不一致。运行目录作为原始字节提交，Git 不做换行转换。其他 `.tools/` 本地工具仍由父仓忽略。

2026-10-21 的原包摘要/CRC及版本/能力查询记录仅证明当时状态。维护或分发前运行 `python -B .agents/tools/maintain.py check --bundle` 核对当前 460 项发行摘要；不匹配时保留差异并核实来源或受控文件读取视图，不重写清单制造通过。正式文档构建、Word 自动化与跨机器验收须有独立运行证据。
