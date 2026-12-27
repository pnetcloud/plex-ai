<p align="center">
  <img src="../../assets/readme/hero-banner.png" width="800" alt="Plex AI von pNet mit dem Triad-Zeichen auf dunklem mineralischem Hintergrund">
</p>

# Plex-Dokumentation

[English](../../README.md) · [Русский](../ru/index.md) · [Deutsch](index.md) · [简体中文](../zh-CN/index.md)

Plex konfiguriert und koordiniert Agententeams in Codex, Claude Code und Antigravity.

[Interaktive Codex-Steuerung](https://pnetcloud.github.io/plex-ai/)

## Hier beginnen

1. [Plex installieren](installation.md) — Voraussetzungen, Standard- und Dev-Modus.
2. [Team und Profil wählen](configuration.md) — Modelle, Interaktion und Parallelität.
3. [Plex im Chat verwenden](README.md) — Koordination und Prüfung.

| Anleitung | Inhalt |
|---|---|
| [Über Plex](product.md) | Zweck, Prinzipien und Umfang |
| [Installation und alle Optionen](installation.md) | Installation, Entwicklungsmodus und alle CLI-Optionen |
| [Konfiguration](configuration.md) | Team-, Profil- und Override-Einstellungen |
| [Kompatibilität](host-compatibility.md) | Native Pfade, Modellgrenzen und Prüfstand |
| [Architektur](architecture.md) | Konfiguration, Installation und Koordination |
| [Rollenverträge](role-contracts.md) | Verantwortlichkeiten und Anweisungen |
| [Entwicklung](development.md) | Quellstruktur und Prüfungen |
| [Tests und Effizienz](testing.md) | Ergebnisse, Token, Kosten und Qualitätsbeobachtungen |
| [Wie Plex Aufgaben verteilt](orchestration.md) | Wege und Reviews |
| [Autonomie und Freigaben](autonomy.md) | Entscheidungen und Grenzen |
| [Kontext und Gedächtnis](context-management.md) | Übergaben |
| [Modelle auswählen](model-strategy.md) | Profile und Kosten |
| [Beispielaufgaben](examples.md) | Chat-Beispiele |
| [Installationspakete](distribution.md) | ZIP, CLI, Plugins |
| [Arbeitsweisen im Vergleich](comparison.md) | PNet, BMad, Codex |
| [Testlabor](benchmark.md) | Reproduzierbare Tests |

Für Experimente: [Prüfprotokoll](../../../EVALUATION.md),
[Versuchsplan](templates/experiment-plan.md) und [Berichtsvorlage](templates/evaluation-report.md).
Englisch ist die gepflegte Quelle; Übersetzungen spiegeln die Dateinamen.

<details>
<summary>Release-Archiv</summary>

| Version | Änderungen |
|---|---|
| [v0.27.3](releases/v0.27.3.md) | Quelle im Entwicklungsmodus prüfen |
| [v0.27.2](releases/v0.27.2.md) | Ausdrückliche Workflow-Freigaben |
| [v0.27.1](releases/v0.27.1.md) | Sicherere Einrichtung und Sitzungsdaten |
| [v0.27.0](releases/v0.27.0.md) | Geprüfte Updates und optionaler Claude-Zugriff |
| [v0.26.0](releases/v0.26.0.md) | Portabler Skill und native Plugins |
| [v0.25.0](releases/v0.25.0.md) | Teamsteuerung im Codex-Chat |
| [v0.24.0](releases/v0.24.0.md) | Profile im Codex-Chat |
| [v0.23.1](releases/v0.23.1.md) | Risikobasierte Reviews |
| [v0.23.0](releases/v0.23.0.md) | Der Koordinator wählt den Ablauf |
| [v0.22.0](releases/v0.22.0.md) | Automatische Plugin-Migration |
| [v0.21.1](releases/v0.21.1.md) | PM-Einschätzung und Prüfung wiederverwenden |
| [v0.21.0](releases/v0.21.0.md) | BMad 7.2 · Laufzeitprüfung |
| [v0.20.0](releases/v0.20.0.md) | Gemini 4 · Claude 5.5 |
| [v0.19.4](releases/v0.19.4.md) | GPT-6.3 Astra für OpenAI-Spezialisten in Ultra und Ultra+ beider Teams. |
| [v0.19.3](releases/v0.19.3.md) | GPT-6.2 Sol und Astra in den OpenAI-Profilen beider Teams. |
| [v0.19.2](releases/v0.19.2.md) | Fortschrittsprüfung anhand der Abnahme und aktuelle Checkpoints ohne Koordinationsschleifen. |
| [v0.19.1](releases/v0.19.1.md) | Passendes Codex-Routing nach entfernten Kommentaren erhalten; klarere Terra-Empfehlung. |
| [v0.19.0](releases/v0.19.0.md) | Neue ausführbare BMad-Anforderungen vor der Umsetzung prüfen und Kandidaten unabhängig reviewen. |
| [v0.18.1](releases/v0.18.1.md) | Terra-Entwicklung in Codex Pro und Koordinator-Empfehlungen für Pro/Pro+. |
| [v0.18.0](releases/v0.18.0.md) | Claude-Cache-Updates, verwalteter Paketzugriff und Markdown-Übergaben. |
| [v0.17.1](releases/v0.17.1.md) | Aktuelle und gewählte Version vor Update und Vorschau anzeigen. |
| [v0.17.0](releases/v0.17.0.md) | Lesbare Markdown-Agentenverträge mit Validierung und JSON-Kompatibilität. |
| [v0.16.2](releases/v0.16.2.md) | Lesbare TOML-Metadaten, automatische Migration und vollständiger Kontext. |
| [v0.16.0](releases/v0.16.0.md) | Eigenständige Ausführung und Markdown-Zustand mit automatischer Migration. |
| [v0.15.0](releases/v0.15.0.md) | Fortsetzung nach erledigten Übergaben, Aufgabenrouting und sichere BMad-Installation. |
| [v0.14.0](releases/v0.14.0.md) | PM-first-Auswahl von BMad-Abläufen und direkte Workflow-Einstiege. |
| [v0.13.1](releases/v0.13.1.md) | Begrenzte Aufträge, endgültige Lieferung und erhaltene Nachweise. |
| [v0.13.0](releases/v0.13.0.md) | Begrenzter Koordinatorzustand, Zielwarteschlange und DevOps. |
| [v0.12.3](releases/v0.12.3.md) | Abgestimmte Koordinator-Empfehlungen für Teams und Anbieter. |
| [v0.12.2](releases/v0.12.2.md) | Geänderte Rollen mit geprüften Backups neu konfigurieren. |
| [v0.12.1](releases/v0.12.1.md) | Geänderte Rollen mit geprüften Backups neu konfigurieren. |
| [v0.12.0](releases/v0.12.0.md) | Sechs abgestimmte Modellstufen für beide Teams. |
| [Versionshinweise](releases/v0.11.1.md) | v0.11.1: Verwaltung der nativen Codex-Kapazität für Kind-Threads. |
| [Versionshinweise](releases/v0.11.0.md) | v0.11.0: Verwaltung der nativen Codex-Kapazität für Kind-Threads. |
| [Versionshinweise](releases/v0.10.1.md) | v0.10.1: Quelle und Anwendbarkeit von Blockern prüfen. |
| [Versionshinweise](releases/v0.10.0.md) | v0.10.0: Geprüfte Subagenten-Antworten und klare Hilfsanfragen. |
| [Versionshinweise](releases/v0.9.1.md) | v0.9.1: Dokumentations-Hotfix: verständlichere Modellprofile und Agenten-Orchestrierung. |
| [Versionshinweise](releases/v0.9.0.md) | v0.9.0: Plex verwaltet keine Tokenbudgets mehr. |
| [Versionshinweise](releases/v0.8.1.md) | v0.8.1: Codex-Rollen erben Berechtigungen vom Hauptchat. |
| [Versionshinweise](releases/v0.8.0.md) | v0.8.0: Goal-Tokenbudgets sind optional und standardmäßig nicht gesetzt. |
| [Versionshinweise](releases/v0.7.2.md) | v0.7.2: Größeres dunkles README-Banner und abgestimmte Präsentationsgrafiken. |
| [Versionshinweise](releases/v0.7.1.md) | v0.7.1: Projektstatus und Installationsvoraussetzungen in den READMEs. |
| [Versionshinweise](releases/v0.7.0.md) | v0.7.0: PM/PO-Aufträge, optionale Plan/Goal-Modi und BMad Build Auto. |
| [Versionshinweise](releases/v0.6.1.md) | v0.6.1: Verbindliche Fachbewertung vor Routing und Umsetzung. |
| [Versionshinweise](releases/v0.6.0.md) | v0.6.0: Auto, native Codex-Rollen und Plex-AI-Präsentation. |
| [Versionshinweise](releases/v0.5.11.md) | v0.5.11: Stabile macOS-CI, Delegation und Setup-Vorgaben. |
| [Versionshinweise](releases/v0.5.9.md) | v0.5.9: Nur aktive Teamrollen und optionale Bereinigung alter Agenten. |
| [Versionshinweise](releases/v0.5.8.md) | v0.5.8: Dokumentation und kurze Codex-Skill-Namen |
| [Versionshinweise](releases/v0.5.7.md) | v0.5.7: Einheitliche Koordinatorstruktur und Beitragsleitfaden |
| [Versionshinweise](releases/v0.5.6.md) | v0.5.6: Aufgabenrouten und BMad-Aktivierungsbelege |
| [Versionshinweise](releases/v0.5.5.md) | v0.5.5: Claude-Korrekturen und reguläre Veröffentlichung |
| [Versionshinweise](releases/v0.5.4.md) | Vorschau v0.5.4: Inhalt, Installation und Grenzen |
| [Versionshinweise](releases/v0.5.3.md) | Vorschau v0.5.3: Inhalt, Installation und Grenzen |
| [Versionshinweise](releases/v0.5.2.md) | Vorschau v0.5.2: Inhalt, Installation und Grenzen |
| [Versionshinweise](releases/v0.5.1.md) | Vorschau v0.5.1: Inhalt, Installation und Grenzen |
| [Versionshinweise](releases/v0.5.0.md) | Vorschau v0.5.0: Inhalt, Installation und Grenzen |
| [Versionshinweise](releases/v0.4.0.md) | Vorschau v0.4.0: Inhalt, Installation und Grenzen |
| [Versionshinweise](releases/v0.3.1.md) | Vorschau v0.3.1: Inhalt, Installation und Grenzen |
| [Versionshinweise](releases/v0.3.0.md) | Vorschau v0.3.0: Inhalt, Installation und Grenzen |
| [Versionshinweise](releases/v0.2.0.md) | Vorschau v0.2.0: Inhalt, Installation und Grenzen |
| [Versionshinweise](releases/v0.1.0.md) | Vorschau v0.1.0: Inhalt, Installation und Grenzen |

</details>
