<p align="center">
  <img src="assets/readme/hero-banner.png" width="800" alt="Plex AI by pNet with the Triad mark on a dark mineral background">
</p>

# Plex AI documentation

[English](README.md) · [Русский](translations/ru/index.md) · [Deutsch](translations/de/index.md) · [简体中文](translations/zh-CN/index.md)

Plex configures and coordinates agent teams in Codex, Claude Code and Antigravity.

[Interactive Codex request builder](https://pnetcloud.github.io/plex-ai/)

## Start here

1. [Install Plex](installation.md) — standard or dev mode, prerequisites and removal.
2. [Choose a team and profile](configuration.md) — models, interaction and concurrency.
3. [Use Plex in chat](../README.md#use-in-chat) — explicit coordination and verification.

## Explore the guides

| Guide | Purpose |
|---|---|
| [About Plex](product.md) | Purpose, philosophy and scope |
| [Installation and all parameters](installation.md) | Installation, dev mode and all CLI options |
| [Configuration](configuration.md) | Team/profile settings and overrides |
| [Host compatibility](host-compatibility.md) | Native paths, model constraints and verification coverage |
| [Architecture](architecture.md) | Configuration, installation and coordination |
| [Role contracts](role-contracts.md) | Responsibilities and instruction authoring |
| [Development](development.md) | Source layout and contributor checks |
| [Testing and efficiency](testing.md) | Consolidated results, tokens, cost and quality observations |
| [How Plex routes work](orchestration.md) | Routes and review |
| [Autonomy and approvals](autonomy.md) | Decisions and limits |
| [Context and memory](context-management.md) | Handoffs |
| [Choosing models](model-strategy.md) | Profiles and costs |
| [Tasks to try](examples.md) | Chat prompts |
| [Installation packages](distribution.md) | ZIP, CLI, plugins |
| [Choosing a workflow](comparison.md) | PNet, BMad, Codex |
| [Benchmark lab](benchmark.md) | Repeatable trials |

For new experiments use the [evaluation protocol](../EVALUATION.md),
[plan template](templates/experiment-plan.md) and [report template](templates/evaluation-report.md).
English is the maintained source; translations mirror these filenames.

<details>
<summary>Release archive</summary>

| Version | Changes |
|---|---|
| [v0.27.3](releases/v0.27.3.md) | Development source verification |
| [v0.27.2](releases/v0.27.2.md) | Explicit workflow consent |
| [v0.27.1](releases/v0.27.1.md) | Safer setup and checkpoint handling |
| [v0.27.0](releases/v0.27.0.md) | Verified updates and optional Claude access |
| [v0.26.0](releases/v0.26.0.md) | Portable skill and native plugins |
| [v0.25.0](releases/v0.25.0.md) | Codex chat controls |
| [v0.24.0](releases/v0.24.0.md) | Codex chat profiles |
| [v0.23.1](releases/v0.23.1.md) | Risk-based review |
| [v0.23.0](releases/v0.23.0.md) | Coordinator-led routing |
| [v0.22.0](releases/v0.22.0.md) | Automatic plugin migration |
| [v0.21.1](releases/v0.21.1.md) | PM intake and review reuse |
| [v0.21.0](releases/v0.21.0.md) | BMad 7.2 · Runtime checks |
| [v0.20.0](releases/v0.20.0.md) | Gemini 4 · Claude 5.5 |
| [v0.19.4](releases/v0.19.4.md) | GPT-6.3 Astra for OpenAI Ultra and Ultra+ specialists in both teams. |
| [v0.19.3](releases/v0.19.3.md) | GPT-6.2 Sol and Astra in both OpenAI team profiles. |
| [v0.19.2](releases/v0.19.2.md) | Acceptance-based supervision and current checkpoints without repeated coordination loops. |
| [v0.19.1](releases/v0.19.1.md) | Recover matching Codex routing after comment removal; clearer Terra coordinator guidance. |
| [v0.19.0](releases/v0.19.0.md) | Validate new executable BMad requirements before code and require independent candidate review. |
| [v0.18.1](releases/v0.18.1.md) | Terra development on Codex Pro and Terra coordinator recommendations for Pro/Pro+. |
| [v0.18.0](releases/v0.18.0.md) | Claude cache updates, managed package access and compatible Markdown handoffs. |
| [v0.17.1](releases/v0.17.1.md) | Show current and target versions before update or preview. |
| [v0.17.0](releases/v0.17.0.md) | Readable Markdown agent handoffs with validated contracts and legacy JSON compatibility. |
| [v0.16.2](releases/v0.16.2.md) | Readable TOML metadata, automatic migration and full-context reminders. |
| [v0.16.0](releases/v0.16.0.md) | Execution ownership and Markdown memory with automatic migration. |
| [v0.15.0](releases/v0.15.0.md) | Resume from completed handoffs; classify routes and safely install BMad skills. |
| [v0.14.0](releases/v0.14.0.md) | PM-first BMad route selection and direct workflow entries. |
| [v0.13.1](releases/v0.13.1.md) | Bounded assignments, terminal delivery and preserved evidence. |
| [v0.13.0](releases/v0.13.0.md) | Bounded coordinator focus, session state and DevOps specialists. |
| [v0.12.3](releases/v0.12.3.md) | Aligned coordinator recommendations across teams and providers. |
| [v0.12.2](releases/v0.12.2.md) | Reconfigure edited managed roles with verified backups. |
| [v0.12.1](releases/v0.12.1.md) | Reconfigure edited managed roles with verified backups. |
| [v0.12.0](releases/v0.12.0.md) | Six balanced model tiers for both teams. |
| [Release notes](releases/v0.11.1.md) | v0.11.1: Managed native Codex child-thread capacity. |
| [Release notes](releases/v0.11.0.md) | v0.11.0: Managed native Codex child-thread capacity. |
| [Release notes](releases/v0.10.1.md) | v0.10.1: Verify blocker source and applicability. |
| [Release notes](releases/v0.10.0.md) | v0.10.0: Validated subagent responses and clearer help requests. |
| [Release notes](releases/v0.9.1.md) | v0.9.1: Documentation hotfix: clearer model profiles and agent orchestration. |
| [Release notes](releases/v0.9.0.md) | v0.9.0: Plex no longer manages token budgets. |
| [Release notes](releases/v0.8.1.md) | v0.8.1: Codex roles inherit permissions from the main chat. |
| [Release notes](releases/v0.8.0.md) | v0.8.0: Goal token budgets are optional and unset by default. |
| [Release notes](releases/v0.7.2.md) | v0.7.2: Larger dark README banner and synchronized presentation assets. |
| [Release notes](releases/v0.7.1.md) | v0.7.1: README status and installation prerequisites. |
| [Release notes](releases/v0.7.0.md) | v0.7.0: Manager-owned contracts, optional Plan/Goal and BMad Build Auto. |
| [Release notes](releases/v0.6.1.md) | v0.6.1: Mandatory specialist intake before routing or implementation. |
| [Release notes](releases/v0.6.0.md) | v0.6.0: Auto, Codex native roles, Plex AI presentation. |
| [Release notes](releases/v0.5.11.md) | v0.5.11: Stable macOS CI, coordinator delegation and setup defaults. |
| [Release notes](releases/v0.5.9.md) | v0.5.9: Active-team dispatch and optional legacy-agent cleanup. |
| [Release notes](releases/v0.5.8.md) | v0.5.8: Documentation and short Codex skill names |
| [Release notes](releases/v0.5.7.md) | v0.5.7: Coordinator structure and contributor guide |
| [Release notes](releases/v0.5.6.md) | v0.5.6: task routes and BMad activation evidence |
| [Release notes](releases/v0.5.5.md) | v0.5.5: Claude delegation fixes and regular release |
| [Release notes](releases/v0.5.4.md) | v0.5.4 preview: contents, installation and limitations |
| [Release notes](releases/v0.5.3.md) | v0.5.3 preview: contents, installation and limitations |
| [Release notes](releases/v0.5.2.md) | v0.5.2 preview: contents, installation and limitations |
| [Release notes](releases/v0.5.1.md) | v0.5.1 preview: contents, installation and limitations |
| [Release notes](releases/v0.5.0.md) | v0.5.0 preview: contents, installation and limitations |
| [Release notes](releases/v0.4.0.md) | v0.4.0 preview: contents, installation and limitations |
| [Release notes](releases/v0.3.1.md) | v0.3.1 preview: contents, installation and limitations |
| [Release notes](releases/v0.3.0.md) | v0.3.0 preview: contents, installation and limitations |
| [Release notes](releases/v0.2.0.md) | v0.2.0 preview: contents, installation and limitations |
| [Release notes](releases/v0.1.0.md) | v0.1.0 preview: contents, installation and limitations |

</details>
