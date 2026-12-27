# Kontext und Gedächtnis

[English](../../context-management.md) · [Русский](../ru/context-management.md) · [Deutsch](context-management.md) · [简体中文](../zh-CN/context-management.md)

Bei einer Warenkorbregression braucht die Analyse Eingaben, Sollwert und Berechnungspfad. Dev braucht Ursache, erlaubte Dateien und einen Test. Vollständige Terminalprotokolle sind selten nötig.

```mermaid
flowchart TD
    C[Coordinator] -->|Input + scope| E[Explorer]
    C -->|Expected behavior| Q[QA]
    E -->|Cause + source| C
    Q -->|Observed results| C
```

Plex prüft Aufträge und Antworten zur aktuellen Revision. Ein korrektes Format belegt noch keine Aussage. Prüfen Sie Befehl, Datei oder Verhalten.

Sitzungsnotizen halten Ziel, Entscheidungen, offene Arbeit und Belege fest. Gesprächsverlauf und neue Korrekturen bleiben relevant. Vor erneutem Bearbeiten prüfen, was sich geändert hat. Hauptchat und Unteraufträge getrennt messen. Zusätzliche Aufrufe können den Gesamtverbrauch erhöhen.

[Session state](../../../skills/plex/references/coordinator-state.md) · [Assignments](../../../skills/plex/references/assignments.md)

[← Anleitungen](index.md) · [Modelle auswählen](model-strategy.md)
