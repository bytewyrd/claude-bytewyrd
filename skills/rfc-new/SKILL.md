---
name: rfc-new
description: >-
  Use to create a new RFC. Generates a date-based identifier, creates the file from the template, spawns rfc-architect to write it, asks the user the RFC's open questions, runs the review that /rfc-review describes, and presents the finished RFC to the human, whose pull request accepts it when merged. Triggered by "/rfc-new <description>".
compatibility: "Claude Code only: relies on Claude Code subagents, AskUserQuestion or ~/.claude paths. Helper scripts need git, jq and python3 >= 3.11."
---

# RFC New

Creates a new RFC, has the drafting agent write it, asks the user the questions it can't answer, reviews it and presents it to the human. The rules an RFC follows are in the `rfc-process` reference: [File format](../rfc-process/references/rfc-process.md#file-format), [Writing an RFC](../rfc-process/references/rfc-process.md#writing-an-rfc), [Open questions](../rfc-process/references/rfc-process.md#open-questions) and [Reviewing an RFC](../rfc-process/references/rfc-process.md#reviewing-an-rfc). The RFC is written with status `Accepted`, which takes effect when its pull request is merged.

## Steps

### 1. Get description

If an argument is provided, use it as the description and proceed to Step 2.

If no argument is provided:

```bash
result="$(sh "${CLAUDE_PLUGIN_ROOT}/scripts/bw" rfc-braindump-list)"
entries_count="$(printf '%s' "$result" | jq '.entries | length')"
```

Outside Claude Code, `${CLAUDE_PLUGIN_ROOT}` is not substituted; use the directory two levels above this SKILL.md.

If `$entries_count` is greater than 0, iterate with `printf '%s' "$result" | jq -r '.entries[] | "\(.n)\t\(.body)"'` to present them as a numbered list and ask "Pick a number to promote, or describe a new RFC." If the user picks a number `N`, use `printf '%s' "$result" | jq -r --argjson n "$N" '.entries[] | select(.n == $n) | .body'` as the description. If they type something else, use that as the description.

If `$entries_count` is 0 (no braindump file or no entries), ask: "What is this RFC about?"

### 2. Scope check

If the description covers multiple clearly independent subsystems, say:
> "This sounds like it covers [X] and [Y] independently. Consider two separate RFCs — one per subsystem — so each can be implemented and reviewed on its own. Continue as one RFC, or split?"

Wait for the user's answer before proceeding.

### 3. Choose model tier

Ask the human which model should draft this RFC, via `AskUserQuestion`:

- **Opus (Recommended)** — the default for RFC work. Deep reasoning at standard cost and latency.
- **Fable** — Claude Fable 5, Anthropic's most capable model. Reach for this only on unusually hard or high-stakes RFCs — it costs more, runs longer (extended thinking is always on), can occasionally decline a request outright (`stop_reason: "refusal"`), and requires the organization to have 30-day data retention configured.

Record the answer as the model for step 8's `rfc-architect` spawn (`"opus"` or `"fable"`). This choice affects only the drafting agent. The reviewers in step 9 always run at `model: "opus"`, whichever model drafted the RFC.

### 4. Generate RFC identifier

The RFC identifier is today's date: `YYYY-MM-DD`. Same-day collisions are avoided in practice by topics being different.

```bash
date +%Y-%m-%d
```

### 5. Derive filename

Convert the description to kebab-case (lowercase, spaces → hyphens, remove punctuation). Truncate to ~40 characters at a word boundary if needed.

Filename: `docs/rfcs/YYYY-MM-DD-<kebab-title>.md`

### 6. Write the template file

Create `docs/rfcs/YYYY-MM-DD-<kebab-title>.md` with today's date and the RFC identifier filled in. The frontmatter and headings are the ones in the reference's [File format](../rfc-process/references/rfc-process.md#file-format) section:

```markdown
---
rfc: "YYYY-MM-DD-<kebab-title>"  # the filename without .md
title: "<title derived from description>"
author: "<git config user.name>"
status: "Accepted"      # Accepted, Implemented or Dropped
created: "<YYYY-MM-DD>"
drop_reason: ~          # one sentence when status is Dropped, otherwise ~
implemented_by: []      # URLs of the pull requests that implemented part of the RFC
---

## Summary
<!-- What the RFC proposes, in one paragraph, without arguing for it. -->

## Why
<!-- The problem and the context a reader needs to understand it, under subheadings you choose. -->

## Proposed solution
<!-- How the change will work and be built, its contracts, costs and the alternatives considered; add ### Security if a File format trigger applies. -->

## Open questions
<!-- Each undecided question with its options and their consequences, or the single line None. -->

## Acceptance criteria
<!-- How to verify that the problem in Why has been solved. -->

## Decision log
<!-- Every choice made while writing the RFC, under ### YYYY-MM-DD, numbered D1, D2 and on. -->

## References
<!-- Numbered sources with <a name="ref-N"></a> anchors, then the reference-style link definitions. -->
```

Get the author name:
```bash
git config user.name
```

### 7. Remove promoted braindump entry

If the description came from a `docs/rfc-braindump.md` entry (the user selected a number in Step 1), remove that bullet:

```bash
result="$(sh "${CLAUDE_PLUGIN_ROOT}/scripts/bw" rfc-braindump-remove "$SELECTED_ENTRY_BODY")"
removed="$(printf '%s' "$result" | jq -r .removed)"
```

Where `$SELECTED_ENTRY_BODY` is the full bullet text *excluding* the leading `* ` marker (e.g., `**Foo.** First entry.`). If `$removed` is `false` (script exited 1), treat as a warning, not an error — the entry may have been removed already. If the description was typed directly by the user (not selected from the braindump list), skip this step.

### 8. Spawn bytewyrd:rfc-architect to write the RFC

Spawn a `bytewyrd:rfc-architect` agent (`model: "$RFC_MODEL"`, the choice recorded in step 3) with:
- The user's description
- The path to the created RFC file
- The relevant project context (code, existing RFCs, docs)
- Instruction: write the RFC by the reference's File format, Writing an RFC and Open questions sections, replacing every `<!-- ... -->` guidance comment; write each question it can't answer under `## Open questions` and return

When the agent returns with questions under `## Open questions`, ask them with AskUserQuestion, at most four in one call, then resume the same agent with SendMessage and the answers, so it removes each answered question and records it in the decision log. Repeat until the section holds only `None.`, or until the user says a question should stay open for the pull request's discussion. If the agent recommends splitting the RFC, ask the user; the user decides.

### 9. Review

Read the [`rfc-review` skill](../rfc-review/SKILL.md), at `${CLAUDE_PLUGIN_ROOT}/skills/rfc-review/SKILL.md`, and follow its steps 2 to 6 on the RFC file, with `$RFC_PATH` set to its path. Skip its step 1, because the RFC is already known and needs no confirmation, and its step 7, because step 10 below reports to the user. Its step 2 asks the user which domain specialists to add: by default none, at most two, each with a specific question, and suggested with a reason when the RFC touches a domain. Its step 5 resumes the same drafting agent from step 8 with SendMessage for the fixes and asks any new open questions.

### 10. Present to human

Tell the user:
- The path to the RFC file
- What the review fixed, in a sentence or two, and each finding it discarded with its one-line reason
- The questions still under `## Open questions`, if any, and that the pull request shouldn't be merged until they are answered
- What a second cold reader still misunderstood, if one ran
- That merging the RFC's pull request accepts it
- Run `/rfc-read-feedback` to address inline `FEEDBACK:` comments, and `/rfc-review` to review it again after a large change

Do **not** commit automatically.
