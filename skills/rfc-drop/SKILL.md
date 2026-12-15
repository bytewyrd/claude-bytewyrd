---
name: rfc-drop
description: Use to drop an Accepted RFC (or the older Approved), or a stored Draft, that will not be implemented, or that another RFC has replaced. Sets the status to Dropped, records the reason, and opens a pull request. Refuses an RFC that is implemented. Triggered by "/rfc-drop [RFC identifier or filename] [reason]".
disable-model-invocation: true
---

# RFC Drop

Marks an RFC as Dropped with a recorded reason, as the `rfc-process` reference's [Dropping an RFC](../rfc-process/references/rfc-process.md#dropping-an-rfc) section describes, and opens a pull request for the change. Dropped RFCs are permanent historical record: files and numbers are never reused or deleted. The change takes effect when the pull request is merged; agents never merge it.

## Steps

### 0. Check the branch

```bash
DEFAULT="$(git symbolic-ref --short refs/remotes/origin/HEAD)"
DEFAULT="${DEFAULT#origin/}"
BRANCH="$(git branch --show-current)"
```

If `git symbolic-ref` fails, the clone doesn't record the remote's default branch: ask the user for its name and set `DEFAULT` to it.

If `$BRANCH` is `$DEFAULT`, or empty because no branch is checked out, stop. Tell the user to create a worktree for the change and start this skill again there, with this command, where `drop/<rfc-id>` is a suggested branch name and `<rfc-id>` the RFC's identifier if the user named one:

```text
git worktree add .worktrees/drop/<rfc-id> -b drop/<rfc-id> origin/<default>
```

Otherwise update the copy of the default branch:

```bash
git fetch origin "$DEFAULT"
```

Step 2 reads the RFC's status from this checkout, so bring in the default branch first when this branch is behind it. Merge, never rebase:

```bash
if [ -n "$(git rev-list -1 "HEAD..origin/$DEFAULT")" ]; then
  git merge --no-edit "origin/$DEFAULT"
fi
```

If the fetch fails, say that the status read may be out of date, and continue.

### 1. Identify the RFC and reason

Resolve the target RFC. `$ARG` is the user-supplied identifier from the skill's argument, if any; omit it to let the script use the heuristic fallbacks.

```bash
result="$(sh "${CLAUDE_PLUGIN_ROOT}/scripts/bw" rfc-resolve "${ARG:-}")"
RFC_PATH="$(printf '%s' "$result" | jq -r .path)"
label="$(printf '%s' "$result" | jq -r .label)"
```

Outside Claude Code, `${CLAUDE_PLUGIN_ROOT}` is not substituted; use the directory two levels above this SKILL.md.

(Show `$label` and ask the user to confirm. On non-zero exit, parse `.error` from `$result` and show it. `$RFC_PATH` carries the resolved absolute path into the steps below.)

If the drop reason is not provided, ask: "Why is this RFC being dropped? (one sentence; if another RFC replaces it, name that RFC)". When another RFC replaces this one, the reason names the replacing RFC's identifier.

### 2. Read and verify status

```bash
fm="$(sh "${CLAUDE_PLUGIN_ROOT}/scripts/bw" rfc-frontmatter "$RFC_PATH")" || { printf '%s\n' "$fm"; exit 1; }
status="$(printf '%s' "$fm" | jq -r .status)"
drop_reason="$(printf '%s' "$fm" | jq -r .drop_reason)"
```

If this fails, show the error and stop: either the `.error` field of the printed JSON, or the message the script wrote to stderr (for example, that Python 3.11 or newer is required).

If `$status` is `Implemented` or `Done` (the older name), say "An implemented RFC stays Implemented, even if a later RFC replaces its design. It cannot be dropped." and stop. If it is `Dropped`, say "Already dropped: $drop_reason." and stop. Only an `Accepted` RFC (or the older `Approved`), or a stored `Draft`, can be dropped; one that is only partly implemented can be, and its `implemented_by` field keeps showing what was built. The `rfc-set-status` command refuses an implemented RFC too.

### 3. Confirm

Show:
```
RFC <identifier> — <title>
Status: <current status> → Dropped
Reason: <drop reason>

Drop this RFC? (yes/no)
```

Wait for confirmation.

### 4. Update frontmatter

```bash
result="$(sh "${CLAUDE_PLUGIN_ROOT}/scripts/bw" rfc-set-status "$RFC_PATH" Dropped "$REASON")"
```

The script writes `status: "Dropped"` and `drop_reason: "<REASON>"` atomically. If `$REASON` is empty the script exits 2 with `{"error":"..."}` on stdout — extract via `jq -r .error` and re-prompt for a reason.

### 5. Commit, push and open the pull request

```bash
git add "$RFC_PATH"
git commit -m "rfc: drop <identifier> - <reason>"
git push origin "HEAD:refs/heads/$BRANCH"
```

Never force a push. If the push is refused, report it and stop.

Open the pull request with the GitHub MCP server's `create_pull_request` tool, in the repository that `origin` points to, from `$BRANCH` into `$DEFAULT`. If the repository has a pull request template, such as `.github/PULL_REQUEST_TEMPLATE.md`, `.github/pull_request_template.md` or a file in `.github/PULL_REQUEST_TEMPLATE/`, structure the description with it. The description names the RFC and gives the reason, and the replacing RFC when there is one.

Report the pull request's URL and say that the RFC is dropped when the pull request is merged. Agents never merge it.
