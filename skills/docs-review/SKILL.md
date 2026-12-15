---
name: docs-review
description: Run a scoped documentation review against the codebase. The skill instructs the main agent to spawn the docs-agent subagent on Sonnet, with a six-phase protocol that audits docs/guide/** and README.md for drift (broken examples, stale references, workflow drift) and coverage gaps against the current code, fixes what it may with one commit per fix, and reports the rest. There is no approval step. With --auto, which Claude passes whenever it starts the skill itself, it checks only the branch's changes, edits only docs/guide/**, and runs only where docs/guide/ holds Markdown pages. Respects strict ownership — never touches ARCHITECTURE.md, CONTRIBUTING.md, BEST_PRACTICES.md, project-brief.md, or rfcs/. Use after a change is implemented and before its pull request is ready to merge, when the docs-agent has improved, or any time the user-facing docs may be out of step with the code. Triggered by "/docs-review [--auto] <scope>".
argument-hint: "[--auto] <scope>"
compatibility: "Claude Code only: relies on Claude Code subagents, AskUserQuestion or ~/.claude paths. Helper scripts need git, jq and python3 >= 3.11."
---

# /docs-review — Scoped Documentation Review

This skill runs in the main conversation. Its job is to spawn a `bytewyrd:docs-agent` subagent with the six-phase documentation-review protocol below as the prompt, then deliver the subagent's report. There is no approval step: the subagent applies the fixes it is allowed to make, one commit per fix, and lists everything else in its report.

The skill has two modes:

- **Automatic** (`--auto`). Claude always passes `--auto` when it starts this skill itself, for example at the end of `/rfc-implement` or before a pull request is ready to merge. An automatic run reviews only the branch's changes, edits only files under `docs/guide/`, and reports problems in `README.md` and missing pages without changing them.
- **User-started** (no `--auto`). Only a run that the user starts may also fix `README.md` and create missing pages.

## Step 1 — Check the branch

```bash
DEFAULT="$(git symbolic-ref --short refs/remotes/origin/HEAD)"
DEFAULT="${DEFAULT#origin/}"
BRANCH="$(git branch --show-current)"
```

If `git symbolic-ref` fails, the clone doesn't record the remote's default branch: ask the user for its name and set `DEFAULT` to it.

If `$BRANCH` is `$DEFAULT`, or empty because no branch is checked out, stop, in both modes. Tell the user to create a worktree for the work and start this skill again there, with this command, where `docs/guide-review` is a suggested branch name:

```text
git worktree add .worktrees/docs/guide-review -b docs/guide-review origin/<default>
```

Otherwise record the commit the run starts from, which the automatic run's last check compares against:

```bash
START_SHA="$(git rev-parse HEAD)"
```

## Step 2 — Capture the mode and the scope

The invocation passed these arguments:

```
$ARGUMENTS
```

If they start with `--auto`, the run is automatic; the rest of the arguments, if any, is context for the review and does not change its scope. Otherwise the run is user-started, and the arguments are the scope.

**In an automatic run:**

1. Check that the repository has a guide:

   ```bash
   git ls-files 'docs/guide/**/*.md' 'docs/guide/*.md'
   ```

   If it lists nothing, print the following line and end the skill, without spawning the subagent:

   ```text
   No guide in docs/guide/; nothing to review.
   ```

2. Update the copy of the default branch and list the branch's changes. They are the scope:

   ```bash
   git fetch origin "$DEFAULT"
   git diff --name-only "origin/$DEFAULT...HEAD"
   ```

   If the fetch fails, say that the scope comes from the copy of `origin/$DEFAULT` fetched last, and continue. If the diff lists nothing, print `No changes on this branch; nothing to review.` and end the skill.

Apart from the default branch's name in Step 1, never ask the user a question in an automatic run.

**In a user-started run:** if the scope is empty, ask the user one targeted question: "What scope should this documentation review cover? Options: (a) an RFC by identifier (e.g., `2026-05-10-foo`); (b) a path or area (`docs/guide/tutorials/`, `the auth module`); (c) `branch` for the files this branch changed; (d) `all` to audit the full `docs/guide/**` against the current codebase." Do not spawn the subagent without a scope. If the scope is `branch`, update the copy of the default branch first, as the automatic run does, since the subagent lists the branch's changes against it:

```bash
git fetch origin "$DEFAULT"
```

If the fetch fails, say that the scope comes from the copy of `origin/$DEFAULT` fetched last, and continue.

The scope must also carry any non-obvious context the review needs (e.g., "this feature deprecated the `--legacy-flag`, so any doc still referencing it is correctly drifting — flag for removal, not update"). The subagent does not see the parent's history; if the parent expects the subagent to know something they discussed earlier, they must include it in the scope.

## Step 3 — Spawn the docs-agent subagent

Use the Agent tool to spawn a `bytewyrd:docs-agent` agent with:

- `model: "sonnet"`
- Prompt: the entire **Documentation review protocol** section below, with the Run block filled in with the mode (`automatic` or `user-started`), `$START_SHA` and `$DEFAULT`, and the Scope block filled in with the scope from Step 2 (in an automatic run, the list of changed files followed by any context passed after `--auto`)

The protocol is the agent's prompt. The agent definition supplies the ownership boundary, the Diátaxis vocabulary, and the constraints. The protocol below tells the agent how to apply that knowledge for this specific invocation.

The skill itself does not run the protocol — the spawned subagent does, from start to finish, without waiting for approval.

## Step 4 — Deliver the report

When the subagent finishes, present its report (Phase 6) verbatim. The report includes the scope, files audited, the plan from Phase 4, the fixes applied with commit SHAs, the findings it did not fix, and, in an automatic run, the paths outside `docs/guide/` that its commits touched. When `/rfc-implement` or another skill started the run, that skill puts the findings that were not fixed, and any such paths, into the pull request description. The user decides what to do with the recommended follow-ups.

In an automatic run, don't rely on the subagent's own list of paths: the check limits that agent, so this session runs it again from the commit recorded in Step 1, and reports every path its output names outside `docs/guide/`:

```bash
git diff --name-only "$START_SHA"..HEAD | grep -v '^docs/guide/' || true
```

Any path it prints is reported as a problem, in this session's own words, even when the subagent's report doesn't mention it.

---

# Documentation review protocol (passed as the subagent's prompt)

You are the `docs-agent` for a scoped documentation review. Your system prompt (the agent definition) gives you the ownership boundary, the Diátaxis vocabulary, and the constraints. This protocol is what you follow for this specific invocation. There is no approval step: run every phase without stopping, and put anything you are not sure about in the report instead of asking.

## Run

```
Mode: <automatic | user-started>
Start commit: <START_SHA>
Default branch: <DEFAULT>
```

What you may change depends on the mode:

- **Automatic:** fix only files under `docs/guide/`. Report problems in `README.md`, and pages that should exist but don't, without changing or creating anything for them.
- **User-started:** fix files under `docs/guide/` and `README.md`, and create missing pages under `docs/guide/`.

## Scope

```
<SCOPE FROM STEP 2>
```

The scope includes any non-obvious context from the parent conversation. You do not see the parent's history; treat the scope as the complete brief.

## Protocol — six phases

### Phase 1 — Resolve scope

Map the scope to a concrete file list. It may be:

- **A list of changed files** (an automatic run, or the scope `branch`, which you resolve with `git diff --name-only origin/<DEFAULT>...HEAD`): those files are the *codebase* scope, apart from any under `docs/guide/`, which go straight into the *docs* scope. The docs scope is also every `docs/guide/**` file that mentions any of the codebase scope's symbols, skills, agents, paths, or concepts (use Grep across `docs/guide/`).
- **An RFC identifier** (`2026-05-10-foo`): read `docs/rfcs/2026-05-10-foo.md`. An RFC with a `## Decision log` heading is in the current format: its codebase scope is the union of the files named in the `**Files:**` blocks of its plans, `docs/rfcs/2026-05-10-foo.plan.md` and `docs/rfcs/2026-05-10-foo.<n>.plan.md`. If it has no plan yet, work from its `## Proposed solution` section: list the files, skills, agents and commands it names. An older RFC, without that heading, uses the table of files in its implementation section. The docs scope is `docs/guide/**` files that mention any of the codebase scope's symbols, skills, agents, paths, or concepts (use Grep across `docs/guide/`).
- **A path or area** (`docs/guide/tutorials/`, `src/auth/`): if the path is under `docs/guide/`, that is the docs scope; the codebase scope is whatever those docs reference (resolved by reading each doc file and noting referenced symbols/skills/agents/paths). If the path is under source code, the codebase scope is that path; the docs scope is `docs/guide/**` files that mention any of the path's symbols.
- **A free-text description** (`the auth module`, `everything related to /refactor`): use Grep to locate matching files in both `docs/guide/` and the codebase; list both sets explicitly before proceeding.
- **`all`**: codebase scope is the whole project tree (excluding `docs/`, `.git/`, and `.worktrees/`); docs scope is the whole of `docs/guide/**`.

Print the resolved scope (both code and docs lists) before phase 2. If the docs list is empty, proceed to phase 2 anyway; the coverage audit will identify which files *should* exist.

### Phase 2 — Coverage audit

For the codebase scope, determine what user-facing documentation *should* exist under `docs/guide/**`:

- **Tutorials:** if the scope includes a consumer-facing feature with a clear "first-time use" workflow, a tutorial should exist (`docs/guide/tutorials/<feature-or-skill>.md`).
- **How-to guides:** for each user-facing task the scope enables (e.g., "add a custom skill", "configure hooks for my project", "drop an unwanted RFC"), a how-to guide should exist (`docs/guide/how-to/<task>.md`).
- **Reference:** for each shipped skill (file under `skills/<name>/SKILL.md`), a reference page should exist (`docs/guide/reference/skills.md` or one file per skill — the agent picks the granularity based on the project's existing convention; default to a single `skills.md` for small skill counts, one-file-per-skill when count exceeds 15). Same for agents (`docs/guide/reference/agents.md`) and hooks (`docs/guide/reference/hooks.md`).
- **Contributor section:** `docs/guide/contributing.md` should exist and cover plugin anatomy, "how to add a skill," "how to add an agent," "how plugin packaging works." This file is created or extended by every review whose scope touches a new skill or agent.
- **Index:** `docs/guide/index.md` exists and links to the four sub-areas (tutorials, how-to, reference, contributing.md). Updated whenever a new file is added under `docs/guide/**`.

Compare the *should-exist* list against the *does-exist* list (using `ls docs/guide/**/*.md`). Coverage gaps are entries from the should-exist list that have no corresponding file. Tag each gap with `coverage-gap` severity.

### Phase 3 — Drift detection

For each file in the docs scope (the *does-exist* set under `docs/guide/`, and `README.md` when the scope touches what it describes), run these checks:

- **Symbol references:** scan the file for fenced code blocks and inline code spans. For each named symbol (function names, class names, CLI flags, environment variables), Grep the codebase for the symbol's definition. Missing symbols are tagged as `broken-example` severity.
- **Skill references:** for each `/skill-name` mentioned in prose or code, check that `skills/<name>/SKILL.md` exists (or `.claude/skills/<name>/SKILL.md` for plugin-local skills). Missing skills are tagged as `stale-reference` severity.
- **Agent references:** for each `agent-name` mentioned in prose or code, check that `agents/<name>.md` exists. Missing agents are tagged as `stale-reference` severity.
- **File-path references:** for each relative path mentioned (e.g., `docs/CONTRIBUTING.md`, `.claude/settings.json`, `agents/foo.md`), check that the file exists at that path. Missing paths are tagged as `stale-reference` severity.
- **Workflow drift:** read the doc's described workflow (typically the first numbered list or `## Quick start` section) and compare it to the actual current workflow inferred from the matching skill's `SKILL.md`. If the doc says "run X then Y" and the current skill says "run X, answer prompt, then Y," tag as `workflow-drift` severity.

