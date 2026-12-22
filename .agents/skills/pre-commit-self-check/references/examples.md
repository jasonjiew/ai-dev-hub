# 提交前自查输出样例（脱敏）

## 样例一：命中多条阻断与高风险项

### 自查结论
- 检查范围：`feature/order-export`（基线 `main` → `HEAD`，变更 4 个文件）
- 结论：发现 **4 处命中**（P0 阻断 2 处，P1 建议修改 1 处，待人工核实 1 处），建议修正并复测后再提交 MR。
- 验证状态：`mvn -pl order-service test -Dtest=OrderExportServiceTest -DskipTests=false` → `passed`（用例 6 / 失败 0 / 跳过 0）

### 命中清单
| 级别 | 经验卡 | 命中位置（文件:行号） | 问题描述 | 依据 | 最小修复建议 |
| --- | --- | --- | --- | --- | --- |
| P0 阻断 | `C-08` | `src/api/ExportController.java:42` | 直接按前端参数 `tenantId` 查数据，未从当前登录态上下文校验归属 | `C-08`（OWASP Secure Coding；王杰确认） | 改为从服务端认证上下文获取当前 `tenantId`，拒绝越权请求并补越权单测 |
| P0 阻断 | `C-10` | `src/service/ExportService.java:89` | `catch (IOException e) { return null; }` 静默吞掉导出异常，接口误返回成功 | `C-10`（OWASP Error Handling；王杰确认） | 记录带请求 ID 的错误日志并抛出业务异常，返回统一错误码 |
| P1 建议修改 | `C-11` | `src/util/DateHelper.java:1-120` | 本次导出需求无关的工具类被整文件重新格式化，扩大 diff 噪音 | `C-11`（Google eng-practices & RD512；王杰确认） | 回退 `DateHelper.java` 无关改动，保持单次提交只解决一个逻辑问题 |
| 待人工核实 | `C-17` | `db/migration/V202612__add_export_flag.sql:1` | 新增表字段发布需确认旧版本应用兼容及异常时的回滚/前滚预案 | `C-17`（Release Engineering Rollback Checklist；王杰确认） | 上线前在发布单补齐回滚步骤与数据兼容核对，由人工确认窗口 |

## 样例二：零命中但存在未运行验证

### 自查结论
- 检查范围：本地暂存区（`git diff --cached`，变更 2 个文件）
- 结论：**本次 diff 未命中已确认打回点**。
- 验证状态：`not-run`（当前会话未执行测试命令；请在本地运行对应模块单测后再发起 MR）。
- 覆盖限制：仅基于当前 diff 与上下文做了静态核对，不替代人工评审或真实运行测试。
