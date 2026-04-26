---
name: restore-codex-session
description: Restore an archived VS Code Codex conversation back into the original Codex session list. Use when the user asks to recover, restore, reopen, or unarchive a Codex chat from a `.jsonl` file in `~/.codex/archived_sessions`, especially when they want it back in the original conversation list rather than only reconstructing it in the current chat.
---

# Restore Codex Session

## Overview

Use this skill to safely restore an archived Codex session into the active VS Code Codex session list. Default to a reversible restore: inspect first, copy the archived session back into `~/.codex/sessions/...`, keep the archived original, verify the active file exists, and then have the user reload VS Code.

## Workflow

### 1. Confirm the goal

Distinguish between two different requests:

- Restore the conversation into the original VS Code Codex session list.
- Reconstruct the conversation content inside the current chat.

If the user wants the original thread back in VS Code, follow the restore flow below.

### 2. Inspect local Codex state

Do read-only checks first:

- Inspect `~/.codex/archived_sessions` and confirm the archived `.jsonl` exists.
- Inspect `~/.codex/session_index.jsonl` for the session id and thread name.
- Inspect `~/.codex/sessions/YYYY/MM/DD` to see whether the active session file is missing.
- Infer the destination folder from the archived filename. Example:
  - `rollout-2026-04-21T20-19-27-<session-id>.jsonl`
  - destination folder: `~/.codex/sessions/2026/04/21/`

Use escalated read commands when `.codex` is outside the writable workspace.

### 3. Restore safely

Use the least risky mutating action first:

- Create the destination day folder under `~/.codex/sessions/YYYY/MM/DD` if needed.
- Copy the archived file back into that folder with the same filename.
- Do not delete or move the archived original on the first pass.
- Verify the restored file exists in `~/.codex/sessions/...`.

Prefer copy over move because it is reversible and avoids data loss if Codex still relies on archived metadata.

### 4. Refresh the UI

After the file is restored, tell the user to:

1. Run `Developer: Reload Window` in VS Code, or fully restart VS Code.
2. Reopen the Codex session list and look for the thread name from `session_index.jsonl`.

### 5. Escalate only if needed

If the thread still does not appear after reload:

- Suspect extra state in `state_*.sqlite`, logs, or Codex cache/index metadata.
- Inspect before mutating.
- Avoid touching unrelated sessions, auth files, or global configuration.
- Make one targeted change at a time and keep rollback simple.

## Safety Rules

- Any write under `~/.codex` requires explicit escalated approval.
- Never start by deleting the archived source file.
- Never overwrite unrelated session files.
- Never modify `auth.json`, `config.toml`, or non-session SQLite state unless the user still wants deeper repair after the copy-back attempt.
- Preserve the session id, filename, and thread name exactly.

## Useful PowerShell Patterns

Use these patterns and adapt the filename and date path:

```powershell
Get-Item -LiteralPath 'C:\Users\<user>\.codex\archived_sessions\rollout-....jsonl'
Select-String -LiteralPath 'C:\Users\<user>\.codex\session_index.jsonl' -Pattern '<session-id>' -Context 0,2
Get-ChildItem -Force 'C:\Users\<user>\.codex\sessions\2026\04\21'
New-Item -ItemType Directory -Force 'C:\Users\<user>\.codex\sessions\2026\04\21' | Out-Null
Copy-Item -LiteralPath 'C:\Users\<user>\.codex\archived_sessions\rollout-....jsonl' -Destination 'C:\Users\<user>\.codex\sessions\2026\04\21\rollout-....jsonl' -Force
```

## Final Response Pattern

In the final answer:

- State whether the archived file was found.
- State where it was restored.
- State that the archived original was preserved.
- Tell the user exactly how to reload VS Code.
- If restore did not fully work, say the next likely blocker is Codex local state or cache.
