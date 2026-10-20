# Android 检查参考

先核对 Android Gradle 插件、Manifest、minSdk/targetSdk、语言与实际依赖；区分 Java/Kotlin、Views/Compose。没有真实仓库时这里只是接入参考，不代表已验证 Android 项目。

- Activity/Fragment/View、监听器、广播、定位/传感器、后台任务与资源的注册/取消/关闭匹配真实生命周期，避免销毁后回写或持有旧 Context/View。
- 网络/磁盘/数据库工作是否阻塞主线程；异步结果、重复点击、界面切换与重建是否造成状态覆盖、重复请求或副作用。
- Kotlin 协程/Flow 仅在项目使用时检查：作用域归属、取消传播、调度器与生命周期收集；不能把 CancellationException 吞成普通失败。
- Compose 检查副作用、状态与生命周期；Views 项目按其真实监听、绑定和状态恢复机制，不要求迁移 Compose、Flow、MVVM 或 Repository 分层。
- 权限、导出组件、Intent/深链、凭据与本地缓存按实际 SDK 和服务端契约核对；API 可用性不能仅凭桌面 JDK 判断。
- 登录主体切换、离线重试、进程/页面重建和敏感数据残留只按真实影响检查；客户端校验不能代替服务端隔离。
- 沿用现有单测、instrumentation 或设备验收；Gradle 成功不证明设备行为，未用模拟器/真机就不称验收通过。

Java Android 同样适用生命周期/主线程/平台项，但不套 Spring 事务或 Kotlin 专属规则。其他语言/跨端框架只用实际涉及的原生边界与通用检查，缺专项资料如实说明。

协程/Flow/监听器方法参考 awesome-skills/code-review-skill 的 kotlin.md（MIT）；Java、平台/版本边界为本地补充，不声称来自上游完整 Android 验收规范。来源与许可见 [来源](../SOURCE.md) 和 [新增来源许可](../THIRD_PARTY_LICENSES.md)。
