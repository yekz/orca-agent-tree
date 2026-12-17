# Agent Tree · Sessões / Equipe / Árvore de tarefas

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Acompanhe sessões locais de IA, subagentes e tarefas por projeto na barra lateral do Orca.

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## Integrações de harness

| Estado | Harness |
| --- | --- |
| Host local | Orca |
| ✅ Compatíveis | Codex Desktop · OpenCode · DeepSeek Harness (DSH) |
| Candidatos (ainda sem suporte) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PRs são bem-vindos!** Comece com uma lista de sessões somente para leitura. Outras integrações também são bem-vindas.

[Guia de integração](CONTRIBUTING.md) · [Modelo de PR](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Adicione Python 3.10 ou superior ao PATH. Instale Agent Tree nos plugins, confira as permissões do processo e abra o ícone da árvore.

```sh
orca plugin install yekz/orca-agent-tree@v1.2.2
```

## Detalhes da execução

Clique no contador da equipe para ver os agentes concluídos, na barra para ver tarefas e na sessão para ver chamadas de ferramentas. O esforço e o contexto aparecem após o modelo quando disponíveis.

Nas configurações ao lado de Atualizar, escolha se deseja exibir o ramo Git, os turnos e as etapas e a velocidade de saída (tok/s) na linha da sessão.

![Sessões](media/overview.png)
![Árvore de tarefas](media/tasks.png)
![Detalhes da execução](media/details.png)

> Lê dados locais a cada quatro segundos sem enviá-los. Confira os trechos de conversa antes de compartilhar a tela.

[Adicionar um mecanismo → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
