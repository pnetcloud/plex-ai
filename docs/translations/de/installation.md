# Installation

[English](../../installation.md) · [Русский](../ru/installation.md) · [Deutsch](installation.md) · [简体中文](../zh-CN/installation.md)

## Automatische Plugin-Migration

Führen Sie `plex update` für jeden installierten Client aus und öffnen Sie eine neue Sitzung. Das Setup installiert und prüft das gemeinsame Plugin `plex`, bevor es die alte Registrierung `pnet-plex` entfernt. Teameinstellungen und lokale Anpassungen bleiben erhalten.

Codex verwendet weiterhin `$plex` und `$plex-setup`. In Claude Code gelten jetzt `/plex:plex` und `/plex:plex-setup`. Antigravity führt das Plugin als `plex`.

Das gemeinsame Plugin gilt für alle Projekte des Clientprofils. Aktualisieren Sie die Rollen in jedem Projekt separat. Codex migriert mit `--dev` den verwalteten lokalen Block. Bei `--dev` und `--roles-only` bleiben gemeinsame Plugins unverändert.

## Installieren

Im Projektverzeichnis ausführen. Benötigt: Git, curl, die Client-CLI und uv oder Python 3.11+.

**Normal**

```sh
curl -fsSL https://raw.githubusercontent.com/pnetcloud/plex-ai/main/install.sh | bash
```

**Entwicklungsmodus · Codex**

```sh
curl -fsSL https://raw.githubusercontent.com/pnetcloud/plex-ai/main/install.sh | bash -s -- --dev --client codex
```

Client, Bereich, Team und Profil wählen, dann den Plan bestätigen. **Project** wird empfohlen. Anschließend eine neue Client-Sitzung öffnen.

Die abschließende Frage **Apply this plan?** wählt bei Installation und Aktualisierung **Yes** vor. Zum Abbrechen **No** wählen. Das Archivieren anderer Agenten und die Deinstallation benötigen weiterhin eine eigene Bestätigung.

