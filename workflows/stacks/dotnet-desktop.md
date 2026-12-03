# Windows PC：.NET 桌面与遗留打印

按 [进仓规则](../repository-entry.md) 确认 csproj/sln、目标框架、语言级别、WinForms/WPF、x86/x64 与实际 BuildTools。受控文件和 GBK/BOM 按项目约定处理，不用别仓命令覆盖本仓。

## WinForms / 分层与黄金样本

- 从引用关系确定构建顺序；核实 Configuration、Platform、目标框架包及已有依赖。不要用全量构建或共享 install/restore 掩盖缺失前提。
- 项目有 Golden/Snapshot 工具时沿用其 Verify 模式；数据集、基线版本、x86/STA、字体/DPI、渲染环境需要匹配。
- 数值/结构化结果与像素差异分别判定；差异先调查，不能自动 Capture、Bootstrap 或接受新基线。
- MSTest TRX 可按 [测试真相](../test-truth.md) 解析；黄金 JSON 使用项目现有检查，不强转成虚构的通用格式。

## WPF / MVVM 与串口

读取真实 App、目标 ViewModel、协议与线程切换。核对旧 packages.config、外部 DLL 与实际打包方式，不清理项目用作依赖的 bin。设备配置/回读、串口、条码、取消和关闭过程按影响验收。

## 遗留 WinForms / 打印与部署

独立核对旧 .NET 目标包、平台、WinSpool 和驱动。构建、真机打印、安装升级分别记结果；实际 A4/A5、离线/断纸、多语言、PDF 需要对应环境。沿用人工打包或现有流水线，项目未采用 Inno 时不补造 Inno 配置。

- **密文 / 受控工程熔断**：读取 `.csproj` / 源码遇二进制头、乱码或 XML 根级数据无效时立即熔断标 `blocked`，可用 `git -C <仓> show HEAD:<文件>` 区分仓库密文与本机透明加密，严禁强行覆写。
历史依据见 [S01/S04/S07/S12](../context/stack-survey-evidence.md)，人工卡见 [C03/C04](../validation-cards/stack-adaptation.md)；历史 ref 不代表当前活跃分支。
