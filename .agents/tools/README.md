# 随仓工具（v1.3.0-beta）

本仓已升级为 **Skill 与模板发布源**，不再维护父工作区调度脚本、`hub-*` 适配器或 `.claude/` / `.agent/` / `.trellis/` 镜像目录。本目录仅保留与发布校验相关的轻量工具与测试。

## 保留内容

- `eval_skills.py`：校验 `.agents/skills/` 下 12 个发布 Skill 的元数据、Skill 名称/目录一致、100 行上限、`openai.yaml` 存在及调用策略、触发边界、目录外链接与失效链接，以及路由用例（`workflows/evals/skill-routing-cases.json`）。
- `tests/test_eval_skills.py`：`eval_skills.py` 的单元测试（含对当前仓库 12 个 Skill 的实时校验）。
- `tests/test_plan_export.py`：`.agents/skills/project-plan-writer/scripts/render_xlsx.py` 的导出与安全拒绝单元测试（未安装 `openpyxl` 时自动跳过）。

## 维护验证命令

```text
python -B .agents/tools/eval_skills.py
python -B -m unittest discover -s .agents/tools/tests -v
```

仅使用 Python 标准库；`test_plan_export.py` 需本机已安装 `openpyxl` 才会执行实际导出用例。静态校验通过不代表客户端自动触发、业务构建或人工验收已通过。
