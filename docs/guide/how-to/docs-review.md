# Run a documentation review

`/docs-review` audits `docs/guide/**` and `README.md` against the current codebase and finds broken examples, stale references, workflow drift and coverage gaps. It fixes what it may, one commit per fix, and reports the rest. There is no approval step: the review runs from start to finish and the report lists the plan, the fixes with their commits, and everything it didn't fix.

Run it on a feature branch. On the default branch it stops and prints the command that creates a worktree.

---

## When it runs

**Automatically, once a change is implemented.** In a repository whose `docs/guide/` holds Markdown pages, the plugin's always-on rules tell Claude to run `/docs-review --auto` on the branch's changes once a change is implemented, before its pull request is ready to merge. `/rfc-implement` does the same before it opens its pull request. You don't need to ask.

**When you start it yourself**, for example:

- **Before a release**, to sweep `docs/guide/**` for broken examples or stale references.
- **When the docs-agent has improved**, after a plugin update that changes it, to re-audit the existing docs with the updated checks.
- **When a user reports a broken tutorial or missing flag**, to run a scoped review against the affected area rather than editing by hand.

---

## Automatic mode

With `--auto`, which Claude passes whenever it starts the skill itself:

- the scope is the files the branch changed, compared with the remote's default branch; anything after `--auto` is context for the review and doesn't change the scope;
- only files under `docs/guide/` are edited;
- problems in `README.md`, and pages that should exist but don't, are reported without being changed or created;
- if `docs/guide/` holds no Markdown pages, the skill prints `No guide in docs/guide/; nothing to review.` and ends;
- Claude asks you no questions, apart from the name of the default branch when the clone doesn't record it.

```
/bytewyrd:docs-review --auto
```

---

## Scope hint syntax

When you start the review yourself, pass a scope hint to limit it to a relevant slice of the docs:

```
/bytewyrd:docs-review 2026-05-10-my-rfc
```

The scope hint can be:

| Form | What it does |
|------|-------------|
| RFC identifier (`2026-05-10-my-rfc`) | Audits docs that mention the files named in the RFC's plans (`docs/rfcs/<rfc-id>.plan.md` and `<rfc-id>.<n>.plan.md`), or the areas its Proposed solution names when it has no plan yet. An older RFC uses the table of files in it. |
| A path (`docs/guide/tutorials/`, `src/auth/`) | Audits docs under that path, or docs that reference that source area |
| Free-text description (`the refactor skill`, `session-start hooks`) | Greps for matching files in both `docs/guide/` and the codebase |
| `branch` | The files this branch changed, compared with the remote's default branch |
| `all` | Full audit of `docs/guide/**` against the entire project tree |

If you give no scope, the skill asks for one. A review you start yourself may also fix `README.md` and create missing pages under `docs/guide/`.

You can also include non-obvious context in the hint:

```
/bytewyrd:docs-review 2026-05-10-my-rfc — this RFC removed the --legacy-flag; any doc still mentioning it is stale and should be updated, not preserved
```

The docs-agent subagent does not see the parent conversation, so include anything it needs to know in the scope hint.

---

## How to read the report

The agent resolves the scope, audits the docs, writes a numbered plan, applies the fixes the mode allows, and returns a report. Each plan item says whether it was fixed or reported only, and why. Example:

```
Documentation review complete.

Mode: user-started
Plan:
1. broken-example: inline code block references missing function
   File: docs/guide/tutorials/getting-started.md (line 45)
   Current: `install_plugin()` called without import
   Should be: `from bytewyrd import install_plugin` on line 44
   Action: fix
   Risk: low

2. stale-reference: /rfc-update skill no longer exists
   File: docs/guide/how-to/rfc-workflow.md (line 12)
   Current: mentions /rfc-update for updating an RFC
   Should be: remove; the current workflow uses /rfc-read-feedback
   Action: fix
   Risk: low
Findings fixed: 1 (a1b2c3d), 2 (e4f5a6b)
Findings not fixed: none
```

A finding is reported without a fix when the mode doesn't allow it, when it is ambiguous (the report gives both interpretations), or when the fix turned out larger than planned. Review the commits like any other change; each one can be reverted on its own.

---

## Severity levels

| Severity | Meaning |
|----------|---------|
| `broken-example` | A symbol in a code block (function name, flag, env var) does not exist in the codebase |
| `stale-reference` | A skill, agent, file path, or relative link mentioned in prose points to something that no longer exists |
| `workflow-drift` | The steps described in a how-to guide or tutorial no longer match the actual skill workflow |
| `coverage-gap` | A feature, skill, or workflow that should have user-facing docs does not |

---

## What docs-review will not touch

The review is strictly scoped to `docs/guide/**` and `README.md`. It never modifies:

| File | Owner |
|------|-------|
| `docs/ARCHITECTURE.md` | Agent that made the structural change |
| `docs/CONTRIBUTING.md` | Agent that changed the dev workflow |
| `docs/BEST_PRACTICES.md` | `/best-practices-extract` |
| `docs/project-brief.md` | The project's maintainers |
| `docs/rfcs/**` | RFC lifecycle skills (`/rfc-new`, `/rfc-implement`, etc.) |
| `docs/rfc-braindump.md` | `/rfc-braindump` |

If a finding seems to require editing one of these files, the report will say so and recommend the appropriate skill or agent instead.

---

## Related

- [Reference: Hooks](../reference/hooks.md) — the always-on rules, whose docs convention has Claude run `/docs-review --auto` once a change is implemented.
- [Reference: Skills](../reference/skills.md) — full skill description for `/docs-review`.
