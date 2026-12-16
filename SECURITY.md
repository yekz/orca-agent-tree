# Local data and security

Agent Tree is a trusted worker. It runs Node and a Python interpreter from the host PATH with the current user's access. Only approve a source you trust. No network requests or telemetry are used by the plugin. No external account is required.

For open native Orca chats, the collector can run the local Orca CLI with `agent read <session-id> --limit 1 --json` while a reply is streaming. It accepts an assistant message only for the matching chat and stored prefix. If the CLI is unavailable it uses saved journal text. The Markdown renderer uses a local tokenizer and does not fetch images, follow links or execute embedded HTML.

The panel can display sensitive content from all supported local projects, including titles, assistant previews, short request excerpts, tasks, tool names and timestamps. Filtering the view does not restrict collection. Redaction is best effort. Check the panel before sharing it.

- Orca user data contains agent-session-domain.db, orchestration.db (dispatch relationships, task labels and launch model settings) and profiles/local-default/profile-state.db. The reader inspects journal entries to associate OpenCode launches and displays short, best-effort redacted shell command excerpts. Commands are never executed by the monitor.
- CODEX_HOME or ~/.codex supplies state_5.sqlite, goals_1.sqlite and local rollout JSONL.
- OpenCode uses ~/.local/share/opencode/opencode.db.
- DSH_HOME or ~/.dsh supplies session directories and projection JSON. The optional desktop dsh-connect-credits installation enables a local balance summary from its snapshot. No account login is needed.

For branch labels, the worker reads local Git HEAD and linked worktree pointers under session directories and their ancestors. No Git command is run. Database connections are read-only. Session caches live in worker memory. Panel preferences such as selected session ID, expansion and language may use local storage. The panel can also store field order, visibility and IDs for running and recently finished sessions. The worker uses workspace:read and agent:read for workspace and agent inventory. Selecting a terminal agent focuses its existing pane without reading terminal output or sending input. The worker uses the workspace:write grant to open the selected workspace via Orca. On Windows a persistent hidden PowerShell helper uses UI Automation to find and select an existing chat tab. The helper stops when the collector exits. A separate arrow opens registered Codex or OpenCode links using local session IDs. Disable the plugin to stop collection. Report security issues privately via GitHub security advisories if available. Avoid posting private records in issues or pull requests.

The worker uses workspace:read and agent:read to associate reported agents with terminal panes across workspaces. Clicking a terminal row uses terminal.focus under workspace:write. The plugin does not read terminal scrollback or send terminal input. Session details from other local sources are joined only on an exact provider session ID.
