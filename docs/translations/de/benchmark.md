# Testlabor

[English](../../benchmark.md) · [Русский](../ru/benchmark.md) · [Deutsch](benchmark.md) · [简体中文](../zh-CN/benchmark.md)

Im Oktober 2026 bestanden 15 abgeschlossene Durchläufe derselben Formularaufgabe alle 12 Browserprüfungen. Abbrüche sind separat erfasst. Ohne Kontrollgruppe mit reinem Codex belegen diese historischen Daten keinen Qualitäts- oder Kostenvorteil für 0.26.0.

Das neue Protokoll vergleicht fünf Konfigurationen an sechs Aufgaben. Hauptmodell, Werkzeugversionen, Rechte und Ausgangsdateien bleiben gleich. Jede Kombination dreimal in wechselnder Reihenfolge ausführen. Auch Fehlschläge zählen. Neue Vergleichswerte stehen noch aus.

1. Codex
2. Codex + PNet Pro ×4
3. Codex + BMad Pro ×4
4. Codex + PNet Ultra ×4
5. Codex + PNet Ultra ×8 Auto

```sh
python3 benchmarks/lab.py prepare /tmp/plex-trials
python3 benchmarks/lab.py report /tmp/plex-trials/results.csv
```

Erfassen Sie Abnahme, Ersterfolg, Regressionen, Eingriffe, unnötige Freigaben, Wiederholungen, Zeit sowie Tokens im Hauptchat und insgesamt. Die Kosten aller Versuche nur bei vollständigen Daten und mindestens einem Erfolg durch die Zahl der Abnahmen teilen.

[Protocol](../../../benchmarks/README.md) · [Results](testing.md) · [Evaluation](../../../EVALUATION.md)

[← Anleitungen](index.md) · [Wie Plex Aufgaben verteilt](orchestration.md)
