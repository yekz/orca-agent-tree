# Agent Tree · Sessions / Team / Task tree

**Command an army of agents from a single pane.**

*运筹方寸间，掌控千军势。*

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Track local AI sessions, subagents and task trees by project in the Orca sidebar.

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## Harness integrations

| Status | Harness |
| --- | --- |
| Local host | Orca |
| ✅ Supported | Codex Desktop · OpenCode · DeepSeek Harness (DSH) |
| Candidates (not yet supported) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PRs welcome!** Start with a read-only session list. Adapters for other harnesses are welcome too.

[Adapter guide](CONTRIBUTING.md) · [PR template](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Install Agent Tree from Plugins, review the trusted worker access and open the tree icon. Put Python 3.10 or newer on PATH.

### Data coverage

- Orca shows recent chat turns grouped into sessions, plus the last saved active chat. Codex thread metadata can enrich these sessions.
- Codex Desktop reads local threads, spawn relationships and rollout logs. OpenCode reads its v2 session database and matches unambiguous Orca launches.
- DeepSeek Harness (DSH) adds goals, team assignments and task trees when present. Local dsh-connect-credits data is optional.
- DSH reports native steps and decoding statistics. OpenCode counts assistant replies and derives speed from output tokens and streaming time. Orca and Codex omit speed when decoding time is unavailable. The branch label prefers the current worktree HEAD and falls back to Codex thread metadata.
- Missing fields stay hidden. Private storage formats may change. A running session with no activity for five minutes is marked unknown. Windows is tested locally. macOS and Linux paths are best effort.

If the directory has not indexed the tag yet, use the Git install command below. Review the requested access before approving. The worker needs a trusted Python executable on the Orca host. Restart Orca after changing PATH.

```sh
orca plugin install yekz/orca-agent-tree@v1.0.1
```

## Execution details

Click the team count to reveal completed agents, the progress bar for tasks or a session for tool calls. Reasoning effort and context usage appear after the model when recorded.

Use the settings button beside Refresh to choose which fields appear on each row. The Git branch, turns and steps, and output speed (tok/s) share one line with the session name. Narrow panels hide counts first, then speed, then the branch.

![Sessions](media/overview.png)
![Task tree](media/tasks.png)
![Execution details](media/details.png)

> Reads local records every four seconds without uploading data. Check for conversation excerpts before sharing your screen.

[Add a harness → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
