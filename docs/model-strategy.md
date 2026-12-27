# Choosing models

[English](model-strategy.md) · [Русский](translations/ru/model-strategy.md) · [Deutsch](translations/de/model-strategy.md) · [简体中文](translations/zh-CN/model-strategy.md)

Start on Pro. If implementation is sound but review misses edge cases, change the reviewer first. If decisions are unclear, improve the assignment before raising reasoning effort. Recheck one change at a time.

These are **Plex configuration profiles**, independent of provider subscription plans.
For **multi-agent orchestration in OpenAI Codex**, both teams recommend **GPT-6.2 Sol** for the coordinator on Plus (low), Pro (medium) and Pro+ (high). On Ultra (low) and Ultra+ (medium), both teams recommend **GPT-6.3 Astra** for the coordinator and assign it to Dev and DevOps. Select the main-chat model yourself. Plex configures only the subagents.

Each cell shows **development → code review** in the bundled `pnet` team.

| Client / model provider | Basic | Plus | Pro | Pro+ | Ultra | Ultra+ |
|---|---|---|---|---|---|---|
| OpenAI Codex | Luna → Luna | Luna → Sol | Terra → Sol | Sol → Sol | Astra → Astra | Astra → Astra |
| Claude Code / Anthropic | Haiku → Haiku | Haiku → Sonnet | Haiku → Sonnet | Sonnet → Sonnet | Sonnet → Opus | Sonnet → Opus |
| Antigravity / Google Gemini | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` |
| Antigravity / Anthropic | Sonnet low → Sonnet low | Sonnet low → Sonnet medium | Sonnet low → Sonnet high | Sonnet medium → Sonnet high | Sonnet medium → Opus medium | Sonnet high → Opus high |

For Google Antigravity, select the recommended main-chat model so Dev inherits it: Gemini 4 Hydrogen (Basic–Pro), Carbon (Pro+) or Neon (Ultra/Ultra+). Carbon and Neon require eligible Google access.

- **Basic:** one base model across `pnet` roles. **Plus:** separate implementation and review models where configured.
- **Pro:** Terra development in Codex; more reasoning for selected roles in other clients. **Pro+:** Sol/Sonnet development and review. **Ultra:** Astra/Opus specialists join. **Ultra+:** higher reasoning effort.
- **BMad:** uses team- and provider-specific role recipes; the table above is for `pnet`.
- **Inherit:** use client/session defaults. In the Gemini profiles, `inherit` is not a pinned Gemini Pro model.

Configured IDs: Luna = `gpt-6-luna`, Terra = `gpt-6.1-terra`, Sol (GPT-6.2 Sol) = `gpt-6.2-sol`, Astra (GPT-6.3 Astra) = `gpt-6.3-astra`.
Claude Code profiles pin Haiku 5.5, Sonnet 5.5 and Opus 5.5. Use Claude Code 2.1.293 or newer with access to these Anthropic model IDs. For a provider with different IDs, set a project model override or choose the inherit profile.

Antigravity’s Anthropic profiles use `claude-sonnet-5-5-{low,medium,high}` and `claude-opus-5-5-{low,medium,high}`.
These are shipped settings, not a guarantee of model availability or cost savings. Setup shows effective settings including project overrides.

[All pnet role settings](../teams/pnet/profiles/) · [All BMad role settings](../teams/bmad/profiles/) · [Profile configuration](configuration.md)

Choose interaction and concurrency settings for your project. **Update only** preserves
settings; **Reconfigure** opens the menus. See [configuration](configuration.md).

Compare cost per accepted task, including failed attempts. Count cached input, uncached input and output at the actual model rates. A lower token count alone does not establish a lower cost.

[← Guides](README.md) · [Tasks to try](examples.md)
