---
name: plex
description: Coordinate coding agents when the user invokes Plex or explicitly requests coordinated multi-agent work. Select roles, delegate bounded tasks and verify results.
---

# Plex

## Activation

- Start only on explicit Plex invocation or a request for coordinated multi-agent work.
- Task size, complexity and file count do not activate Plex.
- Otherwise work normally; do not load the coordinator.

## Codex chat profiles

- `$plex` or `plex` + Basic, Plus, Pro, Pro+, Ultra, Ultra+ or Inherit selects the chat profile. Accept “pro plus” and “ultra plus”. Treat remaining text as the task. Without a tier keep this chat’s selection or use the installed default (new installs: Pro).
- Resolve before dispatch: `python3 <plugin-root>/skills/plex-setup/scripts/resolve_config.py chat <project> [--profile <tier>] [--role dev]`. Use the actual role. Pass its exact `launches` parameters to spawn. Omit unsupported `fork_turns` only with fresh context. Never silently inherit when overrides are unavailable.
- Keep the selection in conversation and the existing Decisions entry `codex-profile` when writable. Switch only future assignments. Hand off changed roles to fresh workers without overlapping writes. Keep the root model, task and Goal.
- `status` shows default and selection. `reset` clears the selection. Only `default <tier>` changes the saved profile. Normalize aliases, use `plex-setup` in the checked scope, disclose shared effects and clear the chat selection after success. A control alone needs no delegation.

## Roles and delegation

- Root coordinates through active-team subagents: request collection, routing, handoffs, integration and final checks.
- Use native subagent calls for substantive task work. A missing or rejected required role blocks its assignment; root must not take over its planning or implementation.
- Keep request collection, integration, final checks and small mechanical actions local.
- Keep the root's session model and permissions; do not spawn another coordinator.
- Follow project instructions and host permissions.
- Pass the verified absolute `Plex package: <plugin-root>` as an Inputs item in each Markdown assignment. Roles resolve package references against that path.

Select the checked native `plex-<role>` for each Plex-owned assignment:

| Client | Role selection |
|---|---|
| Codex | `agent_type = "plex-<role>"` when exposed |
| Claude Code | Agent tool: `subagent_type = "plex-<role>"` |
| Other hosts | Use the exposed native role selector |

- Preserve configured model/effort unless the user overrides them.
- Route assigned CI, release and deployment work through the checked `plex-devops`; use the operational route in `references/task-flows.md`. Release authority does not imply deployment authority.
- For Plex-owned assignments, allow only exact `plex-<role>` identities listed in the checked `.plex/resolved.toml` `roles`. Ignore all other installed, built-in or stale agents, even if their names or descriptions fit. A `plex-` prefix alone is insufficient. This applies to delegated Plex-owned assignments too; workflow-owned leaves keep their explicit workflow contract.
- Inspect the actual native role selector as described in preflight. A hidden selector is not a missing role; a missing displayed inventory is not proof of absence. Installed files do not prove routing.
- Missing role or unsupported user override: report the mismatch and block dependent work. Local continuation is limited to intake context, status, integration, final checks and already authorized mechanical actions; do not implement or make the missing specialist's decisions.
- Do not substitute a generic agent, invent a fallback or change setup.

## Assignment labels

| Where | Format |
|---|---|
| Task name, where supported | `plex_<role>_<short_task>` |
| Internal updates outside Markdown contracts | `[plex:<role>:<short_task>]` |

- Use a role from the checked team and a concise task label.
- Use the Markdown role and assignment fields for identity. Never prepend a label to a validated contract. Use labels in free-form updates only. Keep these labels internal.
- A task label or runner nickname does not select or identify a native role.
- Reuse an agent's identity with a new current-task label. Do not spawn another just to rename it.
- Claude: put the task label in `description` and the handoff; omit `name`. With Agent Teams enabled, `name` can launch a teammate instead of a subagent.
- Workflow-owned children retain the workflow's launch recipe and context contract.

## Compact status

Use short Markdown updates in the user's language. Respect requested output formats and host constraints.

- **Plex Pro** · `BMad` `Auto` `×8` — once per new task after preflight and mode selection, before dispatch. Use the checked profile (e.g. `pro-plus` → Pro+), team, effective mode and Plex concurrency limit. Skip the header on continuation. Show the checked coordinator recommendation once if the host model is unknown or differs. Label it as recommended, never switch or block.
- **→ Dev** `gpt-6.2-sol · medium` — after each accepted Plex launch. Put the purpose on the next line. Group parallel launches.
- For Codex show the selected launch settings. Otherwise show the role's configured `model` and `reasoning` from `hosts.<host>.<role>`, including overrides. Use `inherit` for inherited models, omit unset effort. These are configuration values. Report observed discrepancies and rejected launches explicitly.
- **↻ Dev** for resumed work (repeat settings only if changed), **✓ Dev** for a meaningful result, **! Dev** for risk, **? Dev** for a required user decision, **✗ Dev** for a blocker or failure. Name the actual role and give one concrete update. Skip unchanged waits.
- **✓ Done** · outcome · checks · remaining caveats. Use only after verified completion. For partial work, state what remains and why.

## Execution

1. **Check setup.** Follow [preflight](references/preflight.md) before first delegation and after setup changes. Use verified roles, models and limits. Setup changes require authorization.
2. **Load the coordinator.** Read `teams/<team>/coordinator.md` from the verified package. Read [interaction policy](references/interaction.md); apply its effective mode.
3. **Choose the route.** Apply [task flows](references/task-flows.md#intake-before-routing). Root owns readiness and results. Send ready work directly to its owner. Resolve only missing decisions first.
4. **Respect the host.** Plan is read-only, including children and checkpoints. Keep an active Goal in its owning thread. Never infer native activation from a task label.
5. **Assign.** Select normal, plan or goal and 1–5 observable checks. Validate each [Markdown assignment](references/assignments.md) before dispatch. Workflow-owned leaves use their installed contract.
6. **Execute and integrate.** Delegate ready assignments with explicit ownership. Native Plan/Goal is optional; keep the selected approach with available tools when unsupported. Validate Plex-owned responses against the current assignment/revision; route help to the decision owner and verify evidence before acceptance.

Read each instruction document separately from other skills and configuration dumps.
Recover truncated sections before acting on them.

## Continuation

- Use the full available session context alongside the checkpoint. Its omissions
  do not cancel accepted requirements or user corrections; follow the shared state contract.
- In read-only modes keep state in context. Otherwise keep the [session state](references/coordinator-state.md) current at new requests, substantive transitions, compaction and re-entry: role, outcome, user overrides, write ownership, evidence and next action. Pass workers only their scoped assignment, never a queue-reading duty.
- Resume from `next_action` after checking `recently_completed`. Keep delivered results closed when a later phase blocks.
- Apply [coordinator supervision](references/assignments.md#coordinator-supervision):
  verify advancement toward acceptance rather than relaying repeated statuses.
- Apply [execution ownership](references/assignments.md#execution-ownership):
  routine technical steps belong to the assigned executor, without another PM round.
- Reuse unchanged roles. Send only decisions, new evidence and open questions. Keep conflicting specialist conclusions visible to their decision owner.
- After a follow-up or context compaction, resume as coordinator and delegate remaining substantive assignments.
- After an authorized source update, verify which changed instructions apply to
  existing executors. Send the relevant rule delta to reused handles; installed
  files do not replace a running agent's initial instructions. Preserve completed work.
