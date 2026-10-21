# AI 研发工作空间

把业务工程放到这个目录下面，打开整个工作空间，直接向 AI 描述任务。框架提供统一的授权边界和研发方法，各业务工程保留自己的代码、文档和 Git。

## 使用

1. 下载或克隆本仓库。
2. 把业务工程放到根目录下，例如：

   ```text
   ai-dev-hub/                 ← 打开这一层
   ├─ api/                     ← 你的后端工程
   ├─ web/                     ← 你的前端工程
   ├─ project-docs/            ← 你的业务文档（如果有）
   ├─ .agents/                 ← Skills 和维护工具
   ├─ workflows/               ← 按任务加载的流程与公司约定
   ├─ AGENTS.md                ← AI 入口
   ├─ POLICY.md                ← 授权与红线
   └─ WORKFLOW.md              ← 通用研发标准
   ```

3. 在 AI 客户端打开根目录，用对话或 Agent 模式提任务，例如：

   - “解释 api 工程的登录调用链，只读，不改代码。”
   - “修复 web 工程的列表分页问题，允许修改代码和运行已有单测。”
   - “按 project-docs 中已评审的需求，在 api 和 web 中实现。”

项目名称不限；不需要注册项目、安装插件或运行初始化脚本。AI 根据根目录清单和你的任务选择工程；不能确定目标时才询问。多个工程的代码和 Git 分别管理，父框架默认忽略放入的工程目录。

## 客户端入口

- 读取 AGENTS.md 的客户端：从根目录打开后使用。
- Claude Code：根目录 CLAUDE.md 导入 AGENTS.md；按场景直接读取 .agents/skills 中的专项方法，无需安装 Skill 链接。
- GitHub Copilot：入口在 .github/copilot-instructions.md。
- JetBrains AI Assistant 聊天模式：入口在 .aiassistant/rules/；按客户端需要启用该规则。

可先问 AI：“按本工作空间的 POLICY.md，R-04 是什么？”确认它读取了框架入口。客户端本身的访问权限仍由使用者配置。

## 任务边界

每次说明目标工程、预期结果，以及允许修改、运行测试或提交的范围。规则见 [POLICY.md](POLICY.md)。框架规则是工作约定，不能替代客户端权限和人工评审。

- 普通查询、修复和审查按对应流程执行，不要求维护额外的任务表。
- 公司模板、评审、缺陷回复和正式报告需要时才读 [公司与项目约定](workflows/context/README.md)。
- 任务证据默认放根目录 evidence/，可重建产物放 _work/；二者由父仓忽略。

## 维护

- 授权边界改 POLICY.md，任务路由改 AGENTS.md，专项方法只维护 .agents/skills/，不用给不同客户端复制一套规则。
- .agents/tools/ 是可选的事实校验与静态发现工具，日常开工不需要先运行。
- 评测只由维护者在独立的 evaluation 分支中执行，不是使用主线的前置步骤。
- 维护记录见 [CHANGELOG.md](CHANGELOG.md)，检索方法见 [代码检索约定](workflows/code-search.md)。
