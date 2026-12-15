<div align="center">
  <h1>
    <img src="docs/icon.svg" alt="" width="56" height="56" align="absmiddle"/>
    &nbsp;claude-bytewyrd
  </h1>
  <p>Opinionated Claude Code workflow — RFC-driven development, specialist agents, and best-practices capture, ready to install in any project</p>
  <code>
claude plugin marketplace add anthropics/claude-plugins-official
claude plugin marketplace add bytewyrd/claude-bytewyrd
claude plugin install bytewyrd@bytewyrd
claude plugin install github@claude-plugins-official
claude plugin install context7@claude-plugins-official
claude plugin install code-review@claude-plugins-official
claude plugin install superpowers@claude-plugins-official
/bytewyrd:scaffold
  </code>
</div>

---

A Claude Code plugin that wires up a complete, opinionated development workflow — slash-command skills, 50 specialist agents, an RFC-driven design process, and cross-session best-practices tracking — into any project with a single command. Built by Bytewyrd for its own projects; the conventions are generic enough that any team can adopt them.

Install once. Run `/bytewyrd:scaffold`. Everything else follows.

## What you get

**16 skills** covering the full development lifecycle — from project setup to design review to deliberate refactoring. Fourteen are commands you run; `rfc-process` and `best-practices` are reference skills that Claude reads from the plugin when it needs them.

**50 specialist agents** — each with a focused role, curated tool list, and right-sized model. Backend, frontend, DevOps, database, security, and architecture. Claude delegates to the right one automatically.

**RFC-driven design.** `/rfc-new` researches, drafts and has independent agents review an RFC. Merging the RFC's pull request accepts it. `/rfc-implement` plans the work with superpowers, builds it and opens a pull request. Each RFC's decision log records why the design is the way it is.

**Best-practices capture.** `/best-practices-record` saves a session learning. `/best-practices-extract` surfaces everything non-obvious from a session. Vetted learnings are promoted into the plugin's `best-practices` skill, which every project reads.

**Always-on rules.** A session-start hook adds six short workflow conventions to every session: evidence before assertions, the user makes the decisions, RFCs for design, Conventional Commits with merge-only integration, the user starts long-running processes, and a docs review once a change is implemented.

## Workflow

```
 Bootstrap             Design                        Ship
 ─────────────         ────────────────────────      ────────────────────
 /bytewyrd:scaffold    /rfc-new <idea>               /rfc-implement
 /bytewyrd:drift       /rfc-braindump <quick idea>
                       /rfc-read-feedback            Plans the RFC with
 Seeds, once:          /rfc-review                   superpowers, builds
  · AGENTS.md                                        it, runs /docs-review
  · CLAUDE.md          Merge the RFC's pull          and opens a pull
  · PR template        request to accept it.         request.
  · CI workflow

 Between sessions                   Maintenance
 ────────────────────────────────   ───────────────────────────────
 /best-practices-record <note>      /refactor <scope>
 /best-practices-extract            /git-branch-cleanup
```

## Why

**Consistency.** Every project that runs `/bytewyrd:scaffold` gets the same `AGENTS.md`, `CLAUDE.md`, PR template, and CI workflow, and every project reads the same RFC process and best practices from the plugin's skills. `/bytewyrd:drift` reports when a seeded file falls behind the plugin's templates. No copy-paste, no configuration drift.

**Design before build.** RFCs are written by `rfc-architect` (Opus), reviewed by independent agents, and accepted by a person, who merges the RFC's pull request, before any implementation starts. Architectural decisions are explicit, documented, and auditable.

**Learning compounds.** Best practices captured in one project flow to future ones through the plugin's `best-practices` skill. The workflow gets smarter over time without manual curation.

**Right model for each task.** Agent definitions specify the cheapest model that fits the task — `haiku` for lookups, `sonnet` for implementation, `opus` for architecture. Cost is a first-class concern.

**Promote-through-production.** This repository is a live instance of its own workflow. Changes are validated here before being distributed to other projects. You get patterns that have run in anger, not designed in theory.

## Getting started

```bash
# Add the official marketplace first (the claude plugin commands never register it),
# then bytewyrd's, then install the plugin and its four dependencies (user scope by default)
claude plugin marketplace add anthropics/claude-plugins-official
claude plugin marketplace add bytewyrd/claude-bytewyrd
claude plugin install bytewyrd@bytewyrd
claude plugin install github@claude-plugins-official
claude plugin install context7@claude-plugins-official
claude plugin install code-review@claude-plugins-official
claude plugin install superpowers@claude-plugins-official

# Or: project scope. This records the plugin in the repository's .claude/settings.json,
# but each collaborator still runs the command once per clone
claude plugin install bytewyrd@bytewyrd --scope project
```

The plugin's commands need Python 3.11 or newer, on your `PATH` or in `BYTEWYRD_PYTHON`. They no longer need bash. See [docs/guide/installation.md](docs/guide/installation.md) for the requirements, for upgrading from 0.2.x and for upgrading to design-only RFCs, and its [team-wide enforcement](docs/guide/installation.md#team-wide-enforcement-optional) section for setting up a repository for a team.

Then in any Claude Code session:

```
/bytewyrd:scaffold           # a dry run: lists what it would create
/bytewyrd:scaffold --apply   # writes it
```

