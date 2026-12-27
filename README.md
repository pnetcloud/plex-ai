<p align="center"><img src="docs/assets/readme/hero-banner.png" width="800" alt="Plex AI by pNet, with the approved Triad mark on a dark mineral background"></p>

# Plex AI

**One prompt. A coordinated team of AI agents.**

Plex is an open-source agent harness for **multi-agent orchestration** in OpenAI Codex, Claude Code and Google Antigravity. Give your chat a goal and a way to check it. Plex assigns specialists, coordinates their work and reports what they verified.

[Project website](https://pnet.cloud/projects/plex-ai) · [GitHub](https://github.com/pnetcloud/plex-ai)

[![Latest Release](https://img.shields.io/github/v/release/pnetcloud/plex-ai?display_name=tag&style=flat-square)](https://github.com/pnetcloud/plex-ai/releases/latest) [![CI](https://github.com/pnetcloud/plex-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/pnetcloud/plex-ai/actions/workflows/ci.yml) [![MIT License](https://img.shields.io/github/license/pnetcloud/plex-ai?style=flat-square)](https://github.com/pnetcloud/plex-ai/blob/main/LICENSE)

**[Install](#quickstart)** · **[How it works](#how-it-works)** · **[Chat controls](#use-in-chat)** · **[Request builder](https://pnetcloud.github.io/plex-ai/)** · **[Documentation](docs/README.md)** · **[Releases](https://github.com/pnetcloud/plex-ai/releases/latest)** · **[Report an issue](https://github.com/pnetcloud/plex-ai/issues)**

[English](README.md) · [Русский](docs/translations/ru/README.md) · [Deutsch](docs/translations/de/README.md) · [简体中文](docs/translations/zh-CN/README.md)

**Status: Active development; released for evaluation.** Support and verification coverage vary by
client.

## Quickstart

Prefer a standalone skill? [Install the complete portable package](docs/distribution.md).

Run from your project directory. Requires Git, curl, the selected client CLI, and uv or Python 3.11+.
[Review the installer](install.sh) before executing it.

```sh
curl -fsSL https://raw.githubusercontent.com/pnetcloud/plex-ai/main/install.sh | bash
```

Choose clients, team and model profile; confirm the plan. **Project** scope is recommended.
Open a new client session, then ask Plex to coordinate a task:

```text
$plex pro x2 auto Map the project entry points and find the test command. No edits.
```

This is a **Codex chat request**, not a shell command. [Other clients](#use-in-chat) use their native skill entry point.

<details>
<summary><strong>Dev mode · Codex · project-local skills</strong></summary>

```sh
curl -fsSL https://raw.githubusercontent.com/pnetcloud/plex-ai/main/install.sh | bash -s -- --dev --client codex
```

Uses live project-local skill links instead of the shared Plex plugin in that project.

</details>

Setup installs the shared skills and configures native team roles with a managed instruction
block. Plugin installation alone does not configure a team. Existing surrounding instructions
are preserved. BMad mode offers its selected dependencies and project initialization.

[Prerequisites, installation options and BMad setup →](docs/installation.md)

## Why Plex?

- **[Autonomy and approvals](docs/autonomy.md)** — Let the team handle routine fixes. Keep approvals for decisions that need you.
- **[Context and memory](docs/context-management.md)** — Give each specialist a goal, allowed files and a test. Keep detailed logs in the working thread.
- **[Choosing models](docs/model-strategy.md)** — Choose reasoning and models by role without switching the main chat.
- **[How Plex routes work](docs/orchestration.md)** — Run independent checks together. Reuse an adequate review of the same revision.
- **[Check the result](docs/role-contracts.md)** — Agree on acceptance criteria before implementation. Ask for the observed result and any checks still missing.

<details>
<summary>Watch the 35-second walkthrough · Codex ×2</summary>

![Explorer + QA](docs/assets/readme/plex-demo.gif)

</details>

## Use in chat

New Codex projects start with **Pro ×4 balanced**. Client limits apply. Use these in chat.

| Codex | Effect |
|---|---|
| `$plex` | Use saved defaults in a fresh chat |
| `$plex pro` / `$plex ultra` | Switch profile and restore the saved limit |
| `$plex ultra x8 auto` | Select Ultra, up to eight assignments, Auto |
| `$plex x2` | Limit unfinished assignments to two |
| `$plex balanced` | Change interaction only |
| `$plex status` | Compare saved and active settings |
| `$plex reset` | Clear chat overrides |
| `$plex default pro x4 auto` | Save new defaults |

**Claude Code** · `/plex:plex` · `/plex:plex-setup`

**Antigravity** · `Use Plex`

**Codex** · `$plex-setup` · [Tasks to try](docs/examples.md)

## How it works

| Task | Team | Example route |
|---|---|---|
| Known defect | PNet / BMad | Dev → targeted test |
| Unknown regression | PNet | Explorer → Dev → QA |
| Unclear acceptance criteria | BMad | PM → PO → Dev |
| New service boundary | BMad | Architect → Dev → Reviewer |
| New checkout interaction | BMad | UX → Dev → browser check |

[Choosing a workflow](docs/comparison.md) · [Tasks to try](docs/examples.md)

## Supported coding clients

| Client | Integration | Verification coverage |
|---|---|---|
| **OpenAI Codex** | Native plugin, roles and instructions | Installation and selected live trials |
| **Google Antigravity** | Native skills and role configuration | Installation and selected live trials; host/model restrictions apply |
| **Anthropic Claude Code** | Native plugin, agents and instructions | Native setup tested; live coding end-to-end execution remains unverified |

[Compatibility, native paths and limitations →](docs/host-compatibility.md)
Gemini models through Antigravity do not imply Gemini CLI support.

## Teams and model profiles

| Team | Specialists | Best starting point |
|---|---|---|
| **pnet** | PM, explorer, researcher, dev, reviewer, QA, DevOps | General development; no BMad required |
| **bmad** | Analyst, PM, PO, UX, architect, dev, reviewer, DevOps | Work using installed BMad workflows |

Profiles: **Inherit · Basic · Plus · Pro · Pro+ · Ultra · Ultra+**. They configure subagents; the
main-chat model remains your choice. Setup shows a profile-specific coordinator
recommendation without switching the running chat's model.

### Agent orchestration modes

| Mode | How the team works with you |
|---|---|
| **Interactive** | Discuss requirements and meaningful choices together |
| **Balanced** · default | Resolve routine choices; ask about consequential unresolved decisions and required checkpoints |
| **Auto** | Execute authorized work without waiting for answers; report results and blockers |

These are **Plex configuration profiles**, independent of provider subscription plans.
For **multi-agent orchestration in OpenAI Codex**, both teams recommend **GPT-6.2 Sol** for the coordinator on Plus (low), Pro (medium) and Pro+ (high). On Ultra (low) and Ultra+ (medium), both teams recommend **GPT-6.3 Astra** for the coordinator and assign it to Dev and DevOps. Select the main-chat model yourself. Plex configures only the subagents.

PNet on Codex Pro uses **GPT-6.1 Terra** for development and **GPT-6.2 Sol** for review. Claude Code profiles combine Haiku, Sonnet and Opus. Antigravity can inherit the main Gemini model.

[Choosing models](docs/model-strategy.md)

## Terminal commands

| Command | Purpose |
|---|---|
| `plex` | Configure or refresh this project |
| `plex status` | Check the installation |
| `plex update` | Download an update and open setup |
| `plex uninstall --dry-run` | Preview team removal |
| `plex uninstall` | Remove this project's managed team |

If the optional command is absent, use `~/.local/share/plex-ai/setup.sh`.
Uninstall preserves surrounding instructions, preferences, backups and the shared plugin.
[Full CLI reference and shared-plugin removal →](docs/installation.md#uninstall)

## Evidence and limitations

In October 2026, 15 completed trials of one form passed all 12 browser checks. Stopped attempts are tracked separately. These historical trials have no plain Codex control and cannot establish a quality or cost advantage for 0.26.0.

[Guides](docs/README.md) · [Measured results](docs/testing.md) · [Benchmark lab](docs/benchmark.md)

## Documentation and contributing

**[Documentation](docs/README.md)** · **[Architecture](docs/architecture.md)** · **[Contributing](CONTRIBUTING.md)** · **[Changelog](CHANGELOG.md)** · **[Issues](https://github.com/pnetcloud/plex-ai/issues)**

Plex AI by pNet. CLI and skill names remain `plex`.
[MIT license](LICENSE). Adapted role instructions credit
[Awesome Codex Subagents](https://github.com/VoltAgent/awesome-codex-subagents);
see [third-party notices](THIRD_PARTY_NOTICES.md).
