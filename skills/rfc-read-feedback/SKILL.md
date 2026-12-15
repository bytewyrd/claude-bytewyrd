---
name: rfc-read-feedback
description: >-
  Use to address inline FEEDBACK: comments that humans have added to an RFC file. Spawns rfc-architect to address each comment, remove the markers, log each change in the decision log and check the result against the rfc-process rules. Triggered by "/rfc-read-feedback [RFC identifier or filename]".
compatibility: "Claude Code only: relies on Claude Code subagents, AskUserQuestion or ~/.claude paths. Helper scripts need git, jq and python3 >= 3.11."
---

# RFC Read Feedback

Reads all `FEEDBACK:` markers in an RFC and has `rfc-architect` address them, remove the markers and check the result against the rules in the `rfc-process` reference, as its [Changing an accepted RFC](../rfc-process/references/rfc-process.md#changing-an-accepted-rfc) section describes.

## FEEDBACK: marker format

Humans add feedback directly in the RFC file as lines starting with `FEEDBACK:`:

```
FEEDBACK: The proposed solution doesn't say what happens when authentication fails.
```

A marker applies to the content immediately above it in the same section. Markers may appear anywhere in the document body (not in frontmatter).

## Steps

### 1. Identify the RFC

Resolve the target RFC using the helper script. `$ARG` is the user-supplied identifier from the skill's argument, if any; omit it to let the script use the heuristic fallbacks.

```bash
result="$(sh "${CLAUDE_PLUGIN_ROOT}/scripts/bw" rfc-resolve "${ARG:-}")"
RFC_PATH="$(printf '%s' "$result" | jq -r .path)"
label="$(printf '%s' "$result" | jq -r .label)"
```

Outside Claude Code, `${CLAUDE_PLUGIN_ROOT}` is not substituted; use the directory two levels above this SKILL.md.

Show `$label` and ask "Use this RFC? (yes/no)" — accept blank as yes. If the script exited non-zero, extract `.error` from `$result` and show it.

Read the matching RFC file. If it has no `## Decision log` heading, it is an older RFC, whose text is not rewritten (see [Older RFCs](../rfc-process/references/rfc-process.md#older-rfcs)). Tell the user so, and that a `FEEDBACK:` marker in an older RFC is removed by hand in an amendment, a pull request of its own, with its question answered there or, when it is about the implementation, in the plan. Then stop.

### 2. Find all FEEDBACK: markers

```bash
result="$(sh "${CLAUDE_PLUGIN_ROOT}/scripts/bw" rfc-feedback-list "$RFC_PATH")"
count="$(printf '%s' "$result" | jq '.markers | length')"
```

`$result` is the JSON object `{"markers": [{"line": N, "text": "FEEDBACK: ..."}]}`. If `$count` equals 0: report **"No FEEDBACK: markers found in <filename>."** and stop. Otherwise iterate `printf '%s' "$result" | jq -r '.markers[] | "\(.line)\t\(.text)"'` to display rows to the user for step 3.

### 3. Display for human confirmation

List the found comments with their line numbers:

```
Found N FEEDBACK: comment(s) in <filename>:

Line 42: FEEDBACK: The proposed solution doesn't say what happens when authentication fails.
Line 67: FEEDBACK: The second alternative is the first one with different names; fold them together.

Address these? (yes/no)
```

Wait for confirmation before proceeding.

### 4. Spawn bytewyrd:rfc-architect to address the comments

Spawn a `bytewyrd:rfc-architect` agent (`model: "opus"`) with:
- The path to the RFC file
- The list of `FEEDBACK:` comments and their line numbers
- Instruction: address each comment by rewriting the affected text so that it reads as the current design, then remove the `FEEDBACK:` line; don't add new `FEEDBACK:` lines; record each change in the decision log as a new numbered entry under a `### YYYY-MM-DD` subheading for today, saying what changed and why and naming any earlier entry it amends or supersedes

A comment that needs a decision the user hasn't made goes under `## Open questions`. When the agent returns with questions there, ask them with AskUserQuestion, at most four in one call, and resume the same agent with SendMessage and the answers.

Before it returns, the agent checks the RFC against the reference's rules:
1. **Format** — the frontmatter and headings match [File format](../rfc-process/references/rfc-process.md#file-format), including a `### Security` subsection if one of its triggers now applies.
2. **Writing** — the changed text follows [Writing an RFC](../rfc-process/references/rfc-process.md#writing-an-rfc): plain, time-aware language, claims linked to evidence or marked `[UNVERIFIED]`, and no complete list of the changes to make or the order to make them in, which is left to the plan; code that helps explain the design, such as interface definitions, conceptual code or example output, is allowed.
3. **Open questions** — the section follows [Open questions](../rfc-process/references/rfc-process.md#open-questions): only unanswered questions, or the single line `None.`.
4. **Decision log** — every change has its dated, numbered entry, and the text agrees with the log.

### 5. Write and report

Write the updated RFC. Report a brief summary per comment:

```
Addressed 2 FEEDBACK: comments:
- Line 42: Proposed solution now says a failed authentication returns 401 and invalidates the token (D12).
- Line 67: Folded the second alternative into the first as a naming variant (D13).
```

List any questions still under `## Open questions`. Do **not** change `status`. Do **not** commit automatically. On an accepted RFC, the change is an amendment and goes in a pull request of its own.
