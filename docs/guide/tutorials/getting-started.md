# Getting started

This tutorial takes you from a clean machine to a working `claude-bytewyrd` setup with one finished RFC. It should take about 15 minutes.

By the end you will have:

1. The plugin installed at user scope.
2. A project seeded with the bytewyrd files: `AGENTS.md`, a `CLAUDE.md` that imports it, a PR template, and a CI workflow.
3. An RFC written by `rfc-architect`, reviewed by independent agents, and accepted by you when you merge its pull request.
4. The same RFC implemented from a plan you approved, in a pull request of its own.

## Prerequisites

- [Claude Code](https://docs.claude.com/claude-code) installed and authenticated.
- [git](https://git-scm.com/) on your `PATH`.
- [Python](https://www.python.org/) 3.11 or newer, on your `PATH` or named in `BYTEWYRD_PYTHON`. The plugin's commands and hooks run on it; check yours with `python3 --version`.
- [jq](https://jqlang.org/), which the RFC and best-practices skills use to read their helper scripts' output. See [Requirements](../installation.md#requirements).
- An empty (or near-empty) project directory where you can experiment. Make it a git repository (`git init`) and commit what is in it: `/bytewyrd:scaffold --apply` refuses a dirty working tree.

Optional — nothing checks for these at session start:

- The Exa MCP server (web search) and Firefox MCP (UI verification).
- The [GitHub CLI](https://cli.github.com/) (`gh`).

The project needs a GitHub remote named `origin` for Steps 4 and 5: an RFC is accepted by merging its pull request, and `/rfc-implement` opens a pull request with the GitHub MCP server.

## Step 1 — Install the plugin

From any terminal:

```bash
claude plugin marketplace add anthropics/claude-plugins-official
claude plugin marketplace add bytewyrd/claude-bytewyrd
claude plugin install bytewyrd@bytewyrd
claude plugin install github@claude-plugins-official
claude plugin install context7@claude-plugins-official
claude plugin install code-review@claude-plugins-official
claude plugin install superpowers@claude-plugins-official
```

The `claude plugin` commands never register the official marketplace on their own, so that command comes first. bytewyrd depends on `github`, `context7`, `code-review` and `superpowers` from it, and Claude Code doesn't load bytewyrd unless all four are installed and enabled. The last four commands install them explicitly, so that updates keep them resolved.

Restart Claude Code if it is already running. The plugin is now available in every project you open. See [Installation](../installation.md) for project scope, following a branch or tag, and upgrading from 0.2.x.

## Step 2 — Seed your project

Open Claude Code in your project directory. In the session, run:

```
/bytewyrd:scaffold
```

This is a dry run: it lists what it would create and writes nothing. It asks you no questions, and the project name comes from your repository. It prints something like:

```
bytewyrd scaffold: /path/to/myapp
would create  AGENTS.md
would create  CLAUDE.md
would create  .github/PULL_REQUEST_TEMPLATE.md
would create  .github/workflows/ci.yml
dry run: 4 to create, 0 skipped; re-run with --apply to write
```

When the list looks right, write the files:

```
/bytewyrd:scaffold --apply
```

`--apply` refuses to run on a dirty working tree (it exits with code 3), so commit or stash your work first, or add `--allow-dirty`. It creates only the files that are missing and skips any that exist:

- `AGENTS.md` — guidance for people and coding agents: the project name, the languages scaffold found with their build and test commands, and links to the RFC process and the plugin's always-on rules.
- `CLAUDE.md` — imports `@AGENTS.md` and adds Claude Code specifics, including the plugin install commands for new collaborators.
- `.github/PULL_REQUEST_TEMPLATE.md` — a pull request template.
- `.github/workflows/ci.yml` — one job per language it found, each calling the plugin's reusable workflow at a pinned commit, or a no-op job when it found none.

Each file starts with a stamp line that names its template and the plugin commit. Review and commit them: from then on they belong to your project, and the plugin never edits them. After a plugin update, `/bytewyrd:drift` shows which of them differ from the new templates. It only reports; you decide what to change. See [Seed and check a repository with scaffold and drift](../how-to/scaffold-and-drift.md) for the details.

Nothing else is seeded. The RFC process and the best-practices library stay in the plugin as the `rfc-process` and `best-practices` skills, which Claude reads at runtime, so your project keeps no copy of them.

## Step 3 — Author your first RFC

RFCs live in `docs/rfcs/`, and a repository opts in to the RFC process by having that directory. Create it before your first RFC: `mkdir -p docs/rfcs`.

Pick a small, concrete change you actually want to make to your project. RFCs work best for design decisions, not trivial cleanup. Examples that fit:

- "Add a `/release` skill that automates version bumps."
- "Replace direct `fetch` calls in the codebase with a typed client."
- "Adopt a daily-cron job to prune stale branches."

In your session, run:

```
/rfc-new <one-line description of your idea>
```

The skill asks which model should draft the RFC (choose Opus), creates a date-based RFC file in `docs/rfcs/YYYY-MM-DD-<slug>.md`, and spawns the `rfc-architect` subagent to write it, with research via Context7 and Exa. When the agent reaches a question it can't answer from your description and the code, the skill asks you, up to four questions at a time. Then independent reviewers read the RFC: a cold reader that sees only its text, a fact and design checker, and the security reviewer if the RFC has a Security section. Confirmed errors are fixed, and any remaining design concern comes back to you as a question.

When it finishes, the skill tells you what the review fixed and which questions, if any, are still open.

If you have rough ideas you want to capture without writing a full RFC, use `/rfc-braindump <idea>` first. Entries go into `docs/rfc-braindump.md`, and `/rfc-new` without a description offers them.

## Step 4 — Revise and accept the RFC

Read the RFC. It has six sections: Summary, Why, Proposed solution, Open questions, Acceptance criteria and Decision log. It describes the design, not the steps to build it; the plan comes later.

**Targeted feedback — `/rfc-read-feedback`**

Add `FEEDBACK:` comments directly in the file, each on a line of its own just below the text it is about:

```markdown
## Proposed solution

The skill will write directly to the main skill file.
FEEDBACK: This couples two concerns. Split the helper into its own module.
```

Then run:

```
/rfc-read-feedback
```

`rfc-architect` addresses every `FEEDBACK:` comment, removes the markers, and records each change in the decision log. Repeat this as many times as you need.

**Another review — `/rfc-review`**

After a large change, run the review again:

```
/rfc-review
```

**Accept — merge the pull request**

Commit the RFC on a branch and open a pull request for it. While the pull request is open, the RFC is a draft. When Open questions holds only `None.` and you are satisfied, merge the pull request. Merging accepts the RFC: the file was written with status `Accepted`, and that status takes effect on the default branch. No other step is needed. Agents never merge an RFC's pull request.

## Step 5 — Implement the RFC

Start a new branch from the updated default branch, then run:

```
/rfc-implement
```

The skill checks that the RFC is accepted on the default branch and has no open question or `FEEDBACK:` comment left. It then writes a plan with superpowers' `writing-plans` skill, saves it as `docs/rfcs/<rfc-id>.plan.md`, and shows it to you with the acceptance criteria it covers. Approve the plan, and choose whether separate agents or the current session carries it out.

From there the agents work on their own until a pull request is open. They stop and ask you only if the work would contradict the RFC, or before an irreversible or security-sensitive action. At the end the skill runs `/docs-review` on the branch's changes, opens the pull request, and records it in the RFC's `implemented_by` field. If the plan covered every acceptance criterion, it also sets the RFC's status to `Implemented`. Both take effect when you merge the pull request.

If the work shows that the design has to change, the RFC is changed in a pull request of its own, an amendment, which you accept by merging it. To retire an accepted RFC that won't be built, run:

```
/rfc-drop <rfc> <reason>
```

## What to do next

You now have the full loop. Here is the rest of the skill surface, organized by when you'll reach for each one.

**Capture ideas early**

- `/rfc-braindump <idea>` — log a rough idea to `docs/rfc-braindump.md` without authoring a full RFC. Useful when you're not ready to commit to a design.

**Track in-flight work**

- `/rfc-summary` — list accepted RFCs that aren't implemented, RFCs that need a decision, and drafts in open pull requests. Read-only, runs inline.

**Maintain code quality**

- `/refactor <scope>` — deliberate phased refactor with characterization tests, approval gate, and one commit per step. Run this before extending code that has thin test coverage so the upcoming feature has a clean place to land.

**Keep docs in sync**

- `/docs-review <scope>` — audit `docs/guide/**` and `README.md` for drift (broken examples, stale references, workflow changes). `/rfc-implement` runs it on the branch's changes, and Claude runs it once a change is implemented; run it yourself with an RFC identifier, a path, `branch` or `all` as the scope.

**Capture learnings**

- `/best-practices-record <one-line lesson>` — capture a single cross-project lesson immediately into `~/.claude/BEST_PRACTICES.md`.
- `/best-practices-extract` — at the end of a meaningful session, surface non-obvious learnings to `docs/BEST_PRACTICES.md` and optionally promote portable ones globally.

**Housekeeping**

- `/git-branch-cleanup` — prune stale local branches (no remote, merged PRs, abandoned remotes) and clean up orphaned worktrees.
- `/bytewyrd:drift` — run it after the plugin updates. It is read-only: it compares the files `/bytewyrd:scaffold` seeded with the plugin's current templates and lists anything out of date, plus anything 0.2.x left behind, each with a one-line fix for you to review and run.

For task-specific recipes, see the [how-to guides](../how-to). For the full skill and agent surface, see the [reference section](../reference).
