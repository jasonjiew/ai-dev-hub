# Java 与 Spring 检查参考

先从目标模块 POM/Gradle 和规则确认 JDK、Spring、数据访问与测试版本。HCP 当前版本以 hcp/AGENTS.md 和实际 POM 为准，不能作为所有后续项目的固定版本。

- Java 8/Boot 2 项目不要求 records、Stream.toList、虚拟线程、ProblemDetail 或 jakarta 迁移；新项目同样按真实版本，不反向强制旧栈。
- 检查真实错误/空值/重复键分支；Stream/Optional 改写不能丢失合法数据、错误优先级或已有业务语义。
- 事务核对真实代理调用、自调用、异常回滚与数据库/外部系统副作用；不能仅看到 @Transactional 就认定生效。
- 按实际 MyBatis/SQL/JPA 等检查参数、查询范围、映射、分页、N+1 和并发约束；不是 JPA 项目就不套实体/仓储改造建议。
- 线程池、异步回调、超时、取消与请求上下文的生命周期匹配；不为普通同步代码新增并发机制。
- 核对接口兼容、时间/时区、Long 精度、锁/资源释放与敏感日志；缺陷结论给调用路径和触发条件。

仅取当前变更相关项，不推行架构/依赖升级。Android Java 先使用 Android 参考，不因 .java 扩展名加载 Spring 规则。

版本与常见错误方法参考 awesome-skills/code-review-skill 的 java8.md（MIT），并作本地适配；来源与许可见 [来源](../SOURCE.md) 和 [新增来源许可](../THIRD_PARTY_LICENSES.md)。
