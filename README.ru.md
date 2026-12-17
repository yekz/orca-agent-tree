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
| ✅ Поддерживаются | Codex Desktop · OpenCode · DeepSeek Harness (DSH) · Antigravity Desktop · Trae CLI · Qoder CLI |
| Кандидаты (пока без поддержки) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**Приветствуем PR!** Начните со списка сеансов только для чтения. Можно добавить и другие системы.

[Руководство](CONTRIBUTING.md) · [Шаблон PR](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Добавьте Python 3.10 или новее в PATH. Установите Agent Tree в разделе плагинов, проверьте права процесса и откройте значок дерева.

```sh
orca plugin install yekz/orca-agent-tree@v1.3.0
```

## Подробности выполнения

Счётчик команды покажет завершивших работу агентов, полоса прогресса — задачи, а сеанс — вызовы инструментов. После модели указаны глубина рассуждений и расход контекста, если они известны.

В настройках рядом с кнопкой обновления выберите, показывать ли в строке сеанса ветку Git, число ходов и шагов и скорость вывода (tok/s).

![Сеансы](media/overview.png)
![Дерево задач](media/tasks.png)
![Подробности выполнения](media/details.png)

> Локальные данные читаются каждые четыре секунды без отправки. Перед показом экрана проверьте фрагменты переписки.

## Дополнительный плагин DSH (необязательно)

Отдельный проект `dsh-agent-tree` позволяет маленькой стрелке в строке сессии DSH открывать именно эту сессию; без него сессии, цели, команды и деревья задач DSH продолжают работать. Пакет ещё не опубликован в npm или магазине плагинов, а публичный репозиторий не содержит личных путей машины. Шаги ниже проверены на DSH 0.3.0.

```sh
# DSH 0.3.0 local directory; use --profile desktop for the desktop profile
dsh plugin --profile web add link:<local dsh-agent-tree folder> -w
# or after npm pack in the local project, install the .tgz without link:
dsh plugin --profile web add <local dsh-agent-tree-0.1.0.tgz> -w
```

1. **Включить**: только что установленный пакет выбран по умолчанию. Проверьте, что `dsh-agent-tree` включён в разделе «Плагины» DSH, при необходимости нажмите «Включить сейчас».
2. **Перезагрузить**: при включённом HMR изменение применяется автоматически; иначе перезапустите DSH (заново откройте настольное приложение).
3. **Проверить онлайн**: обновите Agent Tree и откройте настройки; раздел дополнительного плагина должен показать «Онлайн» и версию.
4. **Проверить стрелку**: раскройте DSH, наведите курсор на строку сессии и нажмите стрелку справа; DSH должен переключиться на эту сессию.

Состояния: `ready` онлайн (`status.json` протокол v1, `ready` истинно и обновлён менее 6 секунд назад), `offline`, `missing` не установлен, `incompatible`. При ошибке показываются подсказка и шаги восстановления для DSH; плагин только переходит к существующей сессии и никогда не разархивирует и не создаёт её. Отключите его в «Плагинах» DSH или выполните `dsh plugin --profile web remove dsh-agent-tree -w`; базовый мониторинг не пострадает.

Связь идёт только через локальный файловый IPC в `$DSH_HOME/dsh-agent-tree` (по умолчанию `~/.dsh/dsh-agent-tree`): без прослушиваемого порта, ключей и текста чатов. `request.json` v1 содержит лишь 32-символьный случайный nonce, время Unix в миллисекундах, исходный ID сессии и ID родителя. Сервер обрабатывает только свежие корректные запросы (8 секунд), отклоняет повторы, предпочитает самый новый и атомарно заменяет UTF-8 JSON через временные файлы.

[Подключить новую систему → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
