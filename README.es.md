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
| ✅ Compatibles | Codex Desktop · OpenCode · DeepSeek Harness (DSH) · Antigravity Desktop · Trae CLI · Qoder CLI |
| Candidatos (aún sin soporte) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**¡Aceptamos PR!** Puedes empezar con una lista de sesiones de solo lectura. También aceptamos otras integraciones.

[Guía de integración](CONTRIBUTING.md) · [Plantilla de PR](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Añade Python 3.10 o posterior al PATH. Instala Agent Tree desde Complementos, revisa los permisos del proceso y abre el icono del árbol.

```sh
orca plugin install yekz/orca-agent-tree@v1.3.0
```

## Detalles de ejecución

Pulsa el contador del equipo para ver los agentes finalizados, la barra para las tareas y la sesión para las llamadas a herramientas. El esfuerzo y el contexto aparecen tras el modelo si están disponibles.

En los ajustes junto a Actualizar, elige si quieres ver la rama de Git, los turnos y pasos y la velocidad de salida (tok/s) en la misma fila que la sesión.

![Sesiones](media/overview.png)
![Árbol de tareas](media/tasks.png)
![Detalles de ejecución](media/details.png)

> Lee datos locales cada cuatro segundos sin subirlos. Revisa los fragmentos de conversación antes de compartir pantalla.

## Plugin complementario de DSH (opcional)

El proyecto independiente `dsh-agent-tree` permite que la pequeña flecha de una fila de sesión DSH abra exactamente esa sesión; sin él, las sesiones, objetivos, equipos y árboles de tareas de DSH siguen funcionando. El paquete aún no se publica en npm ni en una tienda de plugins, y el repositorio público no incluye rutas privadas de ninguna máquina. Los pasos siguientes se comprobaron con DSH 0.3.0.

```sh
# DSH 0.3.0 local directory; use --profile desktop for the desktop profile
dsh plugin --profile web add link:<local dsh-agent-tree folder> -w
# or after npm pack in the local project, install the .tgz without link:
dsh plugin --profile web add <local dsh-agent-tree-0.1.0.tgz> -w
```

1. **Activar**: un paquete recién instalado queda seleccionado por defecto. Comprueba que `dsh-agent-tree` está activado en Plugins de DSH y elige Activar ahora si hace falta.
2. **Recargar**: con HMR activado el cambio se aplica solo; si no, reinicia DSH (vuelve a abrir la app de escritorio).
3. **Confirmar en línea**: actualiza Agent Tree y abre los ajustes; la sección del plugin complementario debe mostrar En línea y la versión.
4. **Probar la flecha**: expande DSH, pasa el cursor por una fila de sesión y haz clic en la flecha de la derecha; DSH debe cambiar a esa sesión.

Estados: `ready` en línea (`status.json` protocolo v1, `ready` verdadero y actualizado en 6 segundos), `offline`, `missing` no instalado e `incompatible`. Si falla, el panel muestra un aviso y pasos de recuperación para DSH; el complemento solo navega a sesiones existentes y nunca desarchiva ni crea sesiones. Desactívalo en Plugins de DSH o ejecuta `dsh plugin --profile web remove dsh-agent-tree -w`; el monitoreo básico no se detiene.

El transporte es solo IPC por archivos locales en `$DSH_HOME/dsh-agent-tree` (por defecto `~/.dsh/dsh-agent-tree`): sin puerto de escucha, sin claves y sin texto de chat. `request.json` v1 solo lleva un nonce aleatorio de 32 caracteres, marca de tiempo Unix en milisegundos, el ID de sesión original y el ID del padre. El servidor procesa únicamente solicitudes válidas recientes (8 segundos), rechaza repeticiones, prioriza la más nueva y reemplaza el JSON UTF-8 de forma atómica mediante archivos temporales.

[Añadir un motor → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
