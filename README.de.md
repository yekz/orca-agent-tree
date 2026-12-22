# Agent Tree · Sitzungen / Team / Aufgabenbaum

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Lokale KI-Sitzungen, Unteragenten und Aufgabenbäume nach Projekt in der Orca-Seitenleiste verfolgen.

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## Harness-Integrationen

| Status | Harness |
| --- | --- |
| Lokaler Host | Orca |
| ✅ Unterstützt | Codex Desktop · OpenCode · DeepSeek Harness (DSH) · Antigravity Desktop · Trae CLI · Qoder CLI |
| Kandidaten (noch nicht unterstützt) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PRs willkommen!** Eine schreibgeschützte Sitzungsliste genügt für den Einstieg. Weitere Integrationen sind willkommen.

[Anleitung](CONTRIBUTING.md) · [PR-Vorlage](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Python ab 3.10 zum PATH hinzufügen. Agent Tree unter Plugins installieren, die Worker-Rechte prüfen und das Baumsymbol öffnen.

```sh
orca plugin install yekz/orca-agent-tree@v1.3.4
```

## Ausführungsdetails

Die Teamzahl zeigt erledigte Agenten, der Fortschrittsbalken die Aufgaben und die Sitzung die Werkzeugaufrufe. Denkaufwand und Kontextnutzung stehen, falls vorhanden, hinter dem Modell.

Über die Einstellungen neben „Aktualisieren“ lassen sich Git-Branch, Runden und Schritte sowie Ausgaberate (tok/s) in der Sitzungszeile einblenden.

![Sitzungen](media/overview.png)
![Aufgabenbaum](media/tasks.png)
![Ausführungsdetails](media/details.png)

> Alle vier Sekunden werden lokale Daten ohne Upload gelesen. Vor der Bildschirmfreigabe Gesprächsausschnitte prüfen.

## DSH-Begleit-Plugin (optional)

Das eigenständige Projekt `dsh-agent-tree` ermöglicht dem kleinen Pfeil einer DSH-Sitzungszeile, genau diese Sitzung zu öffnen; ohne es funktionieren DSH-Sitzungen, Ziele, Teams und Aufgabenbäume weiter. Das Paket ist noch nicht bei npm oder in einem Plugin-Marktplatz veröffentlicht, und das öffentliche Repository enthält keine privaten Rechnerpfade. Die Schritte unten wurden mit DSH 0.3.0 geprüft.

```sh
# DSH 0.3.0 local directory; use --profile desktop for the desktop profile
dsh plugin --profile web add link:<local dsh-agent-tree folder> -w
# or after npm pack in the local project, install the .tgz without link:
dsh plugin --profile web add <local dsh-agent-tree-0.1.0.tgz> -w
```

1. **Aktivieren**: Ein neu installiertes Bundle ist standardmäßig ausgewählt. Prüfen Sie in DSH unter Plugins, ob `dsh-agent-tree` eingeschaltet ist, und wählen Sie bei Bedarf Jetzt aktivieren.
2. **Neu laden**: Mit HMR wird die Änderung automatisch wirksam; sonst DSH neu starten (Desktop-App erneut öffnen).
3. **Online bestätigen**: Agent Tree aktualisieren und die Einstellungen öffnen; der Abschnitt des Begleit-Plugins sollte Online und die Version zeigen.
4. **Pfeil testen**: DSH aufklappen, mit der Maus über eine Sitzungszeile fahren und rechts den Pfeil anklicken; DSH sollte zu dieser Sitzung wechseln.

Zustände: `ready` online (`status.json` Protokoll v1, `ready` wahr und in 6 Sekunden aktualisiert), `offline`, `missing` nicht installiert, `incompatible`. Bei Fehlern erscheinen ein DSH-Hinweis und Wiederherstellungsschritte; das Plugin navigiert nur zu bestehenden Sitzungen und archiviert weder aus noch erstellt es Sitzungen. Deaktivieren in DSH Plugins oder `dsh plugin --profile web remove dsh-agent-tree -w` beendet die grundlegende Überwachung nicht.

Die Übertragung nutzt nur lokale Datei-IPC unter `$DSH_HOME/dsh-agent-tree` (standardmäßig `~/.dsh/dsh-agent-tree`): kein Listening-Port, keine Schlüssel, kein Chattext. `request.json` v1 enthält nur eine 32-stellige Zufalls-Nonce, einen Unix-Zeitstempel in Millisekunden, die rohe Sitzungs-ID und die Eltern-ID. Der Server verarbeitet nur frische gültige Anfragen innerhalb von 8 Sekunden, lehnt Replays ab, bevorzugt die neueste und ersetzt UTF-8-JSON atomar über temporäre Dateien.

[Neues System anbinden → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