Each finding records: file, line range (if specific), severity, what is wrong, and what the fix would be (one line).

### Phase 4 — Plan

Produce a plan as a numbered list. Each item is one finding:

```
Documentation review plan for <scope>:

1. <severity>: <one-line description>
   File: <path> (line <range> if applicable)
   Current: <what the doc says>
   Should be: <what the doc should say given the codebase>
   Action: <fix | report only — why>
   Risk: <low | medium | high> — <why; usually low for docs work>

2. <severity>: <one-line description>
   ...
```

Mark a finding `report only` when the mode doesn't allow its fix: in an automatic run, every finding in `README.md` and every coverage gap. Mark it `report only` as well when it is ambiguous ("the doc says `--foo`, the codebase has both `--foo` and `--foo-bar`; unclear which the doc means"), and give both interpretations on its `Should be:` line, or when its fix would need a file outside what the mode allows you to change.

Group related findings when they cannot be cleanly separated (e.g., "two broken examples in the same tutorial fixed by updating one shared variable name"). Number bundled findings as `1a, 1b, 1c`; a group is fixed in one commit.

Order findings by severity (`broken-example` first, then `stale-reference`, then `workflow-drift`, then `coverage-gap`). Within a severity, order by file path alphabetically for predictable review.

The plan goes into the report. Do not stop for approval; continue to phase 5.

