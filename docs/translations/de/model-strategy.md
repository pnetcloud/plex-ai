# Modelle auswählen

[English](../../model-strategy.md) · [Русский](../ru/model-strategy.md) · [Deutsch](model-strategy.md) · [简体中文](../zh-CN/model-strategy.md)

Beginnen Sie mit Pro. Übersieht die Prüfung Randfälle, ändern Sie zuerst die Reviewer-Einstellungen. Bei unklaren Entscheidungen präzisieren Sie den Auftrag, bevor Sie den Denkaufwand erhöhen. Ändern Sie jeweils eine Variable.

Dies sind **Plex-Konfigurationsprofile**, unabhängig von den Abonnements der Anbieter.
Für die **Multi-Agent-Orchestrierung in OpenAI Codex** empfehlen beide Teams **GPT-6.2 Sol** als Koordinator auf Plus (low), Pro (medium) und Pro+ (high). Auf Ultra (low) und Ultra+ (medium) empfehlen wir **GPT-6.3 Astra** und konfigurieren Dev und DevOps entsprechend. Wähle das Modell im Hauptchat selbst. Plex konfiguriert nur die Subagenten.

Jede Zelle zeigt **Entwicklung → Code-Review** für das mitgelieferte `pnet`-Team.

| Client / Modellanbieter | Basic | Plus | Pro | Pro+ | Ultra | Ultra+ |
|---|---|---|---|---|---|---|
| OpenAI Codex | Luna → Luna | Luna → Sol | Terra → Sol | Sol → Sol | Astra → Astra | Astra → Astra |
| Claude Code / Anthropic | Haiku → Haiku | Haiku → Sonnet | Haiku → Sonnet | Sonnet → Sonnet | Sonnet → Opus | Sonnet → Opus |
| Antigravity / Google Gemini | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` |
| Antigravity / Anthropic | Sonnet low → Sonnet low | Sonnet low → Sonnet medium | Sonnet low → Sonnet high | Sonnet medium → Sonnet high | Sonnet medium → Opus medium | Sonnet high → Opus high |

Wählen Sie in Google Antigravity das empfohlene Modell im Hauptchat, damit Dev es übernimmt: Gemini 4 Hydrogen (Basic–Pro), Carbon (Pro+) oder Neon (Ultra/Ultra+). Carbon und Neon erfordern den entsprechenden Google-Zugang.

- **Basic:** ein Basismodell für alle `pnet`-Rollen. **Plus:** getrennte Modelle für Umsetzung und Review, sofern konfiguriert.
- **Pro:** Terra für Codex-Entwicklung; höhere Reasoning-Stufen für ausgewählte Rollen anderer Clients. **Pro+:** Sol/Sonnet für Entwicklung und Review. **Ultra:** Spezialisten mit Astra/Opus. **Ultra+:** höherer Reasoning-Effort.
- **BMad:** dieselben Entwicklungs-/Review-Paare, aber Basic nutzt für Review bereits Sol, Sonnet, `inherit` beziehungsweise Sonnet medium. Planung, Architektur und weitere Rollen haben eigene Einstellungen.
- **Inherit:** Vorgaben des Clients/der Sitzung. In Gemini-Profilen legt `inherit` kein bestimmtes Gemini-Pro-Modell fest.

Konfigurierte IDs: Luna = `gpt-6-luna`, Terra = `gpt-6.1-terra`, Sol (GPT-6.2 Sol) = `gpt-6.2-sol`, Astra (GPT-6.3 Astra) = `gpt-6.3-astra`.
Die Claude-Code-Profile verwenden fest Haiku 5.5, Sonnet 5.5 und Opus 5.5. Verwenden Sie Claude Code ab 2.1.293 mit Zugriff auf diese Anthropic-Modelle. Bei anderen Modell-IDs können Sie das Modell im Projekt überschreiben oder inherit wählen.

Die Anthropic-Profile in Antigravity verwenden `claude-sonnet-5-5-{low,medium,high}` und `claude-opus-5-5-{low,medium,high}`.
Dies sind mitgelieferte Einstellungen, keine Garantie für Modellverfügbarkeit oder Einsparungen. Setup zeigt die wirksamen Einstellungen einschließlich Projektüberschreibungen.

[Alle pnet-Rollen](../../../teams/pnet/profiles/) · [Alle BMad-Rollen](../../../teams/bmad/profiles/) · [Profilkonfiguration](configuration.md)

Vergleichen Sie die Kosten pro abgenommener Aufgabe einschließlich Fehlversuchen. Berechnen Sie gecachte Eingaben, übrige Eingaben und Ausgaben zum tatsächlichen Modellpreis. Weniger Tokens allein belegen keine Ersparnis.

[← Anleitungen](index.md) · [Beispielaufgaben](examples.md)
