# Skills reference

Every slash-command skill exported by the `claude-bytewyrd` plugin. Each row's description comes from the skill's own `SKILL.md` frontmatter — to update an entry, edit the source skill file, not this page.

Skills can be invoked as `/skill-name` (or `/bytewyrd:skill-name` when there's a naming collision with another plugin).

| Skill | Description |
|-------|-------------|
| `/best-practices` | Curated best practices per stack, one reference file each: general (pitfalls, workflow, Claude Code, code design and style, architecture, testing, documentation, security and error handling), go, js-ts, python, rust, svelte, ruby, rails, k8s-cue and terraform. Read `general` and the files for the stacks a task touches before designing, writing or reviewing code in them. |
| `/best-practices-extract` | Use at the end of a meaningful session to extract non-obvious learnings into the project's `docs/BEST_PRACTICES.md`. Generalizable entries can optionally be promoted to the global cross-project pool (`~/.claude/BEST_PRACTICES.md`) via a single bulk-checkbox prompt in the same approval flow. |
| `/best-practices-record` | Use when the user wants to capture a single best practice into the global cross-project pool at `~/.claude/BEST_PRACTICES.md` — typically after seeing a pattern repeat across projects. |
| `/docs-review` | Run a scoped documentation review against the codebase. Spawns the `docs-agent` subagent on Sonnet with a six-phase protocol that audits `docs/guide/**` and `README.md` for drift (broken examples, stale references, workflow drift) and coverage gaps against the current code, fixes what it may with one commit per fix, and reports the rest. There is no approval step. With `--auto`, which Claude passes when it starts the skill itself, it checks only the branch's changes, edits only `docs/guide/**`, and runs only where `docs/guide/` holds Markdown pages. |
| `/drift` | Read-only drift check for a bytewyrd repo. Compares scaffold's seed files with the plugin's current templates and lists leftover 0.2.x artifacts with one-line fixes. Never edits files. |
| `/git-branch-cleanup` | Clean up, prune, or delete stale git branches — local branches with no remote, branches for merged PRs, abandoned remote branches, and worktrees for deleted branches. |
| `/refactor` | Run a deliberate refactoring pass on a scoped set of files. Spawns the `refactoring-specialist` subagent on Opus with `max` effort and a six-phase protocol (pre-flight → analyze → characterization tests → plan → approval gate → apply → report). Not for tiny renames. |
| `/rfc-braindump` | Capture a quick RFC idea or potential RFC candidate without creating a full RFC. |
| `/rfc-drop` | Drop an accepted RFC that will not be implemented, or that another RFC has replaced. Sets the status to Dropped, records the reason, and opens a pull request. Refuses an RFC that is implemented. |
| `/rfc-implement` | Implement an accepted RFC, only when the user asks for it. Checks the RFC with `rfc-preflight`, plans it with `superpowers:writing-plans`, has the developer approve the plan, carries it out with superpowers, and ends with a pull request that records the decisions made during the run. |
| `/rfc-new` | Create a new RFC. Generates a date-based identifier, creates the file from the template, spawns `rfc-architect` to write it, asks the user the RFC's open questions, runs the review that `/rfc-review` describes, and presents the finished RFC, whose pull request accepts it when merged. |
| `/rfc-process` | The RFC process for Bytewyrd repositories, which opt in with a `docs/rfcs/` directory: when a change needs an RFC, the lifecycle (a draft is an open pull request, merging accepts it, then Implemented or Dropped), the file format and required frontmatter, the headings an RFC has, how it is reviewed, implemented from a plan, changed and dropped, the agent rules and the `rfc-*` skills. Read it before writing, reviewing, changing or implementing an RFC. |
| `/rfc-read-feedback` | Address inline `FEEDBACK:` comments that humans have added to an RFC file. Spawns `rfc-architect` to address each comment, remove the markers, log each change in the decision log and check the result against the `rfc-process` rules. |
| `/rfc-review` | Review an RFC: a cold reader with only the RFC's text, a fact and design checker, the security reviewer when the RFC has a Security section, and up to two domain specialists the author chooses, all in parallel. Confirmed errors and unclear text are fixed, wrong findings are discarded with a reason, and the remaining design concerns are asked as open questions. `/rfc-new` runs the same review on a new RFC. |
| `/rfc-summary` | List the RFCs still in flight, read from the remote's default branch and the open pull requests: accepted RFCs not yet implemented, RFCs that need a decision, and drafts in open pull requests, with counts of the implemented and dropped ones. Read-only, runs inline (no agent spawn). |
| `/scaffold` | Seeds a bytewyrd repo with `AGENTS.md`, `CLAUDE.md`, a PR template and a CI workflow, each only if missing. Dry run unless `--apply`. |

`/rfc-process` and `/best-practices` are reference skills: Claude reads their `references/` files from the plugin when it needs them, so a project keeps no copy. `/scaffold` and `/drift` run `scripts/bw`.

## How skills are discovered

The Claude Code plugin system reads `skills/<name>/SKILL.md` at the plugin root and exposes each one as `/skill-name`. The skill body is the prompt the main agent reads when the skill is invoked. Some skills spawn specialist subagents (see the [Agents reference](agents.md)); others run inline against the main agent.

To author a new skill, see [Add a new skill to the plugin](../contributing/add-a-skill.md).
