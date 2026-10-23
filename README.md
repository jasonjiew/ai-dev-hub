# AI Dev Hub

> 团队共享的 AI 研发父工作区。成员拉取 main、放入自己的项目、AI 打开当前目录后直接描述任务。

当前版本：**1.0.0-beta** · [版本说明](workflows/releases/1.0.0-beta.md) · [GitLab Release](http://192.168.0.242:8899/application/ai/ai-dev-hub/-/releases/1.0.0-beta)。

[使用手册](workflows/team-guide.html) · [架构与职责](workflows/architecture.md) · [执行工作流](.trellis/workflow.md) · [授权边界](POLICY.md)

## 快速开始

1. 从[团队仓库](http://192.168.0.242:8899/application/ai/ai-dev-hub)克隆 main；已有副本按团队发布节奏拉取 main。
2. 把本次需要的独立业务 Git 项目放到根目录，各自保留 .git。
3. 在 Codex、Claude Code 或 Antigravity 中，把 AI 工作目录选为这个 Hub 根目录。
4. 直接描述项目和目标。AI 自动选择 Skills，完成选仓、读规范、实施、检查和交付。

例如：“修复 my-api 的日期边界问题，可改相关代码并运行现有测试”；或“只读解释 my-app 的蓝牙断连到页面状态更新链路”。

成员无需初始化流程、手工创建任务或输入阶段命令。AI 优先选择宿主已有 Python；缺少解释器或禁止命令时，在会话中按清单读取材料并记录未验证项，见 [Python 与降级](workflows/python-runtime.md)。

## 工作区结构

```text
ai-dev-hub/                       ← AI 打开这里
├─ AGENTS.md / POLICY.md          ← 路由、授权
├─ WORKFLOW.md / workflows/       ← 质量标准、技术栈和公司规范
├─ .agents/skills/                ← 唯一 Skill 正文与自动选择描述
├─ .claude/skills/                ← Claude 兼容入口
├─ .agent/skills/                 ← 旧版 Antigravity 兼容入口
├─ .trellis/
│  ├─ scripts/                   ← 任务运行与父工作区适配器
│  ├─ spec/index.md              ← 团队规范索引
│  ├─ tasks/                     ← 成员本地任务，不提交到 main
│  └─ workspace/                 ← 本地成员 journal 与会话索引
├─ my-api/                       ← 独立业务 Git 仓
└─ my-app/                       ← 独立业务 Git 仓
```

根目录没有项目配置时，自动识别第一层业务目录；只有一个候选即可选中。多个候选且任务无法明确项目时，只询问目标。可选的 workflow.workspace.json 用于缩小候选，格式见 [示例](workflow.workspace.example.json)；名单无效时明确报错，不回退到其他项目。

## 一次任务怎么走

hub-start 开工与选仓 → hub-before-dev 加载实施材料 → hub-check 对照契约和实际结果检查 → hub-finish 交付与续接。

查询、只读审查和单点小修改留在会话。复杂获准实施任务由 AI 在 .trellis/tasks 创建局部记录，task.json 保存唯一生命周期；implement.jsonl 和 check.jsonl 让两个阶段取得各自需要的实际规范、需求和设计。检查使用原有测试真相与输入快照能力，缺测或证据过期不能推进完成。细节见 [执行工作流](.trellis/workflow.md)。

续接时直接说“继续 my-api 上次的日期边界修复”，或提供上次交付的任务路径；AI 读取当前材料和对应 journal，多个匹配任务时只澄清目标。复杂任务交付或中断前由 AI 记录进展和下一步，并判断经验是否需要更新已有规范，见[会话记忆与经验回写](.trellis/workflow.md#会话记忆与经验回写)。成员无需手动准备日志目录。

业务需求、设计、OpenSpec、构建、代码与 Git 仍在业务仓。公司需求、详设、项目计划、故障报告和各栈规范继续通过原有 Skills 按需加载。

需求存在关键歧义时，AI 先核对现状，再按决策依赖逐轮澄清；已有明确决定直接实施，见[需求澄清](workflows/change.md#澄清)。新项目缺少规范时，AI 从当前任务相关的代码和命令提炼有证据的约定，在获准的项目文档中维护，见[项目规范提炼](workflows/repository-entry.md#项目规范提炼)。

## 客户端入口

| 客户端 | 仓库入口 |
| --- | --- |
| Codex | AGENTS.md 与 .agents/skills |
| Claude Code | CLAUDE.md 导入 AGENTS.md；.claude/skills 链接权威正文 |
| Antigravity | AGENTS.md 与标准 .agents/skills；.agent/skills 兼容旧版本 |

客户端自动选择依据 Skill 描述与当前任务；入口文件存在只证明静态接入。当前官方机制参见 [Codex Skills](https://learn.chatgpt.com/docs/build-skills)、[Claude Skills](https://code.claude.com/docs/en/skills)、[Antigravity Skills](https://www.antigravity.google/docs/skills)。Antigravity 的旧 workflows 已迁移，正式路径使用 Skills，见[迁移说明](https://www.antigravity.google/docs/migration/workflows-to-skills/)。

团队发布前按[试点卡](workflows/validation-cards/team-pilot.md)在实际客户端验证自然语言触发。遇到受控格式或读通道差异时，先确认客户端实际取得的内容，再判定自动接入是否可用。

## 团队常用工程

团队业务仓及版本以本机实际放入的目录为准；此前工程资料见[调查快照](workflows/context/stack-survey-evidence.md)。Java、Vue、Android、Windows PC 和 iOS 按工程声明加载对应 [技术栈规范](.trellis/spec/index.md)，不把历史机器路径和固定版本写成成员前提。

## 可选能力准备

- Codegraph：仅使用目标仓已有索引和可用 CLI；缺少时直接限定范围检索，见[检索约定](workflows/code-search.md)。
- OpenSpec：已采用项目按其既有规格与官方能力衔接，见[变更流程](workflows/change.md#openspec)。查询和审查也读取相关规格；不在父工作区重复初始化。
- 公司 Word：任务需要时使用随仓 DocTool，见[组件说明](.tools/doc-tool/README.md)和[文档工具链](workflows/context/company/document-toolchain.md)。

这些工具的安装、业务仓初始化或全局配置变更继续按 POLICY 处理。基础分发不依赖它们全部就绪。

## 成员扩展 Skills

个人试用使用客户端原生个人目录；项目专用方法随业务仓维护并在项目入口列明；团队共享方法只维护 .agents/skills，通过 Hub MR 合入 main。不要复制多个可独立修改的正文。维护者运行 sync-clients 更新薄入口并验证应触发、不应触发和失败场景，见[贡献指南](CONTRIBUTING.md)。

## 维护

```text
python -B .agents/tools/maintain.py sync-clients
python -B .agents/tools/maintain.py check
python -B -m unittest discover -s .agents/tools/tests -v
```

维护者需要更新兼容入口时才加 sync-clients --write。结构、脚本回归、实际客户端触发、业务构建和人工验收分开记录；未执行不算通过。Git 提交、推送、MR、归档和部署仍由本次用户授权决定，记录会话与收尾不自动提交。

第三方来源与许可见[来源说明](.trellis/SOURCE.md)。升级保护业务仓、成员任务与本地配置，按[框架迭代](workflows/framework-evolution.md)处理。变更记录见[CHANGELOG](CHANGELOG.md)。
