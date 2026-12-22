# 经验卡（_work/1.2.0/cards.md）

> 规则：只有状态为 `已确认` 的经验卡才能进入 Skill。以下首批卡片来自社区工程实践与本仓已有规范摘要，均标为 `待确认`，待王杰逐条确认后再合入 Skill。

| 编号 | 场景 | 检查点（可执行的一句话） | 反例（脱敏） | 依据（提交号/文档/王杰回答） | 状态（待确认/已确认） |
| --- | --- | --- | --- | --- | --- |
| C-01 | 需求 | 需求进入开发前必须明确“做什么”与“明确不做项”，缺失不做项时先追问需求方再开工。 | 需求只写“支持导出报表”，开发自行加了定时推送，导致范围蔓延返工。 | Definition of Ready (rework.com/definition-of-ready) & 本仓 `workflows/context/company/standards.md` 开发准入 1–3 | 待确认 |
| C-02 | 需求 | 每条需求必须有可观察、可测试的验收条件（输入、动作、预期输出），拒绝“功能正常”“体验良好”等模糊描述。 | 验收标准仅写“列表查询正常”，提测后对空列表、超长字段截断产生争议。 | INVEST / Definition of Ready & 本仓 `standards.md` 开发准入 11–15 | 待确认 |
| C-03 | 需求 | 接需求时必须先列清涉及的端/仓库、外部依赖及阻塞项，跨端未对齐接口契约前不进入正式编码。 | 后端按旧字段名先写完，联调时发现前端和移动端约定字段不一致，整批返工。 | Definition of Ready (Independent) & 本仓 `standards.md` 开发准入 7–10 | 待确认 |
| C-04 | 详细设计 | 新增或修改接口必须写清协议、路径、参数必填/类型/范围/默认值、错误码语义及成功/失败示例。 | 详设只给成功 JSON 示例，未定义异常错误码，调用方把业务错误当网络超时重试。 | 本仓 `standards.md` 接口契约核对 (RD516) | 待确认 |
| C-05 | 详细设计 | 详设必须明确核心状态流转、异常分支与历史数据/存量调用兼容方案，不得只画主流程。 | 新增枚举状态未处理历史旧数据，上线后旧订单详情页直接空指针报错。 | 本仓 `standards.md` 开发准入 16–19 | 待确认 |
| C-06 | 详细设计 | 涉及资金、消息发送、状态变更或外部调用的设计，必须明确超时时间、重试策略（带退避）与幂等键。 | 回调接口未做幂等校验，第三方超时重试导致重复入账/重复发消息。 | Production Release Engineering Checklist (medium.com/engineering-playbook) & 本仓 `standards.md` 16–19 | 待确认 |
| C-07 | 开发 | 所有外部输入必须在服务端使用白名单校验（类型、长度、范围、嵌套深度），校验失败立即拒绝，不得仅依赖前端校验。 | 仅在前端表单限制长度和必填，恶意请求绕过前端直接写入超长非法数据。 | OWASP Input Validation Cheat Sheet & OWASP Secure Coding Practices | 待确认 |
| C-08 | 开发 | 鉴权与数据越权校验必须在服务端基于当前登录态执行，不得仅在 UI 隐藏按钮或信任前端传入的用户/租户 ID。 | 导出接口仅按前端传入的 `reportId` 查询，未校验归属账号，导致横向越权。 | OWASP Secure Coding Practices & AI Code Review Checklist (codepress.dev) | 待确认 |
| C-09 | 开发 | 数据库查询必须使用参数化查询，禁止拼接外部输入；禁止在代码或日志中硬编码密钥、Token 或输出患者/敏感信息。 | 排查问题时直接把完整请求头（含 Token）和用户隐私字段打印到 `info` 日志。 | OWASP Secure Coding Practices & 本仓 `standards.md` 接口契约核对 | 待确认 |
| C-10 | 开发 | 禁止空 `catch` 块或静默吞掉异常；错误处理必须记录可定位上下文，对外返回通用错误且不暴露堆栈或内部路径。 | 捕获异常后仅 `return null`，线上故障排查无任何错误日志，且接口误返回 200。 | OWASP Error Handling & Practical Checklist for AI-Generated Code (dev.to) | 待确认 |
| C-11 | 开发 | 一次提交/MR 只解决一个逻辑问题，拆分无关格式化或顺手重构，并在描述中说明改动意图与刻意不做项。 | 修一个小 Bug 的 MR 混入了 30 个文件的全仓格式化，审阅者漏掉核心逻辑缺陷。 | Google Engineering Practices (Small CLs & CL Descriptions) & 本仓 `standards.md` RD512 | 待确认 |
| C-12 | 提测 | 新增或修改核心逻辑必须附带能真正验证失败路径与边界条件的自动化测试，不得只测“开心路径”。 | 测试只断言方法被调用或 Mock 返回固定值，业务逻辑改错时测试依然全绿。 | Google Engineering Practices (Tests) & AI Code Review Checklist (codepress.dev) | 待确认 |
| C-13 | 提测 | 提测或提交前必须基于最新 HEAD 跑通目标仓既有检查命令；受环境限制未跑的项必须标明 `not-run/blocked` 及影响，不得假装通过。 | 在旧 commit 跑完单测后又改了两行配置直接提测，未复测导致启动失败。 | AI Code Review Checklist (Recheck current head) & 本仓 `standards.md` 开发内检查 | 待确认 |
| C-14 | 改BUG | 缺陷回复“已解决”必须写清根因、修复措施、真实修复提交/版本和源码位置；未提交前标“待提交”，禁止拿当前 HEAD 冒充。 | 缺陷单只回复“已修复”，测试验证时环境根本没合入对应提交，来回打回。 | 本仓 `standards.md` 缺陷回复 (RD515) | 待确认 |
| C-15 | 改BUG | 复现并修复 Bug 时优先补一个能稳定复现原缺陷的失败用例，确认修复后转绿，防止同类回归。 | 线上空指针 Bug 仅肉眼加了 `if != null`，下次重构条件被删后同一 Bug 再次复发。 | AI Code Review Best Practices (codepress.dev) | 待确认 |
| C-16 | 上线 | 数据库结构变更必须采用向后兼容的“扩展-迁移-收缩”两阶段方案，禁止在单次发布中直接删列或破坏性改字段。 | 上线脚本先删旧列，灰度期间旧版本实例仍读该列，导致全站报错。 | Production Release Engineering (Expand-Migrate-Contract) | 待确认 |
| C-17 | 上线 | 每次发布必须具备可执行的回滚方案（脚本/开关关闭步骤及数据兼容性说明），破坏性变更须额外标注“不可直接回滚”与前滚预案。 | 上线后发现指标异常，回滚镜像后发现新写入的数据格式旧版本无法解析。 | Production Release Engineering (Rollback & Go/No-Go Checklist) | 待确认 |
| C-18 | 组内同步 | 同一类打回点或线上踩坑出现两次以上时，必须提炼成“可执行的一句话检查点 + 脱敏反例”沉淀到团队经验卡并同步全组。 | 踩坑只在个人复盘文档或群聊提了一句，两周后另一位同事在同类模块再次踩坑。 | Definition of Ready Retrospective Rule & 组内质量沉淀实践 | 待确认 |
| C-19 | AI赋能 | 严禁合并自己无法逐行解释的 AI 生成代码；合并前必须核对所有新增导入包、API 和配置项是否真实存在于当前项目依赖版本中。 | AI 编造了高版本 SDK 才有的参数名，本地未跑编译或测试直接提交，CI 直接挂掉。 | Practical Checklist for Reviewing AI-Generated Code (dev.to) | 待确认 |
| C-20 | AI赋能 | AI 编写的代码不得仅靠同一个模型自审放行，且任何情况下禁止通过修改/放宽 CI、跳过测试或删除断言来“变绿”；最终合并必须由具名工程师负责。 | AI 为了让单测通过，直接删掉了原有边界断言并放宽 lint 规则，掩盖了真实回归。 | Greptile Agentic Code Review & AI Code Review Best Practices (codepress.dev) & 本仓 `standards.md` RD517 | 待确认 |
