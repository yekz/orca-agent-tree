# Agent Tree · Сеансы / Команда / Дерево задач

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Следите за локальными сеансами ИИ, субагентами и деревьями задач по проектам на боковой панели Orca.

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**
Orca · Codex Desktop · OpenCode · DeepSeek Harness (DSH)

![Agent Tree](media/cover.png)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Добавьте Python 3.10 или новее в PATH. Установите Agent Tree в разделе плагинов, проверьте права процесса и откройте значок дерева.

```sh
orca plugin install yekz/orca-agent-tree@v1.0.1
```

## Подробности выполнения

Счётчик команды покажет завершивших работу агентов, полоса прогресса — задачи, а сеанс — вызовы инструментов. После модели указаны глубина рассуждений и расход контекста, если они известны.

В настройках рядом с кнопкой обновления выберите, показывать ли в строке сеанса ветку Git, число ходов и шагов и скорость вывода (tok/s).

![Сеансы](media/overview.png)
![Дерево задач](media/tasks.png)
![Подробности выполнения](media/details.png)

> Локальные данные читаются каждые четыре секунды без отправки. Перед показом экрана проверьте фрагменты переписки.

[Подключить новую систему → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
