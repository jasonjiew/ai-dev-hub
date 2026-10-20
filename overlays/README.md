# Overlays：组织与工作空间特定内容

核心层（POLICY / AGENTS / WORKFLOW / workflows / skills）只写通用方法。公司制度、产品模板、特定工作空间的约定放在这里，只在任务涉及时读取。

| Overlay | 状态 | 何时读 |
| --- | --- | --- |
| [company](company/README.md) | 启用 | 正式需求/设计、开发准入、缺陷回复、代码评审、提交说明、接口契约、正式报告或 DOCX |
| [hcp](hcp/README.md) | 启用 | `workflow.workspace.json` 缺失时的默认项目；HCP 文档仓与工具约定 |

规则：

1. overlay 可以补充或收紧核心规则，不放宽 [POLICY](../POLICY.md)。
2. 新组织或新工作空间复制一个目录，然后在上表登记，不改核心层。
3. 停用 overlay 时把状态改为“停用”，不删除历史。
