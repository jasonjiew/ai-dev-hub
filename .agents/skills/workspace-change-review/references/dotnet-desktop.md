# C#/.NET 与桌面检查参考

先核对 csproj/sln、global.json、TargetFramework、LangVersion、平台目标及真实 UI 依赖；区分 .NET Framework/.NET 与 WPF、WinForms、Avalonia 等。服务端/控制台只使用相关通用 .NET 项，不套桌面 UI 规则。

- 不要求旧项目采用 C# 12、.NET 8、nullable、IAsyncDisposable 或新语法；必须确认语言/目标框架实际支持。
- 桌面 UI 线程、后台任务与 Dispatcher/Invoke/绑定更新遵守实际框架；核对窗口关闭后回调、重复订阅和跨线程状态访问。
- .Result/.Wait 是否阻塞 UI，或因等待返回同一同步上下文而存在死锁条件；不能只见该写法就宣称一定死锁。
- 普通可等待操作关注 Task 与取消/异常传播；async void 在 UI 事件入口可能合法，核对其异常与生命周期，而不是一律报错。
- ConfigureAwait(false) 只在适当库边界讨论，不能机械加在需要 UI 上下文的代码；取消令牌按操作实际契约传递。
- 流、句柄、图像、串口/设备连接、定时器及事件订阅的拥有者与释放时机清楚；async disposal 仅在真实支持且有需要时使用。
- 对文件/本地数据库/缓存、升级兼容与关闭保存流程检查真实错误后果；EF Core/ASP.NET 专属建议仅在依赖和任务确实涉及时采用。
- 沿用已有 MSTest/NUnit/xUnit 或 UI/设备验收，不自动引入测试框架。命令行构建与桌面运行/交互验证分开说明。

本参考尚未在真实 PC 业务仓验证，仅作为通用审查提示。异步、取消、资源方法参考 awesome-skills/code-review-skill 的 csharp.md（MIT）；桌面生命周期与旧版本约束为本地适配，移除了上游 ASP.NET/.NET 8 默认前提。

来源与许可见 [来源](../SOURCE.md) 和 [新增来源许可](../THIRD_PARTY_LICENSES.md)。
