# Python 运行说明

安装工具和静态校验使用 Python 3.10+ 标准库。先在本仓根目录运行以下命令确认解释器确实可用。

```text
python -B -c "import sys; print(sys.executable, sys.version)"
```

若启动报错，可用本机已验证的 `python3`、Windows 的 `py -3` 或宿主提供的解释器绝对路径替换命令中的 `python`。PowerShell 运行带空格的路径时在引号前加 `&`。

- 分发与回归的准确命令、可选测试依赖见[发布工具说明](../.agents/tools/README.md)。
- 无法启动 Python 时，用户可以选择[手动复制](../README.md#安装目录与检查)。手动副本不生成安装清单。
- 未运行的验证写 `not-run`，已确认缺环境写 `blocked`。客户端触发、业务仓构建和人工验收各自核实。