`AGENTS.md`, a `CLAUDE.md` that imports it, a PR template, and a CI workflow are created, each only if missing. `/bytewyrd:drift` later checks them against the plugin's current templates.

## Skills

| Skill | What it does |
|-------|-------------|
| `/scaffold` | Seed a repository with `AGENTS.md`, `CLAUDE.md`, a PR template, and a CI workflow, each only if missing (dry run unless `--apply`) |
| `/drift` | Read-only check of the seeded files against the plugin's current templates, plus leftover 0.2.x artifacts, with one-line fixes |
| `/rfc-new` | Research, draft, and multi-agent-review a new RFC |
| `/rfc-braindump` | Capture a quick RFC candidate without full authoring |
| `/rfc-implement` | Plan an accepted RFC with superpowers, carry out the plan, and open a pull request |
| `/rfc-read-feedback` | Incorporate inline `FEEDBACK:` comments from reviewers |
| `/rfc-review` | Review an RFC again with a cold reader, a fact and design checker, and the reviewers it calls for |
| `/rfc-summary` | List accepted RFCs not yet implemented, RFCs that need a decision, and drafts in open pull requests |
| `/rfc-drop` | Drop an accepted RFC and record the reason, in a pull request |
| `/rfc-process` | The RFC process itself, read by Claude from the plugin; a `docs/rfcs/` directory opts a repository in |
| `/best-practices` | Curated practices per stack, read by Claude from the plugin when it designs, writes, or reviews code |
| `/best-practices-record` | Capture a session learning |
| `/best-practices-extract` | Extract all non-obvious learnings from a session |
| `/docs-review` | Audit `docs/guide/**` and `README.md` for drift and fix it; Claude runs it with `--auto` once a change is implemented |
| `/refactor` | Deliberate phased refactor (Opus, with approval gate) |
| `/git-branch-cleanup` | Prune stale branches and associated worktrees |

## Agents

50 specialist agents across every engineering domain. Claude picks the right one automatically based on the task; you can also request one by name.

<details>
<summary>Full agent list</summary>

| Agent | Role |
|-------|------|
| `rfc-architect` | RFC drafting, research, and later changes |
| `rfc-cold-reader` | Reads only an RFC's text and reports what it couldn't follow |
| `rfc-checker` | Checks an RFC's facts and design |
| `feature-engineer` | Feature implementation outside RFCs, TDD |
| `code-reviewer` | Security, correctness, conventions |
| `refactoring-specialist` | Safe phased refactoring with characterization tests |
| `debugger` | Root cause analysis, systematic diagnosis |
| `backend-developer` | APIs, microservices, server-side logic |
| `frontend-developer` | React, UI components, accessibility |
| `fullstack-developer` | End-to-end feature ownership |
| `devops-engineer` | CI/CD, containers, infrastructure automation |
| `cloud-architect` | Multi-cloud strategy, scalable systems |
| `kubernetes-specialist` | Cluster management, production deployments |
| `database-administrator` | PostgreSQL, MySQL, MongoDB, Redis — operations |
| `database-optimizer` | Query tuning, index strategy, execution plans |
| `security-engineer` | DevSecOps, vulnerability management |
| `performance-engineer` | Profiling, load testing, bottleneck analysis |
| `sre-engineer` | SLOs, reliability engineering, toil reduction |
| `documentation-writer` | Developer docs, API references, guides |
| `typescript-pro` | Advanced type system, full-stack TS |
| `python-pro` | Modern Python 3.11+, async, type safety |
| `rust-engineer` | Systems programming, memory safety |
| `golang-pro` | Idiomatic Go, high-performance services |
| `rails-expert` | Rails 7+, Hotwire, convention-over-configuration |
| `nextjs-developer` | Next.js 14+, App Router, server components |
| `react-specialist` | React 18+, advanced hooks, performance |
| `llm-architect` | LLM system design, fine-tuning, serving |
| `mcp-developer` | Model Context Protocol servers and clients |
| `prompt-engineer` | Prompt architecture, evaluation, optimization |
| + 21 more | See [`agents/`](agents/) |

</details>

## Documentation

- [User Guide](docs/guide/index.md) — tutorials, how-to guides, reference, and contributor docs
- [Installation](docs/guide/installation.md) — how to install and configure the plugin
- [Architecture](docs/ARCHITECTURE.md) — how the plugin is built and key design decisions
- [Contributing](docs/CONTRIBUTING.md) — development workflow and conventions
- [RFC Process](skills/rfc-process/references/rfc-process.md) — the design-first workflow (the `rfc-process` skill)
- [Best Practices](docs/BEST_PRACTICES.md) — accumulated session learnings

## License

This plugin is licensed under the [Apache License 2.0](LICENSE). Material derived from third-party projects keeps its own license; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

<!--
README audience: users — people who want to use or run this project.
Update this file when:
  - The install command changes (it is currently `claude plugin install`)
  - The product's value proposition or top-level workflow changes
  - Skills are added or removed
  - A new section is added to the Documentation list

Do NOT expand this into full documentation.
Detailed user docs go in docs/guide/.
Dev docs (workflow, architecture, learnings) go in docs/.
Build/test commands belong in CONTRIBUTING.md, not here.
-->
