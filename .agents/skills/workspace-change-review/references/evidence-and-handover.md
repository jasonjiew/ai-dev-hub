# 审查取证与交付（按需）

仅在需要 Git 取证、独立审查交接，或明确要求 MR/文档/交付材料时加载；普通审查不展开本文件。

## 取证与独立审查

需要时可用既有 [Git 取证脚本](../scripts/collect-git-evidence.ps1)，明确单仓库路径与已确认的 BaseRef；脚本只输出 JSON，不读 remote/文件正文、不构建/测试或写 Git。按当前 Shell 调用已有 PowerShell 执行器；没有该环境时使用必要的只读 Git，不为此安装工具。警告保留为限制，不当作“干净”证明。

独立审查须交接真实 diff、版本、调用契约、分支/等价表与执行边界。自查不构成独立审查，静态审查不替代运行验证。

## 仅在要求时整理交付材料

- 文档同步检查使用目标项目已有需求/设计、spec 与文档工具记录；缺资料标待验证，不自动初始化或归档规范文档。
- 已有 `task-facts.json` 或 `incident-facts.json` 时核对版本和原始证据，未知值填 `null` 并列待补项。
- MR/交付草稿沿用目标平台与项目模板；包含真实需求/缺陷编号、关联与先合并依赖、变更目的、常规/增强评审分级及理由（见 [公司评审与接口契约](company-review-and-api.md)）、Pipeline/自测证据、API/数据/配置/兼容/迁移/回滚影响。确无关联填“无”，未核实填待补；不造编号、提交、批准或测试结果。
- 人员、标题/分支和质量门禁口径存在冲突时，记录冲突并交负责人确认，不自行择宽放行。

本文件沿用原 SKILL 对应章节并补充公司交付参考；原来源与完整许可通知维护时见 [SOURCE](../SOURCE.md)、[LICENSE](../LICENSE.txt) 和 [THIRD_PARTY_LICENSES](../THIRD_PARTY_LICENSES.md)。

## 比较范围

依据 [git diff](https://git-scm.com/docs/git-diff) 和 [git merge-base](https://git-scm.com/docs/git-merge-base) 的比较语义，先核对源提交。以下脚本以当前 HEAD 为源。若 MR 源版本不同，用实际源提交替换下列 Git 命令中的 HEAD，无需切分支。

| 目的 | PowerShell 脚本参数 | 对应 Git 差异 |
| --- | --- | --- |
| 本地改动 | 仅 `-RepoPath` | 暂存、未暂存及未跟踪状态分别查看 |
| MR/PR 贡献 | 加 `-BaseRef <target>` | `git diff <target>...HEAD --` |
| 完整版本对比 | 加 `-BaseRef <baseline> -Comparison Endpoints` | `git diff <baseline> HEAD --` |

JSON v2 中 `base` 是指定引用解析到的提交，`diffBase` 是实际比较起点，`committedBaseToHead` 从该起点计算。Local 模式没有检查已提交差异。旧版直接对比两端的调用方需显式选择 Endpoints。

MR 基线须来自真实目标分支。以下第一条命令必须成功且只返回一个提交，否则报告基线缺口。目标引用缺失、无共同祖先或命令失败时不能判为零变更。

```bash
git merge-base --all <target> HEAD
git diff --no-ext-diff --no-textconv --name-status <target>...HEAD --
git diff <target>...HEAD -- <target_paths>
git log --oneline <target>..HEAD
```
