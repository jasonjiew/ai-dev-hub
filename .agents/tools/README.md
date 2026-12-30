# 发布与验证工具

在仓库根目录使用 Python 3.10+。三个命令均无需安装 Python 第三方包。用你实际可用的 Python 替换 `python`。

## 安装、核对和卸载

```text
python -B .agents/tools/install_skills.py install codex
python -B .agents/tools/install_skills.py check codex
python -B .agents/tools/install_skills.py uninstall codex
```

- 每次选 `codex`、`claude`、`gemini` 或 `all`。路径见 [README](../../README.md#安装目录与检查)。按客户端在 `~/.ai-dev-hub/<client>/manifest.json` 记录版本、文件清单和 SHA-256。发版时核对脚本的 VERSION。
- `install` 首次安装或更新，整目录替换未改动的受管副本，移走本版已下架的受管 Skill。手动副本、增删文件或内容变化会导致冲突。确认需要替换这些同名目录时，给单客户端的 install 命令追加 `--replace`。链接和目录联接仍会拒绝。
- 按 Skill 逐个核对、备份、切换和写入清单，失败时已完成的其他项不回退。原件放在该客户端的 `backups/<批次>/<skill>/`，不会自动清理。恢复时先保留当前副本，再复制回原目录，核对内容后决定是否重新纳管。
- `check` 只读对比发布源、清单和实际目录，包含多出的文件。卸载仅处理清单对应且未被改动的目录。退出码 0 表示操作完成，1 表示冲突或版本有差异，2 表示参数、文件或环境错误。安装核验仅证明副本状态。

## 发布前验证

```text
python -B .agents/tools/eval_skills.py
python -B -m unittest discover -s .agents/tools/tests -v
```

- 静态检查涵盖 Skill 名称和行数、Markdown 链接与正文越界路径、触发描述、手动/自动调用策略、缺失或重复用例、正反例冲突、自动触发正例重复归属。调用策略使用本仓现有的块式 YAML 布尔字段，工具不解析任意 YAML。
- 测试在临时目录演练安装、备份恢复、冲突与跨端隔离，并用真实分叉 Git 仓检查 MR 和版本比较。Git 取证测试需 Git 和 PowerShell，Excel 导出测试需 openpyxl。真实 CPU 采样用例需 Node.js，PNG 对比用例需 Pillow。缺依赖导致的跳过须单列。
- 客户端触发、实际任务效果按[行为对照](../../workflows/evals/behavioral-pilot.md)另外核实。维护者已有结构化记录时可用 `python -B .agents/tools/eval_skills.py --trials <计划.json>` 复核。该选项单独使用，不启动候选或代替静态检查。
