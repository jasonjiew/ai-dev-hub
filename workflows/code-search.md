# 代码检索约定

日常任务直接使用已有工具，不以安装插件或建立索引为开工条件。顺序以 [AGENTS.md](../AGENTS.md#1-选项目) 为准：

1. 从目标工程的 AGENTS.md 或工程内 docs/MODULES.md，把业务词对应到模块、类或接口。
2. 目标工程已建 codegraph 索引时，按 [AGENTS.md §1](../AGENTS.md#1-选项目) 的检索顺序使用：符号/路由用 `codegraph query`，调用链/影响面用 `codegraph explore`；没有 MCP 时用本机 CLI，`.tools/cg` 是 Bash 薄封装；PowerShell 直接调用已有 CLI，无需为封装安装 Bash。大索引的 `explore` 可能较慢，优先 `query` 或后台运行；按待回答的信息缺口决定是否继续查询；相同源码不重复读取。在调查记录中写 `codegraph: used (query/explore)` 或 `not used (原因)`。
3. 配置、SQL、文案及调用图未命中的内容，用限定范围的搜索；终端使用 git -C <工程> grep -n。
4. 没有索引或工具时直接搜索，不自行安装、初始化、同步或重建索引（R-01）。

工程自己的模块索引应随代码维护；本机索引与缓存不提交。读取失败遵守 POLICY.md 的 R-06，不反复猜路径。
