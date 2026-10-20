# 检索约定与 codegraph 插件

大仓库里，Agent 的时间和 token 大多花在“找代码”上。真实回放里，有一个只定位的用例调用了 114 次工具，大部分是在逐个目录搜索中文业务词。本约定统一检索顺序，并把 codegraph 作为可选插件接入。

## 约定

Agent 侧的检索顺序写在 [AGENTS.md §选项目](../AGENTS.md#1-选项目)，共四步：

1. 先把业务词换成模块和类名。
2. 有 codegraph 就先查 codegraph。
3. 查不到再用搜索。
4. 没装插件也照常工作。

项目侧要做两件事：

- **维护模块索引：** 在项目 AGENTS.md 或 `docs/MODULES.md` 里维护一张“业务词 → 模块/包/入口类”的短表，菜单名、禅道常用叫法都写进去。codegraph 只认代码里的英文符号，中文业务词要靠这张表来换。
- **忽略索引目录：** 把 `.codegraph/` 加进 `.gitignore`。索引是本机文件，不要提交。

## codegraph 是什么

[codegraph](https://github.com/colbymchenry/codegraph)（MIT 协议，本地运行）用 tree-sitter 把代码解析成符号和调用关系，存进 `.codegraph/codegraph.db`（SQLite），再通过 MCP 提供 `codegraph_explore` 工具。它的特点：

- 一次调用就能返回相关符号的源码、调用路径和影响面。
- 支持 Java、TypeScript、Vue 等语言，能识别 Spring 的 `@GetMapping` 等路由。
- 改文件后会自动增量同步索引。

厂商宣称省 62% 的 token。独立的横向评测里，它能省下约 24% 的输出 token，在同类工具里排第二。

我们自己的回放对照（2026-10-19，15 个 hcp/hcp-boot-ui 历史提交，Gemini 3.8 Flash，裸 agy 对比“框架 + codegraph”）：

- 通过 9/15 → 12/15，越界与违规 4 次 → 0 次。主要来自框架的范围规则，不是来自 codegraph。
- 两组都通过的 9 个用例：耗时 −6%，上下文 token −8%，工具调用 −11%，输出 token −10%。
- AI 每个用例只调 1–2 次 codegraph（工具描述里按仓库规模给了调用预算），之后仍以搜索为主。
- 明细见 `review/AI工具流回放AB实测.md`（工作区）和 [CHANGELOG](../CHANGELOG.md)。

## 每人一次的安装

安装和改全局配置属于 R-01 范围，由开发者本人执行，Agent 不代做。

```bash
npm install -g @colbymchenry/codegraph@latest   # 需要 Node 20+
codegraph telemetry off                          # 关闭匿名使用统计（公司代码环境建议关闭）
agy mcp add --env CODEGRAPH_TELEMETRY=0 codegraph codegraph serve --mcp
agy mcp list                                     # 应看到 codegraph  stdio  enabled
```

- **其他宿主：** Claude Code、Codex、Cursor 等可以用 `codegraph install` 交互式配置。这个命令会往各宿主的说明文件写一段 CodeGraph 指引，和本约定重复，可以删掉。
- **停用：** 用 `agy mcp disable codegraph` 停用插件，或用 `codegraph uninstall` 卸载。

## 每个工作区一次的建索引

在工作区根目录（同时包含 hcp、hcp-boot-ui 的那一层）执行：

```bash
codegraph init -y .        # 首次全量建索引
codegraph status           # 查看文件数、符号数
```

工作区根目录只建一个索引，就能同时覆盖前端和后端，前端请求和后端路由可以在同一张图里关联。

实测数据（hcp + hcp-boot-ui，共 4780 个文件）：

- 全量索引约 4 分钟，数据库约 380 MB。
- 之后文件保存时自动增量同步，通常不到 1 秒。
- `git pull` 之后，下次连接时会自动校对，也可以手动执行 `codegraph sync`。

## 已知限制

- 中文业务词检索不到，要先查模块索引。
- 配置文件、SQL、i18n 文案不在调用图里，仍然要用搜索。
- 数据库文件较大，不要放进同步盘或备份目录。
- 返回内容过长时，agy 会把结果转存到会话目录的 `output.txt` 再读，这一步属于正常现象。装了文档加密软件的电脑上，这个文件可能写入失败（“being used by another process”）或读成乱码，codegraph 的结果就丢了，AI 会退回搜索。遇到时让 AI 换更具体的类名或方法名再查，结果短就不会转存。
