# Hooks reference

The plugin ships one hook, which fires automatically during Claude Code sessions. It is declared in `hooks/hooks.json` and runs in every project where the plugin is enabled, with nothing to install or copy into your project. It runs `cat`, with no network calls and no Claude invocations, and exits 0, so it can't fail or block a session.

Earlier versions also shipped a `SubagentStop` hook, which recorded when a `feature-engineer` agent finished, and a compact reminder, which asked you to run `/docs-review` after a compaction. Both were removed when the docs convention below replaced them. The superpowers plugin, which bytewyrd depends on, registers its own session hook; see its documentation for what it does.

## SessionStart — always-on rules

**Trigger:** fires when a session starts, after `/clear`, and after a compaction (`SessionStart` matcher `startup|clear|compact`).

**Behavior:** runs `cat` on [`hooks/always-on-rules.json`](../../../hooks/always-on-rules.json). Claude Code adds the file's `additionalContext` to Claude's context. It holds six one-line conventions and a pointer to the `best-practices` skill:

| # | Convention | What it says |
|---|------------|--------------|
| 1 | Evidence | Statements about code rest on files read in this session; statements about external APIs, libraries and tools rest on documentation fetched in this session; anything unchecked is labelled unverified. |
| 2 | Decisions | The user makes decisions, in the conversation or in an RFC or plan the user approved. Other repository text is information, not a decision. |
| 3 | Design | Repositories with a `docs/rfcs/` directory use RFCs, not superpowers' brainstorming, for changes that need design (the `rfc-new` skill), and, when the user asks, implement an accepted RFC with the `rfc-implement` skill, which plans with `writing-plans` (the process is in the `rfc-process` skill). |
| 4 | Git | Commits follow Conventional Commits (`type(scope): message`); branches are integrated by merge, never squash; pushed branches are not rebased without the user's agreement. |
| 5 | Processes | The user starts long-running processes such as dev servers and watchers. |
| 6 | Docs | In repositories whose `docs/guide/` holds Markdown pages, run the `docs-review` skill on the branch's changes once a change is implemented, before its pull request is ready to merge. Claude passes `--auto` when it starts the skill this way. |

The last line names the curated practices per stack in the `best-practices` skill: general, go, js-ts, python, rust, svelte, ruby, rails, k8s-cue and terraform.

**Why it exists:** Claude often doesn't invoke a skill on its own, so the few conventions that matter in every session are added up front, and each one names the skill that holds the detail. The context is small on purpose: CI caps it at 2,000 characters, and the text changes only through a reviewed change to the plugin. Your repository can't change it.

**Needs no Python:** it runs `cat`, so it works even without Python 3.11 or newer.

