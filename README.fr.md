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
| ✅ Pris en charge | Codex Desktop · OpenCode · DeepSeek Harness (DSH) · Antigravity Desktop · Trae CLI · Qoder CLI |
| Candidats (non pris en charge) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**Les PR sont les bienvenues !** Commencez par une liste de sessions en lecture seule. Les autres intégrations sont aussi les bienvenues.

[Guide d’intégration](CONTRIBUTING.md) · [Modèle de PR](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Ajoutez Python 3.10 ou plus récent au PATH. Installez Agent Tree depuis les extensions, vérifiez les droits du processus et ouvrez l’icône en arbre.

```sh
orca plugin install yekz/orca-agent-tree@v1.3.0
```

## Détails d’exécution

Cliquez sur l’effectif pour voir les agents ayant terminé, sur la barre pour les tâches et sur la session pour les appels d’outils. L’effort et le contexte suivent le modèle si disponibles.

Dans les réglages à côté du bouton d’actualisation, choisissez les informations à afficher sur la ligne de la session (branche Git, tours et étapes, débit en tok/s).

![Sessions](media/overview.png)
![Arbre des tâches](media/tasks.png)
![Détails d’exécution](media/details.png)

> Lecture locale toutes les quatre secondes, sans envoi de données. Vérifiez les extraits de conversation avant tout partage d’écran.

## Plugin compagnon DSH (facultatif)

Le projet distinct `dsh-agent-tree` permet à la petite flèche d’une ligne de session DSH d’ouvrir exactement cette session ; sans lui, sessions, objectifs, équipes et arborescences DSH restent disponibles. Le paquet n’est pas encore publié sur npm ni sur une place de plugins, et le dépôt public ne contient aucun chemin privé de machine. Les étapes ci-dessous ont été vérifiées avec DSH 0.3.0.

```sh
# DSH 0.3.0 local directory; use --profile desktop for the desktop profile
dsh plugin --profile web add link:<local dsh-agent-tree folder> -w
# or after npm pack in the local project, install the .tgz without link:
dsh plugin --profile web add <local dsh-agent-tree-0.1.0.tgz> -w
```

1. **Activer** : un paquet nouvellement installé est sélectionné par défaut. Vérifiez que `dsh-agent-tree` est activé dans Plugins et choisissez Activer maintenant si besoin.
2. **Recharger** : avec HMR, la modification s’applique automatiquement ; sinon redémarrez DSH (rouvrez l’application bureau).
3. **Confirmer en ligne** : actualisez Agent Tree et ouvrez les paramètres ; la section du plugin compagnon doit afficher En ligne et la version.
4. **Tester la flèche** : développez DSH, survolez une ligne de session et cliquez sur la flèche à droite ; DSH doit basculer sur cette session.

États : `ready` en ligne (`status.json` protocole v1, `ready` vrai et actualisé en moins de 6 secondes), `offline`, `missing` non installé, `incompatible`. En cas d’échec, un message et des étapes de récupération spécifiques à DSH s’affichent. Le compagnon navigue seulement vers une session existante et n’annule jamais l’archivage ni n’en crée. Désactivez-le dans Plugins ou exécutez `dsh plugin --profile web remove dsh-agent-tree -w` ; la surveillance de base n’est pas affectée.

Le transport se limite à l’IPC par fichiers locaux sous `$DSH_HOME/dsh-agent-tree` (par défaut `~/.dsh/dsh-agent-tree`) : aucun port d’écoute, aucune clé, aucun texte de conversation. `request.json` v1 ne contient qu’un nonce aléatoire de 32 caractères, un horodatage Unix en millisecondes, l’ID de session brut et l’ID parent. Le serveur ne traite que les requêtes valides récentes (8 secondes), refuse les rejeux, privilégie la plus récente et remplace atomiquement le JSON UTF-8 via des fichiers temporaires.

[Ajouter un moteur → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
