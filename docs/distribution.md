# Installation packages

[English](distribution.md) · [Русский](translations/ru/distribution.md) · [Deutsch](translations/de/distribution.md) · [简体中文](translations/zh-CN/distribution.md)

Choose one installation method per client. Python 3.11+ is required. Start with PNet for a project without BMad.

| Package | Use |
|---|---|
| [CLI](installation.md) | Guided setup, shared plugins, project roles and updates. |
| `plex-skill-*.zip` | Extract the whole plex folder under .agents/skills/ for Codex. Ask Plex to preview setup. |
| `plex-{codex,claude,antigravity}-*.zip` | One native plugin per archive. Keep hidden manifests. Configure roles via plex-setup after installation. |

Verify the selected file against SHA256SUMS from the same release. The source folder skills/plex alone lacks the team catalog. Reopen the client after configuration. Refresh in the destination environment if inherited client settings change.

[GitHub releases](https://github.com/pnetcloud/plex-ai/releases) · [ZIP · v0.27.1](releases/v0.27.1.md) · [Build](../plugins/README.md)

[← Guides](README.md) · [Choosing a workflow](comparison.md)