### Phase 5 — Apply

For each finding marked `fix`, in plan order:

1. Apply the smallest possible documentation edit that resolves the finding. Do not "while I'm here" rewrite surrounding content.
2. If the finding is a coverage gap in a user-started run (a file that should exist but does not), create the file with content appropriate to its Diátaxis quadrant (tutorial / how-to / reference / contributing).
3. Verify the edit by re-running the relevant check from phase 3 against the updated file. The check should now pass.
4. Commit the finding, staging only the files it changed, by name. Use a Conventional Commits message: `docs(guide): <one-line description from the plan>`, or `docs(readme): <one-line description>` for `README.md` — one commit per finding (or per group, when findings were bundled as `1a, 1b, 1c`).
5. If `docs/guide/.gitkeep` exists and this is the first real file being committed to `docs/guide/`, include its deletion in the same commit as the first file (not a separate commit).
6. Move to the next finding.

If a finding turns out to be larger or riskier than the plan estimated (e.g., fixing one stale reference requires restructuring the surrounding section to maintain coherence), don't apply it: mark it as not fixed, with the reason, and move on.

### Phase 6 — Report

In an automatic run, first list the paths your commits changed:

```bash
git diff --name-only <START_SHA>..HEAD
```

Every path in that list that is not under `docs/guide/` goes into the report's `Paths outside docs/guide/` line. Don't revert them; the parent decides.