Profile konfigurieren Subagenten. Das Modell des Root-Koordinators im Hauptchat wählen;
der Plan zeigt eine Empfehlung. Siehe [Hauptchat und Team](product.md#hauptchat-und-team).

Der Installer registriert das gemeinsame Plex-Plugin und wendet das Team an. Das Plugin liefert Skills; das Team-Setup native Rollen und den verwalteten Anweisungsblock. Der Dev-Modus nutzt lokale Skill-Links.

[Chat-Beispiele](README.md#chat-beispiele).

## Kurze Skill-Namen · Codex

Das Standard-Setup ergänzt `$plex` und `$plex-setup` durch Symlinks zum gemeinsamen Plex-Checkout; das Plugin bleibt aktiv. Projektinstallation: `.agents/skills/`. Benutzerinstallation: `$CODEX_HOME/skills/` (Standard `~/.codex/skills/`). Skill-Inhalte werden nicht kopiert. Den Quellcheckout behalten.

Bestehende Installationen einmal aktualisieren und eine neue Codex-Sitzung öffnen. Fremde Skills bleiben erhalten und werden als Konflikt gemeldet. `--roles-only` erhält vorhandene Verknüpfungen, ergänzt sie aber nicht bei einer Neuinstallation. Aufrufe mit Plugin-Präfix bleiben verfügbar.

## Andere Codex-Agenten

Plex-Aufträge verwenden ausschließlich exakte `plex-<role>`-Namen des geprüften aktiven Teams. Andere installierte oder eingebaute Agenten gehören nicht dazu; Workflow-eigene Ausführende folgen dem jeweiligen Workflow-Vertrag.

Setup zeigt andere `.toml`-Agenten im gewählten Geltungsbereich und bietet **Behalten** (Standard) oder **Ins Backup verschieben** an. Sie bleiben im Client verfügbar und können die Rollenwahl beeinflussen. Geeignete Dateien werden nach `.plex/backups/<timestamp>/codex/other-agents/` verschoben; bei Bedarf manuell daraus wiederherstellen. Andere Geltungsbereiche, Symlinks und explizit in `config.toml` registrierte Dateien bleiben erhalten. Geänderte verwaltete Rollen bleiben Konflikte.

Die native Codex-Rollenauswahl benötigt eine vertrauenswürdige Projektkonfiguration und eine neue Sitzung. Setup verwaltet die nötigen Einstellungen mit Sicherung und Eigentumsprüfung; abweichende persönliche Werte bleiben erhalten. Siehe [Konfiguration](configuration.md).

Wenn kein expliziter nativer Grenzwert gilt, speichert der Installer die Codex-Kindthread-Grenze aus `max(16, max_agents)`. Vorschau, Anwendung und Status unterscheiden unerledigte Plex-Aufträge von der maximalen Zahl offener Kindthreads; der Hauptthread ist ausgeschlossen. Die Aktivierung in der Sitzung bleibt bis zur Prüfung in Codex unbekannt. Der Installer startet Codex nie neu.

Bei unklarer Profil- oder Geltung einer übergeordneten Konfiguration bleiben ein
vorhandener, unveränderter Plex-Kapazitätsblock und sein Beleg auch bei geändertem
`max_agents` unverändert. Plex gibt seinen Schlüssel frei, wenn ein explizites
geerbtes Limit nachweislich gilt oder ein gleicher lokaler älterer Alias vorhanden ist.

Für unbeaufsichtigtes Aufräumen `--archive-other-agents --client codex` angeben; `--yes` allein behält andere Agenten. `--dry-run` verschiebt keine Dateien.

## Häufige Befehle

Fehlt der optionale `plex`-Befehl, etwa nach einer ersten Dev-Installation, unten `~/.local/share/plex-ai/setup.sh` statt `plex` verwenden.

| Aufgabe | Befehl |
|---|---|
| Projekt konfigurieren oder aktualisieren | `plex` |
| Konfiguration prüfen | `plex status` |
| Neuen Release laden und Setup öffnen | `plex update` |
| Setup ohne Änderungen prüfen | `plex --dry-run --client codex --project .` |
| Entfernung anzeigen | `plex uninstall --dry-run` |
| Projektteam entfernen | `plex uninstall` |
| Status als JSON | `plex status --json` |
| Entfernungsplan als JSON | `plex uninstall --dry-run --json` |

Bei einem bereits installierten Team:

| Option | Zweck |
|---|---|
| **Update only** | Einstellungen behalten, verwaltete Dateien aktualisieren. |
| **Reconfigure** | Menüs mit gespeicherten Werten öffnen. |

Explizite CLI-Optionen gelten weiterhin. `plex` nutzt den aktuellen Checkout; `plex update` lädt einen neueren veröffentlichten Release einschließlich Vorschauen.

Vor dem Download erscheinen die aktuelle Quellversion und das gewählte Ziel, etwa `Plex update: v0.17.0 → v0.17.1`. Die Vorschau zeigt denselben Übergang; eine nicht lesbare aktuelle Version erscheint als `unknown`.

## Entwicklungsmodus

- Nur Codex und Bereich **project**. Beide Plex-Skill-Ordner verweisen auf den Quellcheckout; dieser muss verfügbar bleiben.
- Das Projekt deaktiviert das gemeinsame Plugin; der verwaltete Anweisungsblock wählt lokale Plex-Skills. Codex muss dem Projekt vertrauen. Cloud-Plugins und andere gleichnamige Skills bleiben unberührt.
- Skill-Änderungen folgen den Links. Rollen-, Profil- und Workflow-Katalogänderungen benötigen Setup-Aktualisierung und eine neue Sitzung. Der Modus bleibt bis `--no-dev` erhalten.

| Aufgabe | Befehl |
|---|---|
| Arbeitscheckout verknüpfen | `./setup.sh --dev --client codex --project /path/to/project` |
| Zum gemeinsamen Plugin zurückkehren | `./setup.sh --no-dev --client codex --project /path/to/project` |

## BMad

Für die Einrichtung ist uv erforderlich. Claude Code und Antigravity benötigen zusätzlich Node.js und npm.

| Aufgabe | Befehl |
|---|---|
| Offizielle Plugins installieren und Projekt initialisieren | `plex --team bmad --client codex --install-bmad` |
| Mit vorhandenen Skills initialisieren | `plex --team bmad --client codex --init-bmad` |

Codex nutzt die offiziellen Plugins `bmad-core-tools` und `bmad-method`. Für Claude Code und Antigravity ergänzt Setup fehlende Skills aus dem Katalog von BMad 7.2.1 und behält gültige vorhandene Skills.

Die Abhängigkeiten gelten für alle Projekte des Benutzers. Die Initialisierung betrifft das aktuelle Projekt. Beides bleibt bei Abbruch oder späteren Fehlern erhalten. Mit `--project . --yes` gelten die Standardwerte.

Setup migriert gültige Koordinatorzustände im gewählten Installationsbereich
automatisch von JSON nach Markdown mit den bestehenden Sicherungen und Rollback.
Eine zusätzliche Bestätigung entfällt. `plex status` zeigt das Speicherformat;
konfliktbehaftete oder ungültige Dateien bleiben mit einer Warnung erhalten.

Der Plan zeigt die Dateinamen der Prüfpunkte, den Sicherungsort und die lokale Git-Ignore-Datei. Ändern sich die Migrationsdaten nach der Vorschau, starten Sie das Setup erneut.

## Deinstallation

Ältere Voreinstellungen dürfen nur die für die jeweilige Rolle mitgelieferten Skills auswählen. Beim Entfernen prüft Plex Rollendateien und Anweisungsblöcke anhand der installierten Vorlagen. Prüfen Sie bei Abweichungen vor der Aktualisierung die Dateien und die installierte Version.

**Projektteam** · im Projektverzeichnis ausführen:

```sh
plex uninstall --dry-run
plex uninstall
```

Entfernt werden unveränderte verwaltete Rollen, der Plex-Anweisungsblock und eigene Skill-Links und Dev-Overrides. Projektanweisungen außerhalb des Blocks bleiben bestehen. Geänderte verwaltete Dateien stoppen die Entfernung zur Prüfung.

**Benutzerweites Team** · den Client der globalen Rollen wählen:

```sh
plex uninstall --scope user --client codex
```

**Gemeinsames Plugin** · erst entfernen, wenn andere Projekte es nicht mehr benötigen. Den Befehl für den eigenen Client ausführen:

| Client | Befehl |
|---|---|
| Codex | `codex plugin remove plex@plex` |
| Claude Code | `claude plugin uninstall plex@plex --scope user` |
| Antigravity | `agy plugin uninstall plex` |

In Codex ist die Entfernung auch über den Browser `/plugins` möglich. Siehe [OpenAI-Pluginanleitung](https://learn.chatgpt.com/docs/plugins#remove-a-plugin) und [Claude-Code-Befehlsreferenz](https://code.claude.com/docs/en/plugins/cli-reference#plugin-uninstall).

Teamentfernung behält Einstellungen/Backups unter `.plex`, BMad-Abhängigkeiten/Runtime, den optionalen Startbefehl und die Quellkopie. Pluginentfernung ist ein eigener Clientvorgang und entfernt keine Teams anderer Projekte. Die gemeinsame Quellkopie behalten, solange Projekte oder Dev-Links sie nutzen.

## Optionsreferenz

Ausgelassene Einstellungen behalten ihre Werte. Jeder angewendete Preset speichert `interaction`. Profile, Overrides und Pfade: [Konfiguration](configuration.md).

### Clients und Bereich

| Option | Zweck |
|---|---|
| `--project PATH` | Vorhandenes Projektverzeichnis. |
| `--client CLIENT` | codex, claude oder antigravity; für mehrere Clients wiederholen. |
| `--host CLIENT` | Kompatibilitätsalias eines Clients; erlaubt Anbieterprofile. |
| `--scope project / user` | Bereich für Rollen/Anweisungen; Standard project. Normale Plugins sind benutzerweit. |
| `--instructions / --no-instructions` | Plex-Anweisungsblock verwalten oder überspringen. |

### Team und Modelle

| Option | Zweck |
|---|---|
| `--team pnet / bmad` | Rollensatz; bei Neuinstallation pnet. |
| `--model-profile PROFILE` | inherit, basic, plus, pro, pro-plus, ultra oder ultra-plus. |
| `--interaction MODE` | interactive, balanced (Standard) oder auto. |
| `--max-agents N` | Positive Grenze unerledigter Plex-Aufträge; native Codex-Threadkapazität wird separat angezeigt. |

### Ausführung und Ausgabe

| Option | Zweck |
|---|---|
| `--dev / --no-dev` | Lokale Skills verknüpfen oder Dev verlassen; nur Codex/project. |
| `--archive-other-agents` | Codex: andere geeignete Agenten im gewählten Bereich ausdrücklich ins Backup verschieben. |
| `--allow-claude-read` | Lesezugriff auf Plex-Skills und Teams erlauben. Keine Bash-Freigaben. |
| `--roles-only` | Plex-Plugin überspringen; explizite BMad-Optionen gelten weiter. |
| `--command / --no-command` | ~/.local/bin/plex erstellen (Standard) oder überspringen; Dev erstellt keinen Befehl. |
| `--install-command` | Nur den Befehl installieren; fremde Befehle bleiben erhalten, nicht mit --dev kombinierbar. |
| `--dry-run` | Vorschau ohne Schreiben; nicht mit --install-command kombinierbar. |
| `--yes` | Ohne Rückfragen anwenden; Client und Projektpfad erforderlich (Pfad bei --scope user optional). |
| `--json` | JSON für status oder uninstall einschließlich Vorschau. |
| `-h / --help` | Gruppierte Hilfe und Beispiele zeigen. |

### BMad

| Option | Zweck |
|---|---|
| `--install-bmad` | Gemeinsame Abhängigkeiten und Projektinitialisierung zulassen. |
| `--init-bmad` | Runtime mit installiertem offiziellem Setup initialisieren. |
| `--bmad-skill PATH` | Expliziter Pfad zum installierten BMad-Setup-Skill. |

### Quelle — update / GitHub-Bootstrap

| Option | Zweck |
|---|---|
| `--source-commit SHA` | Für unbeaufsichtigte Installationen und Updates den vollständigen GitHub-Commit angeben. Vorher mit `plex update --dry-run` prüfen. Im Dialog den Commit vor dem Download bestätigen. `--yes` gilt nur für die Konfiguration. |
| `--release TAG` | Veröffentlichten Tag verwenden, z. B. v0.5.11. |
| `--development` | main verwenden; aktiviert nicht --dev. |
| `--checkout PATH` | Nur GitHub-Bootstrap; Standard ~/.local/share/plex-ai. |

Der Bootstrap speichert den gemeinsamen Checkout in `~/.local/share/plex-ai`; verfügbar halten. Bootstrap/update mit `--dry-run` prüft nur die Quellauswahl; weitere Setup-Optionen werden weitergereicht.

## Dateischutz und Fehlerbehebung

- Unveränderte, per Receipt verwaltete Codex-Routingwerte werden ebenfalls entfernt; bereits vor Setup vorhandene passende Werte bleiben persönlich.
- Entfernen gilt standardmäßig für das Projekt. Mit `--client codex` begrenzen, mit `--scope user` Benutzerrollen wählen; `--yes` bestätigt ohne Rückfragen.
- Nur unveränderte eigene Rollen, Anweisungsblöcke und Skill-Links und Dev-Overrides werden entfernt. Gemeinsame Plugins, Quellen, Einstellungen und Backups bleiben; geänderte eigene Dateien oder unbekannte Formate stoppen Änderungen.
- Quellupdates lehnen veränderte, fremde oder verlinkte Checkouts ab. Plugin-Änderungen und abgeschlossene Client-Installationen sind vom Rollen-Rollback getrennt.
- `status` prüft zuerst Projekt-, sonst Benutzerkonfiguration. Es prüft Konfiguration/Plugin-Erkennung, nicht tatsächliches Modellrouting.

| Wenn… | Verwenden |
|---|---|
| plex nicht im PATH liegt | ~/.local/bin/plex oder ./setup.sh aus dem Checkout. |
| Der Befehl zu einem anderen Checkout gehört | Den ausgegebenen setup.sh-Pfad; fremde Befehle bleiben erhalten. |
| Skills oder verwaltete Dateien kollidieren | Die gemeldete Datei prüfen; Setup überschreibt sie nicht. |
| Ein vorhandener Plugin-Override --dev blockiert | enabled manuell auf false setzen; vorhandene Overrides bleiben beim Verlassen erhalten. |

## Ausgabe

Farben gelten nur im Terminal. `NO_COLOR=1` oder `TERM=dumb` wählt schlichte Ausgabe und nummerierte Menüs; Umleitungen bleiben schlicht. `--json` hält stdout frei von Formatierung und Fortschrittsmeldungen.
