# Java / Spring Boot 与 Spring Cloud

按 [进仓规则](../repository-entry.md) 确认实际 ref、模块和非敏感构建信息。当前 POM、Wrapper、工具链和项目规则决定版本；历史调查不是当前环境。

- **上下文**：实际存在的 AGENTS、相关模块索引、目标 api/biz/单体模块、调用方与测试。依实际形态选择 Spring Cloud 或单体，不用仓名推断。
- **兼容**：Java 8 / Boot 2 与 Java 17+ / Boot 3 分开核对依赖、javax/jakarta、语言级别和框架 API。缺专项证据时用通用审查并说明覆盖局限，不自动升级。
- **执行**：沿用项目确认的 Maven/Gradle 命令、profile 与 reactor 范围。Maven 定向测试核对 `skipTests`、`maven.test.skip`、`testFailureIgnore` 与 Surefire/Failsafe 实际配置；命令行属性是否覆盖由当前 POM 决定。关联模块无匹配测试不能借其他模块通过冒充目标验证。
- **证据**：每个声明目标模块提供本次 JUnit 报告，静态/构建/运行各自记录。解析按 [测试真相](../test-truth.md)；报告以外还要核对验收行为、启动环境及真实依赖。
- **集成**：接口、租户、事务、缓存、MQ 和设备协议按影响面选验收；跨 Web 或 App 时关联共享契约与逐端检查。单元测试不代表真实联调。
- **交付**：代码与 MR 属于本仓；部署由项目已有方式完成，单列版本和环境。日志查询复用项目现有工具，避免父框架另造平台。

- **防跳测硬反射**：执行 Maven 单测时显式追加 `-DskipTests=false -Dmaven.test.skip=false -Dmaven.test.failure.ignore=false`，只认 `Tests run > 0` 与 `Failures: 0`，严禁将退出码 0 当作通过。
历史适配依据与命令候选见 [S02/S11](../context/stack-survey-evidence.md) 和 [C02](../validation-cards/stack-adaptation.md#c02)，仅在维护或核对来源时加载。
