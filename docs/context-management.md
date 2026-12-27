# Context and memory

[English](context-management.md) · [Русский](translations/ru/context-management.md) · [Deutsch](translations/de/context-management.md) · [简体中文](translations/zh-CN/context-management.md)

For a cart regression, give the investigator the failing input, expected total and path to the calculation. The implementer needs the cause, allowed files and a test. Neither needs every terminal log.

```mermaid
flowchart TD
    C[Coordinator] -->|Input + scope| E[Explorer]
    C -->|Expected behavior| Q[QA]
    E -->|Cause + source| C
    Q -->|Observed results| C
```

Plex checks structured assignments and responses against the current revision. A valid format cannot prove a claim. Verify the cited command, file or behavior.

Session notes keep the objective, decisions, open work and evidence visible. Keep using relevant conversation history and newer corrections. Before reopening completed work, identify what changed. Measure parent and child usage separately. Additional calls can increase total tokens.

[Session state](../skills/plex/references/coordinator-state.md) · [Assignments](../skills/plex/references/assignments.md)

[← Guides](README.md) · [Choosing models](model-strategy.md)
