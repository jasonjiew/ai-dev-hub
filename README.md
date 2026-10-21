# AI 研发工作空间

团队共用的 AI 研发工作空间：下载项目，放入工程，打开根目录即可提任务。

## 为什么要用

统一团队的 AI 工作方式，减少反复交代规范、改错工程，以及没验证就说“完成”的问题。

![工作流概览：工程与任务 → 统一工作流 → 按需执行 → 清楚交付](.agents/assets/workflow-overview.svg)

查询、开发、修 Bug、审查和写文档共用这一入口，具体方法按[任务场景](AGENTS.md#2-选场景)加载。

## 使用

1. [直接下载项目 ZIP](http://192.168.0.242:8899/application/ai/ai-dev-hub/-/archive/main/ai-dev-hub-main.zip)，完整解压到本地目录。下载入口也可从 [内网项目页](http://192.168.0.242:8899/application/ai/ai-dev-hub) 进入；日常使用直接下载主线项目即可，文档工具已经包含在项目中。
2. 把业务工程放到根目录下，例如：

   ```text
   ai-dev-hub-main/            ← 解压后的项目根目录，打开这一层
   ├─ api/                     ← 你的后端工程
   ├─ web/                     ← 你的前端工程
   ├─ project-docs/            ← 你的业务文档（如果有）
   ├─ .agents/                 ← Skills 和维护工具
   ├─ .claude/                 ← Claude 兼容入口
   ├─ .tools/                  ← 随仓提供的文档工具运行组件
   ├─ workflows/               ← 按任务加载的流程与公司约定
   ├─ AGENTS.md                ← AI 入口
   ├─ POLICY.md                ← 授权与红线
   └─ WORKFLOW.md              ← 通用研发标准
   ```

   可选：需要固定 AI 的候选工程范围时，把 `workflow.workspace.example.json` 复制为 `workflow.workspace.json`，再按实际目录修改 `projects`（例如 `{"projects": ["api", "web"]}`）。名单只是候选范围，目录必须真实存在；该文件仅本机生效，不进入 Git，不需要时不要创建。

3. 在已有的 AI 客户端中打开解压后的项目根目录，也就是同时包含 `AGENTS.md`、`POLICY.md`、`.agents/` 和 `.tools/` 的这一层，用对话或 Agent 模式提任务，例如：

   - “解释 api 工程的登录调用链，只读，不改代码。”
   - “修复 web 工程的列表分页问题，允许修改代码和运行已有单测。”
   - “按 project-docs 中已评审的需求，在 api 和 web 中实现。”
   - “根据这个需求调研 hcp 和 hcp-boot-ui，按项目计划模板拆开发任务并估工时。”

完整保留项目随附的 `.agents/`、`.claude/`、`.tools/` 和 `workflows/`。项目名称和解压位置不限；无需配置环境变量、注册项目、安装插件或运行初始化脚本。AI 根据根目录清单和你的任务选择工程；不能确定目标时才询问。多个工程的代码和 Git 分别管理，父框架默认忽略放入的工程目录。

## 文档工具

仓库已包含 Windows 10/11 x64 的 DocTool 3.0.0 便携运行组件。项目 ZIP 完整解压后，AI 直接调用工作空间内的固定入口；无需单独下载工具、安装 Python、配置 PATH 或设置环境变量，也不需要运行初始化脚本。目录可整体搬到其他盘符或带空格的路径。

正式交付物的 Word 目录与页码刷新仍依赖本机 Microsoft Word；普通代码任务不使用它。组件版本和维护方法见 [.tools/doc-tool/README.md](.tools/doc-tool/README.md)，文档任务的调用与输出约定见 [文档工具链](workflows/context/company/document-toolchain.md)。

## 客户端入口

- 读取 AGENTS.md 的客户端：从根目录打开后使用。
- Claude Code：根目录 CLAUDE.md 导入 AGENTS.md；.claude/skills 提供普通目录入口，按需读取 .agents/skills 权威方法，无需软链接或安装脚本。

可先问 AI：“按本工作空间的 POLICY.md，R-04 是什么？”确认它读取了框架入口。客户端本身的访问权限仍由使用者配置。

## 任务边界

每次说明目标工程、预期结果，以及允许修改、运行测试或提交的范围。规则见 [POLICY.md](POLICY.md)。框架规则是工作约定，不能替代客户端权限和人工评审。

- 普通查询、修复和审查按对应流程执行，不要求维护额外的任务表。
- 公司模板、评审、缺陷回复和正式报告需要时才读 [公司与项目约定](workflows/context/README.md)。
- 任务证据默认放根目录 evidence/，可重建产物放 _work/；二者由父仓忽略。
- reports/ 集中保存本机找回的历史测试报告与推广 HTML，不加入框架 Git，也不参与工程发现。

## 维护

- 授权边界改 POLICY.md，任务路由改 AGENTS.md，专项方法只维护 .agents/skills/，不用给不同客户端复制一套规则。
- .agents/tools/ 是可选的事实校验与静态发现工具，日常开工不需要先运行。
- 评测只由维护者在独立的 evaluation 分支中执行，不是使用主线的前置步骤。
- 维护记录见 [CHANGELOG.md](CHANGELOG.md)，检索方法见 [代码检索约定](workflows/code-search.md)。
