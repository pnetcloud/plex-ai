# Beispielaufgaben

[English](../../examples.md) · [Русский](../ru/examples.md) · [Deutsch](examples.md) · [简体中文](../zh-CN/examples.md)

## Codex · PNet

Speichern Sie dieses Beispiel in einem leeren Testprojekt als `cart.py`.

```python
def total(items):
    return sum(items[:-1])
```

```text
$plex pro x2 auto Untersuche, warum der letzte Artikel fehlt. Prüfe die Summen für [], [2,3] und [7]. Keine Dateien ändern.
```

Im Test untersuchte Explorer den Listenausschnitt. QA prüfte die Eingaben unabhängig. Nur der leere Warenkorb stimmte.

![Codex · PNet](../../assets/readme/plex-demo.gif)

## Claude Code · PNet

```text
/plex:plex Korrigiere die Summe. Behalte die API bei. Ergänze einen Test für einen Artikel und führe die Tests aus.
```

## Antigravity · BMad

```text
Use Plex. Plane die Umstellung auf ganzzahlige Centbeträge. Nenne Rundungsfragen und Rollback-Schritte. Keine Änderungen.
```

Nutzen Sie die Befehle des jeweiligen Plugins. Im portablen Paket rufen Sie den einzelnen Plex-Skill auf. Prüfen Sie vorab die BMad-Workflows.

[← Anleitungen](index.md) · [Installationspakete](distribution.md)
