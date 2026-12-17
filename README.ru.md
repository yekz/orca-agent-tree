# Agent Tree · Сеансы / Команда / Дерево задач

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Следите за локальными сеансами ИИ, субагентами и деревьями задач по проектам на боковой панели Orca.

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## Интеграции

| Статус | Harness |
| --- | --- |
| Локальный хост | Orca |
| ✅ Поддерживаются | Codex Desktop · OpenCode · DeepSeek Harness (DSH) |
| Кандидаты (пока без поддержки) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**Приветствуем PR!** Начните со списка сеансов только для чтения. Можно добавить и другие системы.

[Руководство](CONTRIBUTING.md) · [Шаблон PR](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Добавьте Python 3.10 или новее в PATH. Установите Agent Tree в разделе плагинов, проверьте права процесса и откройте значок дерева.

```sh
orca plugin install yekz/orca-agent-tree@v1.2.0
```

## Подробности выполнения

Счётчик команды покажет завершивших работу агентов, полоса прогресса — задачи, а сеанс — вызовы инструментов. После модели указаны глубина рассуждений и расход контекста, если они известны.

В настройках рядом с кнопкой обновления выберите, показывать ли в строке сеанса ветку Git, число ходов и шагов и скорость вывода (tok/s).

![Сеансы](media/overview.png)
![Дерево задач](media/tasks.png)
![Подробности выполнения](media/details.png)

> Локальные данные читаются каждые четыре секунды без отправки. Перед показом экрана проверьте фрагменты переписки.

[Подключить новую систему → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
