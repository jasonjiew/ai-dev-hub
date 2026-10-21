# 代码影响面调查

目标：为每条验收标准找到真实改动位置，决定任务、顺序和工作量。调查结果只用于生成计划，不在最终计划表里附调用链。

## 先读项目规则

- 后端：[hcp/AGENTS.md](../../../../hcp/AGENTS.md)、[模块索引](../../../../hcp/docs/MODULES.md)
- 前端：[hcp-boot-ui/AGENTS.md](../../../../hcp-boot-ui/AGENTS.md)
- 通用：[WORKFLOW.md](../../../../WORKFLOW.md)、[change §开发实现](../../../../workflows/change.md#开发实现)

技术栈以 POM/package.json 和锁文件为准：后端 Java 8、Spring Boot 2.7；前端 Vue 3、TypeScript 4.9、Vite 4。不要按目录名猜框架。

## 调查顺序

1. 把需求拆成验收标准，每条标准写一个待回答的问题。
2. 用模块索引定位候选模块，再定向搜索入口；不要全仓扫描。
3. 沿入口读实现、契约、数据、调用方和测试。
4. 记录影响面：模块/文件、接口、DTO/VO/Entity、Mapper/XML、DB、MQ、配置、页面、测试。
5. 找不到实现或契约时，停下并生成“需求/代码确认”任务；不猜表名、字段、错误码。

有 `codegraph_explore` 时用它查符号和调用链；索引结果只作线索，最终以源码为准。没有索引就用 `Grep`/`Glob`，限定模块或文件类型。

## 后端检查

| 层 | 要看什么 |
|---|---|
| Controller / Feign | 路径、方法、参数、返回、状态码、权限注解、调用方 |
| Service | 业务规则、事务边界、幂等/重试/补偿、失败分支 |
| Mapper / XML | SQL、查询条件、排序/分页、字段映射、索引和扫描范围 |
| Entity / DTO / VO | 字段增删、序列化、空值、精度、Long/ID 字符串约定 |
| DB | `db/migration` 增量、历史数据、回填、索引、锁、回滚 |
| MQ / Job | topic/consumer group、消息 schema、幂等、顺序、重试 |
| 配置 | Nacos key、默认值、环境差异、缺失行为 |
| 安全 | 认证/授权、租户/患者隔离、敏感数据日志、签名/证书 |

改动公开接口或共享字段时，必须查所有调用方：Feign Client、其他 biz、前端 API、导出、消息消费方。

## 前端检查

| 位置 | 要看什么 |
|---|---|
| `src/views/<biz>` | 页面入口、表单/列表/详情、正常/空/失败/加载状态 |
| `src/api/<biz>` | URL、方法、参数、返回结构、错误处理 |
| `src/router` / 菜单/权限 | 路由、动态菜单、`v-auth`、产品差异 |
| `src/i18n` | 用户文案、语言 key、产品文案 |
| `src/hooks` / `src/components` | 可复用表格、字典、消息、权限能力 |
| 构建 | `build:ks` / `build:kl` 哪个产品受影响 |

前端没有声明测试/typecheck 脚本；计划里不要把“跑单测”写成默认任务。页面验收要写手工检查项。

## 跨端/契约检查

- 接口：请求/响应、错误码、分页/排序/筛选、序列化、兼容旧版本。
- 数据：Entity → DTO/VO → Mapper XML → DB → 导出/报表，逐层核对字段。
- 消息：生产者/消费者、topic、consumer group、消息 schema、重放和顺序。
- 设备/第三方：协议版本、鉴权/签名、超时、重试、幂等、联调环境。
- 安全：允许/拒绝/边界三种情况；不要只看页面是否隐藏按钮。

## 从影响面到任务

每条验收标准至少落到一行：

- 找到入口和改动点 → 生成开发任务，写明模块/功能/具体改动。
- 只找到部分实现 → 生成“代码确认/预研”任务，再排后续开发。
- 需要契约先行 → 单独生成接口/库表设计任务，放在开发任务之前。
- 需要跨端/第三方 → 单独生成联调任务，不混在开发任务里。
- 没有测试或测试数据不足 → 生成测试支持/数据准备任务。

## HCP 模块速查

- 设备：`hcp-device`、`hcp-breathe-netty`
- 患者：`hcp-patient`
- 呼吸/报告：`hcp-breathe`
- 同步/归档：`hcp-sync`
- 开放接口：`hcp-openapi`、`hcp-aggregation`
- APP 服务端：`hcp-app-server`
- 用户/权限/租户：`hcp-upms`、`hcp-auth`、`hcp-gateway`
- 公共安全/数据/Feign：`hcp-common-security`、`hcp-common-data`、`hcp-common-feign`

前端页面按 `src/views` 的业务目录找，接口按 `src/api` 找；不要从共享组件反推业务入口。

## 不要做

- 不读 `target/`、`node_modules/`、构建产物和生成文件。
- 不根据相似命名推断字段/表/接口语义。
- 不为了凑任务虚构调用链或测试。
- 不在最终计划表里输出文件清单；需要依据时用户会另行要求。
