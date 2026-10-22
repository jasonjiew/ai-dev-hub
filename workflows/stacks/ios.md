# iOS

工程声明确认 iOS 时才加载。本页保留已有 Objective-C/CocoaPods 适配；Swift/SwiftUI 等未专项覆盖部分沿用项目真实规则与通用审查，明确局限。

- 读取存在的工程规则、Podfile/工程非敏感信息、App 入口和目标模块；部署目标冲突先核实，不按历史报告统一版本。
- 命令取自当前 workspace/scheme/configuration 与项目文档，不自动 pod install、签名或证书操作。
- 记录 macOS、Xcode、依赖、设备与签名前提；Windows 会话不能声称已完成原生构建。未运行记 not-run，确认阻碍才为 blocked。
- 真机安装、BLE、WiFi 配网、测量与后台行为按实际变更验收；模拟器不代替硬件/签名测试，安全场景按公共分级。

历史来源 [S10](../context/stack-survey-evidence.md#s10) 与 [C06](../validation-cards/stack-adaptation.md#c06) 只在维护或查来源时加载。
