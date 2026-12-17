# 1.2.2

- **Remote monitoring is now on by default** for paired Orca devices, including devices paired later. Agent Tree reads session titles, status and latest replies. Uncheck a device in settings to stop reading it. Existing device selections are preserved for currently paired devices.
- Settings now explain remote monitoring and the four session alerts in all 15 supported languages. Help text wraps in narrow panels.

# 1.2.1

- Align device and alert checkboxes with field settings, use the Orca theme and keep threshold inputs compact.

# 1.2.0

- Group Orca chats by project and workspace. Enable paired devices individually in settings to see their host, workspace, chat status and latest reply.
- Open remote chats from Windows through Orca's sidebar search when a unique match is visible. Other platforms do not yet support this shortcut.
- Show Orca Bot names, avatars and task progress directly below the chat title.
- Surface pending questions and approvals in **Needs you** and clear resolved requests.
- Merge linked OpenCode, Codex and DSH sessions into their Orca rows while keeping independent sessions separate.

Remote monitoring is off by default. Enabling a device uses the Orca CLI to retrieve chat metadata and previews. See [Security](https://github.com/yekz/orca-agent-tree/blob/v1.2.0/SECURITY.md).

# 1.1.0

- Find reported waits, blocked sessions and recognized input requests in **Needs you** on the Running tab.
- See two minutes of recent activity in each running session's sparkline when space allows.
- Configure inactivity and context thresholds, and toggle alerts for repeated command failures and throughput drops.
- Open **Today** from the left edge of the footer to review observed completions, new subagents, tool calls, runtime by project and token deltas where available.
- Follow state changes with subtle transitions that respect reduced motion. New labels are available in all 15 languages.

Daily counters stay on this device and cover observed intervals only. The report stores project and model labels, with no chat text or commands. No new permissions.

# 1.0.6

- Show the centered connection indicator only if loading takes longer than 800 ms. Display the session tree as soon as data arrives.
- Reopen the panel from a recent successful snapshot while refreshing in the background. The worker keeps the snapshot in memory for up to two minutes.
- Replace the collapse and refresh symbols with aligned SVG controls. The collapse button reflects the visible groups.

No new permissions.

# 1.0.5

- Follow nested subagents with connector lines that stay aligned as previews expand and collapse.
- Keep at least three lines of longer previews visible in crowded panels. Short messages use only the space they need.
- Show the broom next to the running count only when there are finished entries to clear.
- Finish pending reads before shutting down the collector.

No new permissions.

# 1.0.4

- Follow live Orca replies using the local Orca CLI when the saved journal still contains only the opening fragment. Fall back to saved text if live reading is unavailable.
- Fit up to eight recent messages from the current turn into the free panel space. Keep the newest text visible and retain finished output until acknowledged.
- Render Markdown locally, including code, tables and lists. New text fades in quickly and preview heights ease into place. Both animations respect reduced motion.
- Highlight the active Orca chat independently of the execution details selection. Align harness icons and names.

No new plugin grants. Windows tested. Full snapshots refresh every four seconds. The 300 ms preview check is a polling interval, not a guaranteed end-to-end latency.

# 1.0.3

- Group open Orca chats by native dispatch parent. Click a chat to focus its tab on Windows or Shift-click for execution details.
- List Terminal agents and focus existing panes. Terminal routing was tested with simulated panes. Native chat switching was verified on Windows.
- Keep finished work visible until acknowledged. Follow OpenCode read status and mark individual issues as read for sources without it.
- Reorder row fields, see elapsed time for running turns and reveal new output character by character with a short animation that respects reduced motion.
- Show redacted command excerpts and estimated context usage when available. Review local content before screen sharing.

**Upgrade permissions** — Review `workspace:read` and `agent:read` for workspace and agent inventory, plus `workspace:write` for switching workspaces and focusing existing terminals. The plugin does not read terminal screens or send commands. Requires Python 3.10+ on PATH.

# 1.0.1

- Show the worktree branch, turns and steps, and output speed on the session row when available.
- Choose eight fields in Settings beside Refresh. Narrow rows hide counts, speed and branch in that order.
- Show elapsed time since the last successful sync. Hover for the timestamp.
- Refresh the marketplace cover and screenshots with fictional sessions and no balance data.

# 1.0.0

First public Agent Tree release for Orca. Includes local session grouping, active subagents, goals, team and task views, context usage, reasoning effort, current chat and 15 interface languages. Requires Python 3.10+ on PATH. Windows tested. Internal storage schemas can change.
