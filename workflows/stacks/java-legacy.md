# 遗留 Java：WAR、地区模块与 Dubbo

按 [进仓规则](../repository-entry.md) 确认当前 ref、目标地区/客户、编码、JDK 与真实模块结构。版本、profile 和构建方式归业务仓维护。

## WAR / JSP 与地区模块

- 先列目标地区模块、共享代码、容器/profile 和受影响调用方，按 [地区隔离](../repository-entry.md#地区模块隔离) 处理；不改注释依赖来试构建。
- 根/parent 的 JDK 声明冲突先核实；确认当前 Maven、私有源和目标容器前提后使用已有打包卡，不把其他项目 WebLogic/Tomcat 参数套过来。
- 打包卡跳过测试时只报告构建结果。地区页面、打印、导出、数据库与真实容器验证按验收分开记。

## Boot / Dubbo 与独立仓群

- 读取真实 api 契约、REST/Dubbo 入口与声明版本；独立小仓和无根 POM 的多子项目不当成 reactor 工程。
- 共享契约明确维护者；公共库已有版本/来源须确认，不自动 install 或改远程仓库解决构建。
- JDK、依赖源、注册中心、数据库按目标调用实际需求核对；未探测为 not-run，已知不可达才为 blocked。
- 编译产物不当源码检索；设备长连接与报表等实际行为单列联调。

- **防跳测硬反射**：执行 Maven 单测时显式追加 `-DskipTests=false -Dmaven.test.skip=false -Dmaven.test.failure.ignore=false`，只认 `Tests run > 0` 与 `Failures: 0`，严禁将退出码 0 当作通过。
测试按 [测试真相](../test-truth.md)，历史依据见 [S06](../context/stack-survey-evidence.md#s06)，历史命令卡见 [C01](../validation-cards/stack-adaptation.md)。