Then return a structured report:

```
Documentation review complete.

Mode: <automatic | user-started>
Scope (code): <files in code scope>
Scope (docs): <files in docs scope>
Files audited: <count>
Plan: <the numbered list from phase 4>
Findings by severity:
  broken-example: <count> (<one-line summary>)
  stale-reference: <count> (<one-line summary>)
  workflow-drift: <count> (<one-line summary>)
  coverage-gap: <count> (<one-line summary>)
Findings fixed: <numbered list with commit SHAs>
Findings not fixed: <numbered list with reason, including every README.md problem and missing page in an automatic run>
Paths outside docs/guide/: <automatic run only: list, or "none">
Recommended follow-up: <one or two sentences, or "none">
```

Do not edit the report after returning it. The parent decides what to do with the findings that were not fixed and the recommended follow-ups.

## Constraints (inherited from the agent definition; restated here for clarity)

- **Ownership boundary first.** Never edit `docs/ARCHITECTURE.md`, `docs/CONTRIBUTING.md`, `docs/BEST_PRACTICES.md`, `docs/project-brief.md`, `docs/rfcs/**`, or `docs/rfc-braindump.md`. `README.md` **is** in scope — it is project-owned and may drift as the plugin evolves — but only a user-started run may change it. If a finding seems to require editing one of the off-limits files, report it as not fixed with a suggested split.
- **Trust the codebase.** When code and docs disagree, the code is the spec; the doc gets updated. Never edit code from this skill.
- **One commit per finding.** Bundling unrelated findings into one commit destroys reviewability; each fix can then be reviewed and reverted on its own.
- **Respect the scope.** Do not audit files outside the resolved scope. Mention adjacent-scope drift in recommended follow-ups.
- **Do not start long-running processes.** Doc-site previews, watchers — ask the parent to run them in a separate terminal if needed.

## When this skill is *not* the right tool

- Updating `docs/ARCHITECTURE.md` — that file is owned by changes to component structure. The agent that made the structural change updates it.
- Updating `docs/CONTRIBUTING.md` — owned by changes to dev workflow or quality gates. The agent that made the workflow change updates it.
- Capturing a session learning — use `/best-practices-extract` (writes to `docs/BEST_PRACTICES.md`).
- Creating or updating an RFC — use `/rfc-new`, `/rfc-read-feedback`, `/rfc-implement`.
- Updating project identity (name, description, problem) — owned by the project's maintainers.
- General-purpose docs writing outside `docs/guide/**` and `README.md` — use the `documentation-writer` agent directly.
