<p align="center">
  <img src="../../assets/readme/hero-banner.png" width="800" alt="Plex AI von pNet mit dem Triad-Zeichen auf dunklem mineralischem Hintergrund">
</p>

# Plex AI

[English](../../../README.md) · [Русский](../ru/README.md) · [Deutsch](README.md) · [简体中文](../zh-CN/README.md)

**Ein Auftrag. Ein eingespieltes KI-Team.**

Plex ist ein offenes Werkzeug für **Multi-Agenten-Orchestrierung** in OpenAI Codex, Claude Code und Google Antigravity. Geben Sie Ziel und Prüfkriterien vor. Plex wählt Fachrollen aus, koordiniert ihre Arbeit und zeigt die geprüften Ergebnisse.

[Projektseite](https://pnet.cloud/de/projects/plex-ai) · [GitHub](https://github.com/pnetcloud/plex-ai)

[![Latest Release](https://img.shields.io/github/v/release/pnetcloud/plex-ai?display_name=tag&style=flat-square)](https://github.com/pnetcloud/plex-ai/releases/latest) [![CI](https://github.com/pnetcloud/plex-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/pnetcloud/plex-ai/actions/workflows/ci.yml) [![MIT License](https://img.shields.io/github/license/pnetcloud/plex-ai?style=flat-square)](https://github.com/pnetcloud/plex-ai/blob/main/LICENSE)

**[Installieren](#quickstart)** · **[Funktionsweise](#how-it-works)** · **[Chat-Steuerung](#use-in-chat)** · **[Befehle erstellen](https://pnetcloud.github.io/plex-ai/)** · **[Dokumentation](index.md)** · **[Releases](https://github.com/pnetcloud/plex-ai/releases/latest)** · **[Problem melden](https://github.com/pnetcloud/plex-ai/issues)**

**Status: aktive Entwicklung; zur Erprobung verfügbar.** Unterstützung und Prüfungsumfang
unterscheiden sich je Client.

<a id="quickstart"></a>

## Schnellstart

Einzelner Skill gewünscht? [Portables Paket installieren](distribution.md).

Im Projektverzeichnis ausführen. Erforderlich sind Git, curl, die CLI des gewählten Clients sowie
uv oder Python 3.11+:

```sh
curl -fsSL https://raw.githubusercontent.com/pnetcloud/plex-ai/main/install.sh | bash
```

**Dev-Modus · Codex · projektlokale Skills**

```sh
curl -fsSL https://raw.githubusercontent.com/pnetcloud/plex-ai/main/install.sh | bash -s -- --dev --client codex
```

Clients, Bereich, Team und Modellprofil wählen; den Plan bestätigen. **Project** wird empfohlen. Danach eine neue Client-Sitzung öffnen.

Die normale Installation übernimmt beide Teile:

- **Gemeinsames Plugin** — wiederverwendbare Skills `plex` und `plex-setup` für den Client.
- **Teamkonfiguration** — native Agentenrollen und verwalteter Anweisungsblock auf Projekt- oder Benutzerebene.

Das Plugin allein konfiguriert kein Team. Im Dev-Modus ersetzen lokale Skill-Links das gemeinsame Plex-Plugin in diesem Projekt.

[Voraussetzungen, BMad, Dev-Modus und alle Optionen](installation.md).

**Codex**

```text
$plex pro x2 auto Ermittle die Einstiegspunkte und den Testbefehl. Keine Änderungen.
```

## Warum Plex?

- **[Autonomie und Freigaben](autonomy.md)** — Überlassen Sie Routinekorrekturen dem Team. Entscheidungen mit Freigabepflicht bleiben bei Ihnen.
- **[Kontext und Gedächtnis](context-management.md)** — Jede Rolle erhält Ziel, erlaubte Dateien und einen Test. Ausführliche Protokolle bleiben im jeweiligen Chat.
- **[Modelle auswählen](model-strategy.md)** — Wählen Sie Modelle und Denkaufwand je Rolle, ohne den Hauptchat umzustellen.
- **[Wie Plex Aufgaben verteilt](orchestration.md)** — Prüfen Sie unabhängig voneinander und nutzen Sie vorhandene Reviews derselben Version.
- **[Ergebnis prüfen](role-contracts.md)** — Legen Sie vor der Umsetzung Abnahmekriterien fest. Prüfen Sie die Ergebnisse und noch offene Tests.

<details>
<summary>Demo in 35 Sekunden · Codex ×2</summary>

![Explorer + QA](../../assets/readme/plex-demo.gif)

</details>

<a id="use-in-chat"></a>

## Chat-Beispiele

Neue Codex-Projekte starten mit **Pro ×4 balanced**. Client-Limits gelten. Im Chat eingeben.

| Codex | Wirkung |
|---|---|
| `$plex` | Gespeicherte Vorgaben im neuen Chat nutzen |
| `$plex pro` / `$plex ultra` | Profil wechseln und gespeichertes Limit übernehmen |
| `$plex ultra x8 auto` | Ultra, bis zu acht Aufträge, Auto |
| `$plex x2` | Höchstens zwei offene Aufträge |
| `$plex balanced` | Nur den Interaktionsmodus wechseln |
| `$plex status` | Gespeicherte und aktive Werte vergleichen |
| `$plex reset` | Chat-Anpassungen zurücksetzen |
| `$plex default pro x4 auto` | Neue Vorgaben speichern |

**Claude Code** · `/plex:plex` · `/plex:plex-setup`

**Antigravity** · `Use Plex`

**Codex** · `$plex-setup` · [Beispielaufgaben](examples.md)

<a id="how-it-works"></a>

## Ablauf

| Aufgabe | Team | Beispielablauf |
|---|---|---|
| Bekannter Fehler | PNet / BMad | Dev → gezielter Test |
| Unklare Regression | PNet | Explorer → Dev → QA |
| Offene Abnahmekriterien | BMad | PM → PO → Dev |
| Neue Dienstgrenze | BMad | Architect → Dev → Reviewer |
| Neuer Bezahlablauf | BMad | UX → Dev → Browsertest |

[Arbeitsweisen im Vergleich](comparison.md) · [Beispielaufgaben](examples.md)

## Teams und Modelle

| Team | Zweck |
|---|---|
| **pnet** | Allgemeine Entwicklung: PM, explorer, researcher, dev, reviewer, QA und DevOps; ohne BMad |
| **bmad** | Installierte BMad-Personas und Workflows plus nativer DevOps; Setup bietet ausgewählte Abhängigkeiten und Projektinitialisierung |

**Inherit, Basic, Plus, Pro, Pro+, Ultra und Ultra+** konfigurieren Subagenten. Das Hauptchatmodell wählst du; Setup zeigt eine profilabhängige Empfehlung. Siehe [Konfiguration](configuration.md).

### Modi der Agenten-Orchestrierung

| Modus | Zusammenarbeit mit dem Team |
|---|---|
| **Interactive** | Anforderungen und wesentliche Entscheidungen gemeinsam klären |
| **Balanced** · Standard | Routinefragen selbst lösen; bei wesentlichen offenen Entscheidungen und erforderlichen Freigaben nachfragen |
| **Auto** | Autorisierte Arbeit ohne Warten auf Antworten ausführen; Ergebnisse und Blocker melden |

Dies sind **Plex-Konfigurationsprofile**, unabhängig von den Abonnements der Anbieter.
Für die **Multi-Agent-Orchestrierung in OpenAI Codex** empfehlen beide Teams **GPT-6.2 Sol** als Koordinator auf Plus (low), Pro (medium) und Pro+ (high). Auf Ultra (low) und Ultra+ (medium) empfehlen wir **GPT-6.3 Astra** und konfigurieren Dev und DevOps entsprechend. Wähle das Modell im Hauptchat selbst. Plex konfiguriert nur die Subagenten.

Bei PNet mit Codex Pro übernimmt **GPT-6.1 Terra** die Entwicklung und **GPT-6.2 Sol** die Prüfung. Claude Code kombiniert Haiku, Sonnet und Opus. Antigravity kann das gewählte Gemini-Modell übernehmen.

[Modelle auswählen](model-strategy.md)

## Terminalbefehle

| Aufgabe | Befehl |
|---|---|
| Projekt konfigurieren oder auffrischen | `plex` |
| Installation prüfen | `plex status` |
| Update herunterladen und Setup öffnen | `plex update` |
| Teamentfernung vorab anzeigen | `plex uninstall --dry-run` |
| Team dieses Projekts entfernen | `plex uninstall` |

Fehlt der optionale Befehl `plex`, stattdessen `~/.local/share/plex-ai/setup.sh` verwenden. **Update only** behält Einstellungen; **Reconfigure** öffnet die Menüs.

## Ergebnisse und Grenzen

Im Oktober 2026 bestanden 15 abgeschlossene Durchläufe derselben Formularaufgabe alle 12 Browserprüfungen. Abbrüche sind separat erfasst. Ohne Kontrollgruppe mit reinem Codex belegen diese historischen Daten keinen Qualitäts- oder Kostenvorteil für 0.26.0.

[Anleitungen](index.md) · [Messwerte](testing.md) · [Testlabor](benchmark.md)

## Deinstallation

`plex uninstall` im Projektverzeichnis ausführen. Unveränderte verwaltete Rollen, der Plex-Anweisungsblock und Skill-Links und Dev-Overrides werden entfernt; umgebende Anweisungen bleiben erhalten. Einstellungen, Backups und das gemeinsame Plugin bleiben bestehen.

Das gemeinsame **Codex-Plugin** ebenfalls entfernen, sobald andere Projekte es nicht mehr benötigen:

```sh
codex plugin remove plex@plex
```

Andere Clients und benutzerweite Teams: siehe [Deinstallation](installation.md#deinstallation).

## Weiterführend

- [Problem melden](https://github.com/pnetcloud/plex-ai/issues).
- [Dokumentation](index.md) — Einrichtung und Nutzung.
- [Mitwirken](../../../CONTRIBUTING.md).
- [Über Plex](product.md) — Zweck und Prinzipien.
- [Kompatibilität](host-compatibility.md) — Live-Tests für Codex und ausgewählte Antigravity-Konfigurationen; native Claude-Code-Aufgaben noch ungeprüft.
- [Tests und Effizienz](testing.md) — Methodik, Token-/Kostenmessungen und subjektive Qualitätsbewertung.
- [Architektur](architecture.md) — Zusammenspiel von Konfiguration und Koordination.

## Lizenz

[MIT](../../../LICENSE). Agentenanweisungen adaptieren [Awesome Codex Subagents](https://github.com/VoltAgent/awesome-codex-subagents);
siehe [Drittanbieterhinweise](../../../THIRD_PARTY_NOTICES.md).
