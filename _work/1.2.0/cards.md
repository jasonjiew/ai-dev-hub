# 经验卡（_work/1.2.0/cards.md）

> 规则：只有状态为 `已确认` 的经验卡才能进入 Skill。以下 20 条卡片已于 2026-12-21 经王杰确认按建议采纳。

> **待确认卡（`C-21`–`C-40`，共 20 条，当前 0 条进入 Skill）快速评审分级索引**：
> - **建议优先确认合入（高发线上事故/资损/OOM 类，10 条）**：`C-21`（事务内禁外部调用）、`C-22`（并发乐观锁防丢失更新）、`C-25`（异步/定时任务幂等与防重入）、`C-26`（MQ 禁明文敏感数据）、`C-27`（强制分页与防 N+1）、`C-32`（上传白名单与防路径穿越）、`C-33`（大批量流式导出防 OOM）、`C-34`（API 兼容与弃用过渡期）、`C-36`（金额定点计算）、`C-40`（异常防重复刷屏告警）。
> - **可按业务场景分批确认（10 条）**：`C-23`/`C-24`（缓存一致性与热点降级）、`C-28`（前端防连点与过期响应丢弃）、`C-29`/`C-30`（移动端弱网幂等与服务端权威状态）、`C-31`（结构化日志与 Trace ID）、`C-35`（UTC 统一时区）、`C-37`/`C-39`（特性开关生命周期与双路径测试）、`C-38`（依赖锁文件固定版本）。

