# How Plex routes work

[English](orchestration.md) · [Русский](translations/ru/orchestration.md) · [Deutsch](translations/de/orchestration.md) · [简体中文](translations/zh-CN/orchestration.md)

Your current chat owns the result. It selects a specialist for each open decision, then checks the combined change against the original request.

| Task | Team | Example route |
|---|---|---|
| Known defect | PNet / BMad | Dev → targeted test |
| Unknown regression | PNet | Explorer → Dev → QA |
| Unclear acceptance criteria | BMad | PM → PO → Dev |
| New service boundary | BMad | Architect → Dev → Reviewer |
| New checkout interaction | BMad | UX → Dev → browser check |

These are possible routes. A clear fix can skip planning. Use PM for unresolved requirements, a formal plan or an independent assessment. BMad PO can turn decisions into a specification. Involve an architect when an interface or ownership decision is open. An existing design can be enough.

Run independent checks together. Serialize decisions that change the same contract or files. For high-risk changes, request an independent review. Reuse an adequate BMad review for the same revision. A new risk or changed code can justify another check.

[Role contracts](role-contracts.md) · [BMad](../teams/bmad/README.md)

[← Guides](README.md) · [Autonomy and approvals](autonomy.md)
