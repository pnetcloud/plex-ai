# 上下文与记忆

[English](../../context-management.md) · [Русский](../ru/context-management.md) · [Deutsch](../de/context-management.md) · [简体中文](context-management.md)

排查购物车回归时，调查者需要失败输入、预期总额和计算路径。开发者需要原因、允许修改的文件及测试。无需把所有终端日志发给每位成员。

```mermaid
flowchart TD
    C[Coordinator] -->|Input + scope| E[Explorer]
    C -->|Expected behavior| Q[QA]
    E -->|Cause + source| C
    Q -->|Observed results| C
```

Plex 校验当前版本的任务和回复结构。格式正确并不能证明结论，还需核对命令、文件或行为。

会话笔记记录目标、决定、待办与证据。仍需参考相关对话和最新更正。重开已完成任务前先明确发生了什么变化。分别统计主对话与子任务的消耗。额外调用可能增加总用量。

[Session state](../../../skills/plex/references/coordinator-state.md) · [Assignments](../../../skills/plex/references/assignments.md)

[← 指南](index.md) · [模型选择](model-strategy.md)
