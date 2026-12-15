# RFC workflow: skill command reference

The plugin ships seven skills for the RFC lifecycle, from recording an idea to implementing or dropping an RFC. Each section below is a task recipe: one skill, one job.

For the RFC process itself (when to write an RFC, what it contains, how review and acceptance work), see [Use the RFC process](rfc-process.md).

---

## Capture a quick idea

**Skill:** `/rfc-braindump <idea>`

Use this when you have an idea that isn't ready for a full RFC. The skill has an Opus agent turn your idea into a short paragraph and appends it to `docs/rfc-braindump.md`.

Nothing is designed at this stage. Ideas stay there until you promote one with `/rfc-new`.

```
/bytewyrd:rfc-braindump Add a --json flag to the drift skill so teams can parse its findings
```

The skill asks one clarifying question if your idea is too vague, then confirms the entry it added.

---

## Create a new RFC

**Skill:** `/rfc-new <description>`

Creates a new RFC, has the drafting agent write it, asks you the questions it can't answer, reviews it and presents it to you.

If you don't pass a description, the skill lists the entries in `docs/rfc-braindump.md` so you can promote one.

```
/bytewyrd:rfc-new Add a --json flag to the drift skill
```

What happens:

1. The skill asks which model drafts the RFC: Opus, the default, or Claude Fable 5 for an unusually hard RFC.
2. A dated file is created at `docs/rfcs/YYYY-MM-DD-<kebab-title>.md`, with status `Accepted`. The status takes effect only when the RFC's pull request is merged.
3. The `rfc-architect` agent writes the RFC from your description and the project's context. Questions it can't answer go under Open questions, and the skill asks you them, up to four at a time.
4. The review runs, as `/rfc-review` describes below.
5. The skill tells you what the review fixed, which findings it discarded and why, and which questions are still open.

The skill doesn't commit. Commit the RFC on a branch and open a pull request for it. Merging that pull request accepts the RFC.

---

## Review an RFC again

**Skill:** `/rfc-review [RFC]`

Runs the same review `/rfc-new` runs: a cold reader that sees only the RFC's text, a fact and design checker, the security reviewer when the RFC has a Security section, and up to two domain specialists you choose, each with a specific question. They run in parallel.

```
/bytewyrd:rfc-review 2026-05-10-my-rfc
```

The session checks each finding against its evidence. Confirmed errors and unclear text are fixed by the drafting agent, wrong findings are discarded with a one-line reason, and each remaining design concern is asked as an open question. Findings aren't counted or voted on.

Use it after a large change to an RFC. The skill doesn't commit. On an accepted RFC, the changes are an amendment and go in a pull request of their own.

---

## Incorporate inline feedback comments

**Skill:** `/rfc-read-feedback [RFC]`

Add `FEEDBACK:` comments directly in the RFC file, then run this skill. The `rfc-architect` agent addresses each comment, removes the markers, records each change in the decision log, and checks the result against the RFC writing rules.

Format for an inline feedback comment:

```markdown
## Proposed solution

The new flag prints every finding as one JSON object.
FEEDBACK: Say what the exit code is when --json is given and there are no findings.
```

Then run:

```
/bytewyrd:rfc-read-feedback 2026-05-10-my-rfc
```

The skill finds the RFC by name or date prefix, or takes the most recently changed RFC if no argument is given. It doesn't change the status and doesn't commit.

---

## Implement an RFC

**Skill:** `/rfc-implement [RFC]`

Implements an accepted RFC. Ask Claude to implement an RFC, or run the skill yourself; Claude doesn't start it on its own initiative. Run it on a feature branch: on the default branch it stops and prints the command that creates a worktree.

```
/bytewyrd:rfc-implement 2026-05-10-my-rfc
```

The skill:

1. Runs `bw rfc-preflight`, which checks that the RFC is accepted on the remote's default branch, that your branch has the same text of it, that Open questions holds only `None.`, and that no `FEEDBACK:` comment remains. It doesn't continue while any check fails.
2. Writes a plan with `superpowers:writing-plans`, with the RFC as its spec, and saves it as `docs/rfcs/<rfc-id>.plan.md`, or `<rfc-id>.<n>.plan.md` for a later plan.
3. Shows you the plan and which acceptance criteria it covers, and asks you to approve it and to choose whether separate agents (`superpowers:subagent-driven-development`) or the current session (`superpowers:executing-plans`) carries it out.
4. Carries out the plan. The agents stop only if a task would contradict the RFC, or for an irreversible, security-sensitive or out-of-checkout action, or a plan too broken to follow.
5. Records the decisions made during the run in the plan file, has the security reviewer compare the code with the RFC's Security section when there is one, runs `/docs-review --auto`, pushes the branch and opens the pull request.
6. Adds the pull request to the RFC's `implemented_by` field, and sets the status to `Implemented` when no acceptance criterion remains. Both take effect when you merge the pull request.

The skill pushes only the feature branch, never force-pushes, and never merges.

---

## Track RFCs in flight

**Skill:** `/rfc-summary`

Lists, from the remote's default branch and the open pull requests:

- accepted RFCs that aren't implemented, with "partly implemented (N pull requests)" when some work has merged;
- RFCs that need a decision: older RFCs that still store `Draft` on the default branch;
- drafts in open pull requests, read with the GitHub MCP server;
- counts of the implemented and dropped RFCs.

```
/bytewyrd:rfc-summary
```

No arguments. Read-only: no files are changed. If the GitHub MCP server is unavailable, the list of drafts says so and the rest is shown.

---

## Drop an RFC

**Skill:** `/rfc-drop [RFC] [reason]`

Marks an accepted RFC as `Dropped`, records the reason, and opens a pull request for the change. Run it on a feature branch. Dropped RFCs are a permanent record: files are never deleted, and identifiers are never reused.

```
/bytewyrd:rfc-drop 2026-05-10-my-rfc "Superseded by RFC 2026-06-01-better-approach."
```

When another RFC replaces this one, the reason names it. An `Implemented` RFC can't be dropped. A draft that you no longer want isn't dropped: close its pull request without merging.

---

## Related

- [Use the RFC process](rfc-process.md): when to write an RFC, what a good one contains, and how review and acceptance work.
- [The `rfc-process` reference](../../../skills/rfc-process/references/rfc-process.md): the full rules.
