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
| ✅ Compatíveis | Codex Desktop · OpenCode · DeepSeek Harness (DSH) · Antigravity Desktop · Trae CLI · Qoder CLI |
| Candidatos (ainda sem suporte) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PRs são bem-vindos!** Comece com uma lista de sessões somente para leitura. Outras integrações também são bem-vindas.

[Guia de integração](CONTRIBUTING.md) · [Modelo de PR](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Adicione Python 3.10 ou superior ao PATH. Instale Agent Tree nos plugins, confira as permissões do processo e abra o ícone da árvore.

```sh
orca plugin install yekz/orca-agent-tree@v1.3.5
```

## Detalhes da execução

Clique no contador da equipe para ver os agentes concluídos, na barra para ver tarefas e na sessão para ver chamadas de ferramentas. O esforço e o contexto aparecem após o modelo quando disponíveis.

Nas configurações ao lado de Atualizar, escolha se deseja exibir o ramo Git, os turnos e as etapas e a velocidade de saída (tok/s) na linha da sessão.

![Sessões](media/overview.png)
![Árvore de tarefas](media/tasks.png)
![Detalhes da execução](media/details.png)

> Lê dados locais a cada quatro segundos sem enviá-los. Confira os trechos de conversa antes de compartilhar a tela.

## Plugin complementar do DSH (opcional)

O projeto separado `dsh-agent-tree` permite que a pequena seta de uma linha de sessão do DSH abra exatamente essa sessão; sem ele, sessões, metas, equipes e árvores de tarefas do DSH continuam funcionando. O pacote ainda não foi publicado no npm nem em uma loja de plugins, e o repositório público não inclui caminhos privados de máquina. Os passos abaixo foram verificados no DSH 0.3.0.

```sh
# DSH 0.3.0 local directory; use --profile desktop for the desktop profile
dsh plugin --profile web add link:<local dsh-agent-tree folder> -w
# or after npm pack in the local project, install the .tgz without link:
dsh plugin --profile web add <local dsh-agent-tree-0.1.0.tgz> -w
```

1. **Ativar**: um pacote recém-instalado é selecionado por padrão. Confirme que `dsh-agent-tree` está ligado em Plugins do DSH e escolha Ativar agora se necessário.
2. **Recarregar**: com HMR ativado a mudança é aplicada automaticamente; caso contrário, reinicie o DSH (reabra o app desktop).
3. **Confirmar online**: atualize o Agent Tree e abra as configurações; a seção do plugin complementar deve mostrar Online e a versão.
4. **Testar a seta**: expanda o DSH, passe o mouse por uma linha de sessão e clique na seta à direita; o DSH deve mudar para essa sessão.

Estados: `ready` online (`status.json` protocolo v1, `ready` verdadeiro e atualizado em 6 segundos), `offline`, `missing` não instalado e `incompatible`. Falhas mostram um aviso e passos de recuperação específicos do DSH; o complemento apenas navega para sessões existentes e nunca desarquiva nem cria sessões. Desative em Plugins do DSH ou execute `dsh plugin --profile web remove dsh-agent-tree -w`; o monitoramento básico não é afetado.

O transporte é apenas IPC por arquivos locais em `$DSH_HOME/dsh-agent-tree` (padrão `~/.dsh/dsh-agent-tree`): sem porta de escuta, sem chaves e sem texto de chat. O `request.json` v1 carrega apenas um nonce aleatório de 32 caracteres, horário Unix em milissegundos, o ID de sessão original e o ID pai. O servidor processa apenas solicitações válidas recentes (8 segundos), rejeita repetições, prioriza a mais nova e substitui o JSON UTF-8 atomicamente via arquivos temporários.

[Adicionar um mecanismo → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
