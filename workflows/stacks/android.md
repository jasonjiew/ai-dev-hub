# Android：多模块、渠道与设备

按 [进仓规则](../repository-entry.md) 确认 AGP、Gradle、SDK、JDK、Java/Kotlin 以及真实 UI/存储/路由栈。读取已有工程入口与目标源集，不读取签名口令、JKS 或 local.properties。

## 现代多模块

- 先确认目标 app、feature/library、flavor、buildType 和源集大小写；从实际任务/脚本确定命令，不凭模板生成任务名。
- `compileOnly` 库独立编译不能验证宿主 app；受影响渠道分别记录 assemble、单元测试、instrumentation 与报告。生成物追生成源修改。
- 使用实际存在的 Wrapper（Windows 通常为 gradlew.bat），不假定每仓都有。版本号若依赖 Git 历史，记录完整/浅克隆条件。
- JUnit 可交 [报告解析器](../test-truth.md)；lint、模板用例、assemble 通过分别报告，不能升级为业务测试通过。

## 遗留单体与外部 SDK

- 按目标仓确认旧 AGP/Gradle/JDK 配套、私有源/本地 AAR、渠道及 DeviceManager APK/AIDL 契约。不套现代仓工具链，不自动升级依赖。
- 缺依赖或设备先保留具体前提；未执行为 not-run，确认阻碍才为 blocked。

## 真机出口

按改动选择双渠道安装/升级、BLE 授权与重连、测量回传、OTA、后台、隐私、多语言或跨应用协议。模拟器与 Mock 分开记录，签名和发布由项目已有流程管理。安全分级按 WORKFLOW，不沿用历史会话的“不做 L3”作为永久限制。

历史依据见 [S05/S10](../context/stack-survey-evidence.md)，历史命令卡见 [C05](../validation-cards/stack-adaptation.md)；实际版本须重新核对。