| 编号 | 场景 | 检查点（可执行的一句话） | 反例（脱敏） | 依据（提交号/文档/王杰回答） | 状态（待确认/已确认） |
| --- | --- | --- | --- | --- | --- |
| C-01 | 需求 | 需求进入开发前必须明确“做什么”与“明确不做项”，缺失不做项时先追问需求方再开工。 | 需求只写“支持导出报表”，开发自行加了定时推送，导致范围蔓延返工。 | Definition of Ready & `standards.md` 开发准入 1–3；王杰确认（2026-12-21） | 已确认 |
| C-02 | 需求 | 每条需求必须有可观察、可测试的验收条件（输入、动作、预期输出），拒绝“功能正常”“体验良好”等模糊描述。 | 验收标准仅写“列表查询正常”，提测后对空列表、超长字段截断产生争议。 | INVEST / Definition of Ready & `standards.md` 开发准入 11–15；王杰确认（2026-12-21） | 已确认 |
| C-03 | 需求 | 接需求时必须先列清涉及的端/仓库、外部依赖及阻塞项，跨端未对齐接口契约前不进入正式编码。 | 后端按旧字段名先写完，联调时发现前端和移动端约定字段不一致，整批返工。 | Definition of Ready (Independent) & `standards.md` 开发准入 7–10；王杰确认（2026-12-21） | 已确认 |
| C-04 | 详细设计 | 新增或修改接口必须写清协议、路径、参数必填/类型/范围/默认值、错误码语义及成功/失败示例。 | 详设只给成功 JSON 示例，未定义异常错误码，调用方把业务错误当网络超时重试。 | `standards.md` 接口契约核对 (RD516)；王杰确认（2026-12-21） | 已确认 |
| C-05 | 详细设计 | 详设必须明确核心状态流转、异常分支与历史数据/存量调用兼容方案，不得只画主流程。 | 新增枚举状态未处理历史旧数据，上线后旧订单详情页直接空指针报错。 | `standards.md` 开发准入 16–19；王杰确认（2026-12-21） | 已确认 |
| C-06 | 详细设计 | 涉及资金、消息发送、状态变更或外部调用的设计，必须明确超时时间、重试策略（带退避）与幂等键。 | 回调接口未做幂等校验，第三方超时重试导致重复入账/重复发消息。 | Production Release Engineering Checklist & `standards.md` 16–19；王杰确认（2026-12-21） | 已确认 |
| C-07 | 开发 | 所有外部输入必须在服务端使用白名单校验（类型、长度、范围、嵌套深度），校验失败立即拒绝，不得仅依赖前端校验。 | 仅在前端表单限制长度和必填，恶意请求绕过前端直接写入超长非法数据。 | OWASP Input Validation & Secure Coding；王杰确认（2026-12-21） | 已确认 |
| C-08 | 开发 | 鉴权与数据越权校验必须在服务端基于当前登录态执行，不得仅在 UI 隐藏按钮或信任前端传入的用户/租户 ID。 | 导出接口仅按前端传入的 `reportId` 查询，未校验归属账号，导致横向越权。 | OWASP Secure Coding & AI Code Review Checklist；王杰确认（2026-12-21） | 已确认 |
| C-09 | 开发 | 数据库查询必须使用参数化查询，禁止拼接外部输入；禁止在代码或日志中硬编码密钥、Token 或输出患者/敏感信息。 | 排查问题时直接把完整请求头（含 Token）和用户隐私字段打印到 `info` 日志。 | OWASP Secure Coding & `standards.md` 接口契约核对；王杰确认（2026-12-21） | 已确认 |
| C-10 | 开发 | 禁止空 `catch` 块或静默吞掉异常；错误处理必须记录可定位上下文，对外返回通用错误且不暴露堆栈或内部路径。 | 捕获异常后仅 `return null`，线上故障排查无任何错误日志，且接口误返回 200。 | OWASP Error Handling & AI-Generated Code Checklist；王杰确认（2026-12-21） | 已确认 |
| C-11 | 开发 | 一次提交/MR 只解决一个逻辑问题，拆分无关格式化或顺手重构，并在描述中说明改动意图与刻意不做项。 | 修一个小 Bug 的 MR 混入了 30 个文件的全仓格式化，审阅者漏掉核心逻辑缺陷。 | Google eng-practices (Small CLs) & `standards.md` RD512；王杰确认（2026-12-21） | 已确认 |
| C-12 | 提测 | 新增或修改核心逻辑必须附带能真正验证失败路径与边界条件的自动化测试，不得只测“开心路径”。 | 测试只断言方法被调用或 Mock 返回固定值，业务逻辑改错时测试依然全绿。 | Google eng-practices (Tests) & AI Code Review Checklist；王杰确认（2026-12-21） | 已确认 |
| C-13 | 提测 | 提测或提交前必须基于最新 HEAD 跑通目标仓既有检查命令；受环境限制未跑的项必须标明 `not-run/blocked` 及影响，不得假装通过。 | 在旧 commit 跑完单测后又改了两行配置直接提测，未复测导致启动失败。 | AI Code Review Checklist & `standards.md` 开发内检查；王杰确认（2026-12-21） | 已确认 |
| C-14 | 改BUG | 缺陷回复“已解决”必须写清根因、修复措施、真实修复提交/版本和源码位置；未提交前标“待提交”，禁止拿当前 HEAD 冒充。 | 缺陷单只回复“已修复”，测试验证时环境根本没合入对应提交，来回打回。 | `standards.md` 缺陷回复 (RD515)；王杰确认（2026-12-21） | 已确认 |
| C-15 | 改BUG | 复现并修复 Bug 时优先补一个能稳定复现原缺陷的失败用例，确认修复后转绿，防止同类回归。 | 线上空指针 Bug 仅肉眼加了 `if != null`，下次重构条件被删后同一 Bug 再次复发。 | AI Code Review Best Practices；王杰确认（2026-12-21） | 已确认 |
| C-16 | 上线 | 数据库结构变更必须采用向后兼容的“扩展-迁移-收缩”两阶段方案，禁止在单次发布中直接删列或破坏性改字段。 | 上线脚本先删旧列，灰度期间旧版本实例仍读该列，导致全站报错。 | Production Release Engineering (Expand-Migrate-Contract)；王杰确认（2026-12-21） | 已确认 |
| C-17 | 上线 | 每次发布必须具备可执行的回滚方案（脚本/开关关闭步骤及数据兼容性说明），破坏性变更须额外标注“不可直接回滚”与前滚预案。 | 上线后发现指标异常，回滚镜像后发现新写入的数据格式旧版本无法解析。 | Production Release Engineering (Rollback Checklist)；王杰确认（2026-12-21） | 已确认 |
| C-18 | 组内同步 | 同一类打回点或线上踩坑出现两次以上时，必须提炼成“可执行的一句话检查点 + 脱敏反例”沉淀到团队经验卡并同步全组。 | 踩坑只在个人复盘文档或群聊提了一句，两周后另一位同事在同类模块再次踩坑。 | Definition of Ready Retrospective Rule；王杰确认（2026-12-21） | 已确认 |
| C-19 | AI赋能 | 严禁合并自己无法逐行解释的 AI 生成代码；合并前必须核对所有新增导入包、API 和配置项是否真实存在于当前项目依赖版本中。 | AI 编造了高版本 SDK 才有的参数名，本地未跑编译或测试直接提交，CI 直接挂掉。 | Practical Checklist for Reviewing AI-Generated Code；王杰确认（2026-12-21） | 已确认 |
| C-20 | AI赋能 | AI 编写的代码不得仅靠同一个模型自审放行，且任何情况下禁止通过修改/放宽 CI、跳过测试或删除断言来“变绿”；最终合并必须由具名工程师负责。 | AI 为了让单测通过，直接删掉了原有边界断言并放宽 lint 规则，掩盖了真实回归。 | Greptile & AI Code Review Best Practices & `standards.md` RD517；王杰确认（2026-12-21） | 已确认 |
| C-21 | 开发 | 禁止在数据库事务内发起外部 HTTP/RPC 调用，防止慢响应拉长事务持锁时间并打满数据库连接池。 | 下单事务内同步调第三方通知接口，对方超时 30 秒拖死全部业务连接池。 | Community: Making API Calls within a Transaction Boundary & Connection Pool Exhaustion Guide | 待确认 |
| C-22 | 开发 | 存在并发修改的共享记录（库存、配额、状态机）必须使用版本号乐观锁或悲观锁，冲突时返回明确错误或有界退避重试，防止丢失更新。 | 两位运营同时编辑同一配置记录，后提交者直接覆盖前者修改且无任何冲突提示。 | Community: Optimistic Locking Implementation & Concurrent Updates Guide | 待确认 |
| C-23 | 开发 | Cache-Aside 写路径必须先更新数据库再删除所有受影响缓存键，并为缓存 TTL 增加随机抖动，防止脏缓存与同时失效引发雪崩。 | 先删缓存再写库，高并发下旧值被并发读重新回填，导致用户长期看到过期数据。 | Community: Redis Cache Layer Architecture Guide & AWS Builder Cache Invalidation | 待确认 |
| C-24 | 开发 | 热点缓存失效须考虑请求合并或限流降级，且核心交易校验必须以数据库为准，不得把缓存当强一致性唯一数据源。 | 缓存集群短暂重启时全量请求直接穿透数据库，导致主库 CPU 100% 不可用。 | Community: Redis Cache Layer Architecture Guide & AWS Builder Cache Invalidation | 待确认 |
| C-25 | 开发 | 异步消息消费与定时任务必须基于业务唯一键或 Tick ID 做幂等去重，定时任务配置防重入锁/并发策略，失败消息设重试上限并入死信队列（DLQ）。 | 多实例部署未加调度锁，定时结算任务同时跑出三份重复账单。 | Community: Azure Architecture Center Background Jobs & Distributed Cron Checklist | 待确认 |
| C-26 | 开发 | 禁止在异步消息队列 Payload 中明文携带密钥、Token 或敏感个人数据，仅传递受保护存储的引用 ID 由消费者按最小权限查询。 | 队列消息体直接塞入完整用户身份与凭证，死信队列排查日志直接泄露敏感信息。 | Community: Azure Architecture Center Best Practices for Background Jobs | 待确认 |
| C-27 | 开发 | 列表与搜索接口必须强制分页并校验最大页大小上限，禁止无界全表查询；禁止在循环中逐条查库（N+1 查询）。 | 列表接口未限制 `pageSize`，调用方传入 100000 导致服务 OOM 崩溃。 | Community: The N+1 Query Problem & Unbounded List Pagination Checklist | 待确认 |
| C-28 | 开发（前端通用） | 表单提交进行中必须禁用防连点，搜索/切换类异步请求须取消或丢弃过期响应，组件卸载时清理事件监听与定时器。 | 快速切换筛选条件时旧请求晚于新请求返回，页面列表被旧数据覆盖。 | Community: Frontend System Design & Frontend Engineering Pitfalls | 待确认 |
| C-29 | 开发（移动端通用） | 弱网或离线重试场景下，幂等键必须按“单次用户意图”生成并在重试时复用，禁止每次重试生成新键，且重试须设上限并明确反馈用户。 | 弱网重试逻辑每次重新生成请求 ID，网络恢复后同一提交被重复落库 3 次。 | Community: Slow Mobile Networks Idempotency Checklist | 待确认 |
| C-30 | 开发（移动端/边缘端通用） | 关键写操作在弱网断连或切后台恢复时必须以服务端权威结果为准，不得仅凭客户端按钮禁用或本地内存状态判定业务成功。 | 请求发出后 App 被系统杀进程，用户重开后以为失败再次提交，产生重复单据。 | Community: Mobile Observability Architecture & Store-and-Forward Design | 待确认 |
| C-31 | 开发 | 关键业务入口与跨服务调用必须输出结构化日志并透传关联 ID（Trace/Correlation ID），字段名保持稳定，预期业务分支不得打 `ERROR`。 | 线上多服务串联失败时日志无关联 ID，排查只能靠秒级时间戳人工对表。 | Community: Structured Logging PR Review & OpenObserve Logging Best Practices | 待确认 |
| C-32 | 开发 | 文件上传必须在服务端按白名单校验扩展名与真实文件头（不信 `Content-Type`），限制大小、重命名为系统生成名并存放在 Web 根目录外，防路径穿越。 | 直接用前端上传的原文件名拼接磁盘路径，被传入 `../` 覆盖服务器配置文件。 | OWASP File Upload Cheat Sheet & REST Security Cheat Sheet | 待确认 |
| C-33 | 开发 | 大批量数据导出或下载必须限制单次规模并采用流式/分页或异步生成，禁止一次性将全量结果集加载到内存导致 OOM。 | 导出全年明细时一次性查全表装入内存生成 Excel，触发容器 OOM 重启影响同节点其他接口。 | OWASP REST Security Cheat Sheet & Production Performance Best Practices | 待确认 |
| C-34 | 详细设计 | 公共或跨端 API 变更必须区分兼容与破坏性改动；未经过弃用通知、调用监控与版本过渡期前，禁止直接删字段、改类型或收紧必填校验。 | 后端直接把响应字段从字符串改为数组，未发版本过渡通知导致老版本客户端首页崩溃。 | Community: API Backward Compatibility & Deprecation Plan Checklist | 待确认 |
| C-35 | 开发 | 服务端存储与跨端传输时间统一使用 UTC（ISO 8601 带时区标识），仅在展示层按明确时区转换，禁止用无时区本地时间做跨区比较。 | 客户端传本地无时区时间字符串，跨时区或夏令时切换时出现账单/记录归属日期错乱。 | Community: Data Quality Playbook & OpenObserve Logging Best Practices | 待确认 |
| C-36 | 开发 | 涉及金额、费率、计费或高精度测量值计算必须使用定点数/十进制类型（或最小整数单位），禁止使用二进制浮点数（`float`/`double`）直接运算比对。 | 优惠折扣用 `double` 累加导致出现 `0.01` 分差，对账校验持续报错。 | Community: Finance Data Quality Playbook | 待确认 |
| C-37 | 上线 | 临时特性开关（Feature Flag）创建时必须登记负责人与清理到期日，全量放开后及时删除旧分支，且禁止用客户端开关替代服务端鉴权。 | 过期一年的灰度开关未清理，配置误触重新开启旧分支，引发线上资损与权限绕过。 | Community: Unleash / GrowthBook / Vercel Feature Flag Lifecycle Best Practices | 待确认 |
| C-38 | 开发 | 新增或升级第三方依赖必须同时提交锁文件并固定版本，禁止在生产构建中使用浮动版本或未核实来源的依赖包。 | 未提交锁文件，CI 自动拉取了带破坏性改动的小版本升级导致生产构建异常。 | Community: Aikido Supply Chain Security Checklist | 待确认 |
| C-39 | 提测 | 使用特性开关控制核心逻辑时，自动化测试与提测验证必须同时覆盖开关“开”和“关”两条路径，防止回滚关开关时崩溃。 | 上线前只测了开关打开的新逻辑，故障回滚关闭开关后发现旧路径已被改坏直接报 500。 | Community: Vercel & Unleash Feature Flag Testing Best Practices | 待确认 |
| C-40 | 开发 | 异常只在真正处理或顶层边界记录一次完整上下文，禁止底层 `catch` 打完 `ERROR` 后又直接 `rethrow` 导致同一异常重复刷屏告警。 | Service、Controller、全局拦截器三层都打 `ERROR` 并重抛，单次超时触发三次 P1 告警风暴。 | Community: OpenObserve Logging Best Practices & Structured Logging PR Review | 待确认 |
