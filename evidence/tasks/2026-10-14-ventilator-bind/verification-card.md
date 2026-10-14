# 呼吸机绑定定向验证命令卡（未执行）

2026-10-14 只读确认测试类与6个新增方法仍在 hcp-device-biz，当前任务继续禁止子仓库构建/测试。以下供后续获准环境人工执行，命令存在不表示本次已执行，也不授权生产请求或数据库操作。

前提：已核对允许的 Java8/Maven/依赖与脱敏环境、当前HEAD和本次两文件 diff；保护已有工作树，不在当前树回退历史代码。上游模块无匹配用例的忽略只用于 reactor，必须另核对目标类确实执行。

新增9个参数化展开场景（6个方法）：

```powershell
mvn -f 'D:/ai_flow_space/hcp/pom.xml' -pl 'hcp-device/hcp-device-biz' -am '-DskipTests=false' '-Ddocker.skip=true' '-Dmaven.test.failure.ignore=false' '-Dsurefire.failIfNoSpecifiedTests=false' '-Dtest=ThirdDataServiceImplVentilatorBindingTest#test_bindVentilator_duplicateDevice_returns172+test_bindVentilator_patientBoundToAnotherDevice_returns171+test_bindVentilator_deviceAndPatientConflict_returns172RegardlessOfRowOrder+test_bindVentilator_missingPatient_returns174WithoutQueryOrWrite+test_bindVentilator_databaseDuplicate_returns172+test_bindVentilator_otherDatabaseDuplicate_propagatesException' test
```

再运行同类既有V2/解绑/回调兼容用例（包含上述新增）：

```powershell
mvn -f 'D:/ai_flow_space/hcp/pom.xml' -pl 'hcp-device/hcp-device-biz' -am '-DskipTests=false' '-Ddocker.skip=true' '-Dmaven.test.failure.ignore=false' '-Dsurefire.failIfNoSpecifiedTests=false' '-Dtest=ThirdDataServiceImplVentilatorBindingTest' test
```

依据：根POM当前Surefire 2.22.2、skipTests=true且 testFailureIgnore 为显式 true。命令请求关闭跳过/忽略，但不得假定用户属性一定覆盖 XML 字面量；以实际生效配置和 XML 结果为准，BUILD SUCCESS/退出0不能代替测试结果。执行人核对本轮目标报告 `D:/ai_flow_space/hcp/hcp-device/hcp-device-biz/target/surefire-reports/TEST-com.kscloud.hcp.device.service.impl.ThirdDataServiceImplVentilatorBindingTest.xml` 的时间/版本、tests/failures/errors/skipped，新增定向应有9个实际展开场景，失败/错误0；有跳过或数量不符按实际结果记录，不能算全部通过。

预期业务：V1设备冲突172优先，患者冲突171，缺患者174，两个活动唯一键分支172，其他唯一键异常保留；V2模式语义保持。单测通过仍不代表OpenAPI原请求、租户/厂商隔离拒绝路径或客户现场恢复通过，后续另按原脱敏请求和现场版本验证。

将真实环境、版本/差异、命令、退出码与原始报告摘要回填 incident-facts.json 的 checks，执行数量/失败/错误/跳过同时填写；再生成派生 summary，不直接编辑交付审计为通过。
