# Web：Vue3 / Vue2 / uni-app / 静态页面

按 [进仓规则](../repository-entry.md) 从清单、锁文件、实际 scripts 确认栈与包管理器。目标项目已有命令优先，不把历史 npm 选择施加给所有仓；不读 .env 值。

- **Vue3**：查目标页面、API 封装、统一 request、路由与状态管理。沿用同仓模式，核对后端错误码、ID 精度、token/租户、上传/下载与动态菜单的真实契约。
- **Vue2**：按本仓 Vue CLI/webpack、UI 库、Node 和依赖兼容审查，不套 Vue3/Pinia 代码。
- **uni-app**：先分 HBuilderX 与 CLI 工程，读取现有 manifest/pages 和目标平台配置；Web 预览不能代替小程序/真机行为。
- **静态 H5**：沿用现有入口与交付方式，不为无构建工程增加 npm 平台。
- **验证**：以实际 scripts 区分 typecheck、lint、build、单测、E2E 与人工验收。没有测试脚本不推断有测试；构建成功不代表业务通过。依赖安装按 R-01。
- **人工出口**：按影响检查登录、权限、字典、上传、打印和真实后端交互；页面能打开只证明该入口可打开。跨仓以 [任务契约](../task-contract.md#多仓协同) 关联接口与两端证据。

历史来源见 [S09](../context/stack-survey-evidence.md#s09)，历史卡见 [C07](../validation-cards/stack-adaptation.md#c07)，仅作定位线索。
