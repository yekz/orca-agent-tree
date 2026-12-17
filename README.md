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

On upgrade, review the new grants. Agent Tree uses `workspace:read` and `agent:read` to list workspaces and terminal agents. It uses `workspace:write` to switch workspaces or focus an existing terminal. It neither reads terminal screens nor sends commands.

Running sessions show elapsed turn time at the right edge. While a turn runs, the panel shares available space among recent Markdown messages from that turn. New text fades in character by character unless reduced motion is enabled. The highlighted row follows Orca’s active chat. Opening execution details leaves that highlight in place. OpenCode issues follow native read status when available. Other issues can be marked as read individually.

### Data coverage

- Orca groups open chats with recorded turns by dispatch parent. Click to focus a chat on Windows. Shift-click for details. The current chat stays pinned.
- Codex Desktop reads local threads, spawn relationships and rollout logs. OpenCode reads its v2 session database and matches unambiguous Orca launches.
- DeepSeek Harness (DSH) adds goals, team assignments and task trees when present. Local dsh-connect-credits data is optional.
- DSH reports native steps and decoding statistics. OpenCode counts assistant replies and derives speed from output tokens and streaming time. Orca and Codex omit speed when decoding time is unavailable. The branch label prefers the current worktree HEAD and falls back to Codex thread metadata.
- Missing fields stay hidden. Private storage formats may change. A running session with no activity for five minutes is marked unknown. Windows is tested locally. macOS and Linux paths are best effort.

If the directory has not indexed the tag yet, use the Git install command below. Review the requested access before approving. The worker needs a trusted Python executable on the Orca host. Restart Orca after changing PATH.

```sh
orca plugin install yekz/orca-agent-tree@v1.2.2
```

## Execution details

Click the team count to reveal completed agents, the progress bar for tasks or Shift-click a session for tool calls. Reasoning effort and context usage appear after the model when recorded.

Use the settings button beside Refresh to choose which fields appear on each row. The Git branch, turns and steps, and output speed (tok/s) share one line with the session name. Narrow panels hide counts first, then speed, then the branch.

![Sessions](media/overview.png)
![Task tree](media/tasks.png)
![Execution details](media/details.png)

> Paired devices are monitored by default. Turn off individual devices in settings. Agent Tree reads titles, status and the latest reply via the Orca CLI. Jumping to a uniquely matched remote chat through sidebar search requires Windows.

> Full snapshots refresh every four seconds. Active Orca previews check for changes every 300 ms and can use the local Orca CLI to read in-progress chat text. Actual latency depends on the host. Check for conversation excerpts before sharing your screen.

[Add a harness → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
