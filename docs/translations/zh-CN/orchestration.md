# 任务分配

[English](../../orchestration.md) · [Русский](../ru/orchestration.md) · [Deutsch](../de/orchestration.md) · [简体中文](orchestration.md)

当前对话对最终结果负责。协调者为每个待解决的问题选择专家，并根据原始需求验证整体改动。

| 任务 | 团队 | 示例路径 |
|---|---|---|
| 已知缺陷 | PNet / BMad | Dev → 针对性测试 |
| 回归原因未知 | PNet | Explorer → Dev → QA |
| 验收标准不明确 | BMad | PM → PO → Dev |
| 新的服务边界 | BMad | Architect → Dev → Reviewer |
| 新的结账流程 | BMad | UX → Dev → 浏览器验证 |

这些是可选路径。明确的修复可直接交给 Dev。需求不清、需要正式计划或独立评估时请 PM 参与。BMad PO 可将决定整理成规格。接口或职责边界尚未确定时再请架构师参与，已有设计可能已经足够。

独立检查可并行执行。修改同一契约或文件时需协调顺序。高风险变更应独立审查。若 BMad 已充分审查同一版本，无需重复。新增风险或代码变动可能需要复查。

[Role contracts](role-contracts.md) · [BMad](../../../teams/bmad/README.md)

[← 指南](index.md) · [自主执行与审批](autonomy.md)
