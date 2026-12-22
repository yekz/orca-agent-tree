# Agent Tree · Sessions / Team / Task tree

Antigravity Desktop lists up to 100 unarchived sessions. History shows up to eight messages from the latest indexed chunk for the newest 12 sessions. On Windows the row arrow opens or focuses the default local installation. Specific conversation routing, live state and CLI are unsupported.

Trae CLI 2.0 lists up to 100 recent rollouts from `TRAECLI_HOME` / `TRAE_HOME` (default `~/.trae/cli/sessions`), with up to six messages and tool logs for the newest 10; archived, compressed `.jsonl.zst` rollouts and the encrypted IDE store are not read. On Windows the row arrow resumes the session in a new console via `traecli resume <id>`.

Qoder CLI and Qoder CN list up to 100 recent project transcripts each from `~/.qoder/projects` and `~/.qoder-cn/projects`, with tool logs and up to six messages for the newest 10; their IDE stores are not read. Automated `wiki:` and `knowledge-card:` transcripts are skipped, titles and model names prefer the values shown by the desktop app (`DeepSeek-Flash` instead of `dfmodel`), and on Windows the row arrow opens `qoder://` or `qoder-cn://` at that session. Qoder transcripts do not expose live status or token usage.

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
| ✅ Supported | Codex Desktop · OpenCode · DeepSeek Harness (DSH) · Antigravity Desktop · Trae CLI · Qoder CLI |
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
- Trae CLI 2.0 reads local rollout JSONL transcripts, prompts, replies and tool calls. Qoder CLI and Qoder CN read the international and China project transcript stores as separate sources. The encrypted Trae and Qoder IDE chat databases are not read; signing in to the Trae or Trae CN desktop apps does not create CLI sessions or readable local history.
- Orca looks up `traecli`, `qodercli` and `qoderclicn` on PATH to detect those agents; installing the desktop IDE alone does not install its CLI. After installing a CLI or changing PATH, restart Orca.
- DSH reports native steps and decoding statistics. OpenCode counts assistant replies and derives speed from output tokens and streaming time. Orca and Codex omit speed when decoding time is unavailable. The branch label prefers the current worktree HEAD and falls back to Codex thread metadata.
- Missing fields stay hidden. Private storage formats may change. A running session with no activity for five minutes is marked unknown. Windows is tested locally. macOS and Linux paths are best effort.

If the directory has not indexed the tag yet, use the Git install command below. Review the requested access before approving. The worker needs a trusted Python executable on the Orca host. Restart Orca after changing PATH.

```sh
orca plugin install yekz/orca-agent-tree@v1.3.3
```

## Execution details

Click the team count to reveal completed agents, the progress bar for tasks or Shift-click a session for tool calls. Reasoning effort and context usage appear after the model when recorded.

Use the settings button beside Refresh to choose which fields appear on each row. The Git branch, turns and steps, and output speed (tok/s) share one line with the session name. Narrow panels hide counts first, then speed, then the branch.

![Sessions](media/overview.png)
![Task tree](media/tasks.png)
![Execution details](media/details.png)

> Paired devices are monitored by default. Turn off individual devices in settings. Agent Tree reads titles, status and the latest reply via the Orca CLI. Jumping to a uniquely matched remote chat through sidebar search requires Windows.

> Full snapshots refresh every four seconds. Active Orca previews check for changes every 300 ms and can use the local Orca CLI to read in-progress chat text. Actual latency depends on the host. Check for conversation excerpts before sharing your screen.

## DSH companion plugin (optional)

Installing the separate `dsh-agent-tree` project lets the small arrow on a DSH session row open that exact session; DSH sessions, goals, teams and task trees keep working without it. The companion is not yet published on npm or in a plugin marketplace, and the public repository contains no private machine paths. The steps below were checked against DSH 0.3.0.

```sh
# DSH 0.3.0 local directory; use --profile desktop for the desktop profile
dsh plugin --profile web add link:<local dsh-agent-tree folder> -w
# or after npm pack in the local project, install the .tgz without link:
dsh plugin --profile web add <local dsh-agent-tree-0.1.0.tgz> -w
```

1. **Enable**: a newly installed bundle is selected by default. Confirm `dsh-agent-tree` is on in DSH Plugins and choose Enable now if needed.
2. **Reload**: with HMR enabled the change applies automatically; otherwise restart DSH (reopen the desktop app).
3. **Confirm online**: refresh Agent Tree and open settings; the DSH companion plugin section should show Online and the version.
4. **Test the arrow**: expand DSH, hover a session row and click the arrow on its right; DSH should switch to that session.

States: `ready` online (`status.json` protocol v1, `ready` true and refreshed within 6 seconds), `offline`, `missing` and `incompatible`. Failures show a DSH-specific prompt and recovery steps; the companion only navigates to existing sessions and never unarchives or creates one. Disable it in DSH Plugins or run `dsh plugin --profile web remove dsh-agent-tree -w`; basic monitoring is unaffected.

Transport is local file IPC only under `$DSH_HOME/dsh-agent-tree` (default `~/.dsh/dsh-agent-tree`): no listening port, no keys and no chat text. Protocol v1 `request.json` carries only a 32-character random nonce, a Unix millisecond timestamp, the raw session ID and parent ID. The server handles only fresh valid requests within 8 seconds, rejects replays, prefers the newest request and replaces UTF-8 JSON atomically via temporary files.

[Add a harness → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
