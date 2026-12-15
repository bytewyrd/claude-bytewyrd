# claude-bytewyrd User Guide

This guide is for people who *use* the `claude-bytewyrd` plugin in their projects — and for people who want to contribute to the plugin itself.

If you are looking for the plugin's internal design or developer workflow, see [`docs/ARCHITECTURE.md`](../ARCHITECTURE.md) and [`docs/CONTRIBUTING.md`](../CONTRIBUTING.md) instead — those serve plugin maintainers, not consumers.

## Where to start

This guide is organized using the [Diátaxis](https://diataxis.fr/) framework. Pick the section that matches what you want to do right now:

### Tutorials — *learn by doing*

Step-by-step lessons that take you from zero to a working result. Start here if you are new.

- [Getting started](tutorials/getting-started.md) — install the plugin, run `/bytewyrd:scaffold`, write your first RFC, accept it by merging its pull request, then implement it.

### How-to guides — *recipes for specific tasks*

Task-oriented guides for things you already know you want to do.

- [Install the plugin](installation.md) — install at user or project scope.
- [Seed and check a repository](how-to/scaffold-and-drift.md) — dry-run and apply `/bytewyrd:scaffold`, read the `/bytewyrd:drift` report, and move a repository off 0.2.x.
- [Use the RFC process](how-to/rfc-process.md) — when to write an RFC, what makes a good one, how the review works, and how merging a pull request accepts an RFC.
- [RFC workflow command reference](how-to/rfc-workflow.md) — syntax and behavior for every `/rfc-*` skill.
- [Capture and propagate best practices](how-to/best-practices.md) — `/best-practices-record` vs `/best-practices-extract`, the two-destination flow, and how learnings reach every project.
- [Run a documentation review](how-to/docs-review.md) — scope hints, the automatic mode, severity levels, the report, and what `/docs-review` will not touch.
- [Run a deliberate refactoring pass](how-to/refactor.md) — when to use `/refactor`, the six-phase protocol from your perspective, and when to just edit the file.

### Reference — *look it up*

The full surface of the plugin. Skills and agents, the data behind them.

- [Skills reference](reference/skills.md) — every slash command, sourced from each skill's frontmatter.
- [Agents reference](reference/agents.md) — every specialist agent, sourced from each agent's frontmatter.
- [Hooks reference](reference/hooks.md) — the built-in hook that adds the always-on rules, and its behavior.

### Understanding the plugin — *concepts*

- [Concepts](concepts.md) — the mental model: skills vs. agents, how the hook system works, RFC-first design, the best-practices lifecycle, and how scaffold and drift seed and check a project.

### Contributing to the plugin

If you want to work on the plugin itself — propose changes, add skills, modify agents — start with [contributing.md](contributing.md). It covers plugin anatomy, conventions, and the extension points you'll touch most often, including how to [add a new skill](contributing/add-a-skill.md) and how to [add a new agent](contributing/add-an-agent.md).

For the narrow dev-workflow ops (clone, install locally, commit conventions, quality gate), see [`docs/CONTRIBUTING.md`](../CONTRIBUTING.md) — `contributing.md` here cross-links to it rather than duplicating.
