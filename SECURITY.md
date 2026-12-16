# Local data and security

Agent Tree is a trusted worker. It runs Node and a Python interpreter from the host PATH with the current user's access. Only approve a source you trust. No network requests or telemetry are used by the plugin. No external account is required.

The panel can display sensitive content from all supported local projects, including titles, assistant previews, short request excerpts, tasks, tool names and timestamps. Filtering the view does not restrict collection. Redaction is best effort. Check the panel before sharing it.

- Orca user data contains agent-session-domain.db and profiles/local-default/profile-state.db. The reader inspects journal entries including commands to associate OpenCode launches.
- CODEX_HOME or ~/.codex supplies state_5.sqlite, goals_1.sqlite and local rollout JSONL.
- OpenCode uses ~/.local/share/opencode/opencode.db.
- DSH_HOME or ~/.dsh supplies session directories and projection JSON. The optional desktop dsh-connect-credits installation enables a local balance summary from its snapshot. No account login is needed.

For branch labels, the worker reads local Git HEAD and linked worktree pointers under session directories and their ancestors. No Git command is run. Database connections are read-only. Session caches live in worker memory. Panel preferences such as selected session ID, expansion and language may use local storage. Disable the plugin to stop collection. Report security issues privately via GitHub security advisories if available. Avoid posting private records in issues or pull requests.
