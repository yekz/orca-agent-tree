# Agent Tree · Sesiones / Equipo / Árbol de tareas

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Consulta sesiones locales de IA, subagentes y tareas por proyecto en la barra lateral de Orca.

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## Integraciones de harness

| Estado | Harness |
| --- | --- |
| Host local | Orca |
| ✅ Compatibles | Codex Desktop · OpenCode · DeepSeek Harness (DSH) |
| Candidatos (aún sin soporte) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**¡Aceptamos PR!** Puedes empezar con una lista de sesiones de solo lectura. También aceptamos otras integraciones.

[Guía de integración](CONTRIBUTING.md) · [Plantilla de PR](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Añade Python 3.10 o posterior al PATH. Instala Agent Tree desde Complementos, revisa los permisos del proceso y abre el icono del árbol.

```sh
orca plugin install yekz/orca-agent-tree@v1.0.6
```

## Detalles de ejecución

Pulsa el contador del equipo para ver los agentes finalizados, la barra para las tareas y la sesión para las llamadas a herramientas. El esfuerzo y el contexto aparecen tras el modelo si están disponibles.

En los ajustes junto a Actualizar, elige si quieres ver la rama de Git, los turnos y pasos y la velocidad de salida (tok/s) en la misma fila que la sesión.

![Sesiones](media/overview.png)
![Árbol de tareas](media/tasks.png)
![Detalles de ejecución](media/details.png)

> Lee datos locales cada cuatro segundos sin subirlos. Revisa los fragmentos de conversación antes de compartir pantalla.

[Añadir un motor → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
