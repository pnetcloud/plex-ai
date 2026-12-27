# Autonomy and approvals

[English](autonomy.md) · [Русский](translations/ru/autonomy.md) · [Deutsch](translations/de/autonomy.md) · [简体中文](translations/zh-CN/autonomy.md)

Suppose a failing test points to an off-by-one error. The mode controls when Plex asks for your input.

| Mode | What happens |
|---|---|
| Interactive | Discuss intended behavior and meaningful design choices. |
| Balanced | Fix the index. Ask if the API contract is ambiguous. |
| Auto | Use the agreed contract, fix and test. Report any decision that requires more authority. |

Auto keeps routine troubleshooting with the assigned specialist. If progress stops, the coordinator asks for evidence and changes the approach or reports the blocker. An unchanged retry adds no evidence.

Project permissions, explicit approvals and required BMad checkpoints still apply. Plan mode stays read-only. Only the owning chat manages an explicitly requested native Goal. Execution ends when the host stops the session.

[← Guides](README.md) · [Context and memory](context-management.md)
