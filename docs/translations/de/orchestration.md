# Wie Plex Aufgaben verteilt

[English](../../orchestration.md) · [Русский](../ru/orchestration.md) · [Deutsch](orchestration.md) · [简体中文](../zh-CN/orchestration.md)

Der aktuelle Chat verantwortet das Ergebnis. Er wählt für jede offene Entscheidung eine Fachrolle und prüft das Gesamtergebnis am Auftrag.

| Aufgabe | Team | Beispielablauf |
|---|---|---|
| Bekannter Fehler | PNet / BMad | Dev → gezielter Test |
| Unklare Regression | PNet | Explorer → Dev → QA |
| Offene Abnahmekriterien | BMad | PM → PO → Dev |
| Neue Dienstgrenze | BMad | Architect → Dev → Reviewer |
| Neuer Bezahlablauf | BMad | UX → Dev → Browsertest |

Das sind mögliche Abläufe. Klare Korrekturen gehen direkt an Dev. PM klärt Anforderungen, erstellt formale Pläne oder beurteilt unabhängig. In BMad kann PO Entscheidungen spezifizieren. Architekturhilfe lohnt sich bei offenen Schnittstellen oder Zuständigkeiten. Ein bestehender Entwurf kann genügen.

Unabhängige Prüfungen können parallel laufen. Änderungen am selben Vertrag oder an denselben Dateien werden abgestimmt. Bei hohem Risiko ist eine unabhängige Prüfung sinnvoll. Eine ausreichende BMad-Prüfung derselben Revision zählt bereits. Neue Risiken oder Änderungen können eine weitere Prüfung rechtfertigen.

[Role contracts](role-contracts.md) · [BMad](../../../teams/bmad/README.md)

[← Anleitungen](index.md) · [Autonomie und Freigaben](autonomy.md)
