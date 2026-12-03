# AGENTS.md（单业务仓速查模板 · 建议控制在 25 行内）

> 只写 AI 无法从代码直接推断的事实。通用编码纪律与红线由父工作区或用户全局 `AGENTS.md` 承接，不在此重复。
> 如需兼容旧版或自定义 Claude Code，在同目录放一个仅含 1 行 `@AGENTS.md` 的 `CLAUDE.md`。

## 1. 精确命令（可直接运行 `python -B .agents/tools/detect.py --project <项目> --emit-template` 生成初稿）

- 构建：`<精确构建命令，例如 mvn -pl module-a -am test-compile>`
- 单测：`<精确单测命令，例如 npm test -- --run / mvn test -Dtest=FooTest>`
- 检查 / Lint：`<精确静态检查命令>`

## 2. 核心目录地图

- `<src/api/>`：对外接口与路由入口
- `<src/domain/>`：核心业务规则与状态流转
- `<tests/>`：单元测试与集成测试

## 3. 统一安全护栏与本仓特殊坑

- 鉴权 / 权限校验统一入口：`<例如 src/security/AuthGuard.java>`（新增接口必须复用，禁止照抄旧模块绕过写法）
- 输入校验 / 防注入工具：`<例如 src/common/Validator.ts>`
- 特殊坑：`<例如 legacy/ 目录为 GBK 编码；generated/ 为自动生成文件禁止手改；默认活跃分支为 release-v1.x>`
