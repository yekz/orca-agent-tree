# Agent Tree · Sitzungen / Team / Aufgabenbaum

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Lokale KI-Sitzungen, Unteragenten und Aufgabenbäume nach Projekt in der Orca-Seitenleiste verfolgen.

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**
Orca · Codex Desktop · OpenCode · DeepSeek Harness (DSH)

![Agent Tree](media/cover.png)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Python ab 3.10 zum PATH hinzufügen. Agent Tree unter Plugins installieren, die Worker-Rechte prüfen und das Baumsymbol öffnen.

```sh
orca plugin install yekz/orca-agent-tree@v1.0.1
```

## Ausführungsdetails

Die Teamzahl zeigt erledigte Agenten, der Fortschrittsbalken die Aufgaben und die Sitzung die Werkzeugaufrufe. Denkaufwand und Kontextnutzung stehen, falls vorhanden, hinter dem Modell.

Über die Einstellungen neben „Aktualisieren“ lassen sich Git-Branch, Runden und Schritte sowie Ausgaberate (tok/s) in der Sitzungszeile einblenden.

![Sitzungen](media/overview.png)
![Aufgabenbaum](media/tasks.png)
![Ausführungsdetails](media/details.png)

> Alle vier Sekunden werden lokale Daten ohne Upload gelesen. Vor der Bildschirmfreigabe Gesprächsausschnitte prüfen.

[Neues System anbinden → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
