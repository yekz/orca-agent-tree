# Agent Tree · Sessions / Équipe / Arbre des tâches

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Suivez les sessions IA locales, les sous-agents et les tâches par projet dans la barre latérale d’Orca.

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## Intégrations de harness

| État | Harness |
| --- | --- |
| Hôte local | Orca |
| ✅ Pris en charge | Codex Desktop · OpenCode · DeepSeek Harness (DSH) |
| Candidats (non pris en charge) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**Les PR sont les bienvenues !** Commencez par une liste de sessions en lecture seule. Les autres intégrations sont aussi les bienvenues.

[Guide d’intégration](CONTRIBUTING.md) · [Modèle de PR](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Ajoutez Python 3.10 ou plus récent au PATH. Installez Agent Tree depuis les extensions, vérifiez les droits du processus et ouvrez l’icône en arbre.

```sh
orca plugin install yekz/orca-agent-tree@v1.0.1
```

## Détails d’exécution

Cliquez sur l’effectif pour voir les agents ayant terminé, sur la barre pour les tâches et sur la session pour les appels d’outils. L’effort et le contexte suivent le modèle si disponibles.

Dans les réglages à côté du bouton d’actualisation, choisissez les informations à afficher sur la ligne de la session (branche Git, tours et étapes, débit en tok/s).

![Sessions](media/overview.png)
![Arbre des tâches](media/tasks.png)
![Détails d’exécution](media/details.png)

> Lecture locale toutes les quatre secondes, sans envoi de données. Vérifiez les extraits de conversation avant tout partage d’écran.

[Ajouter un moteur → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
