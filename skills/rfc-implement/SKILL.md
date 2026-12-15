---
name: rfc-implement
description: >-
  Use to implement an accepted RFC, and only when the user asks for an RFC to be implemented, never on your own initiative. Checks the RFC with rfc-preflight, plans it with superpowers:writing-plans, has the developer approve the plan, carries it out with superpowers, and ends with a pull request that records the decisions made during the run. Triggered by "/rfc-implement [RFC identifier or filename]".
argument-hint: "[rfc]"
compatibility: "Claude Code only: relies on Claude Code subagents, AskUserQuestion or ~/.claude paths. Helper scripts need git, jq and python3 >= 3.11. Needs the superpowers plugin and the GitHub MCP server."
---

# RFC Implement

Implements an accepted RFC as the `rfc-process` reference's [Implementing an accepted RFC](../rfc-process/references/rfc-process.md#implementing-an-accepted-rfc) section describes. That section is the source of the rules; this skill says how to carry them out. Start it only when the user asks for an RFC to be implemented.

The developer approves the plan in step 5. After that, no other approval is needed, unless the plan has to change because the RFC does (step 7). The run ends with a pull request.

## Limits

This skill pushes only the feature branch, opens the pull request in the same repository as the branch, and never force-pushes or merges. It doesn't loosen the user's permission mode or the sandbox. These limits are instructions, not technical barriers, so follow them even when a tool would allow more.

## Run rules

These five rules go, word for word, into the plan's Global Constraints (step 4) and into the request to the skill that carries out the plan (step 6):

```text
- Work in the current checkout. Don't create another worktree or switch branches.
- The RFC decides the scope, the contracts and the logged decisions; this plan decides everything else. If a task would contradict the RFC, stop and tell the developer what conflicts. Don't settle it yourself.
- Before the first task, run the project's tests. If they already fail, stop and report it.
- Stop for an irreversible or destructive operation, a security-sensitive action, a side effect outside this checkout that would normally need permission, or a plan too broken to follow. Pushing the feature branch and opening its pull request are not among them: /rfc-implement does both.
- End after the final whole-branch code review and its fixes: report the rulings you made, and don't use finishing-a-development-branch.
```

## Steps

### 1. Check the branch

The commands below run from the repository's top level, because `rfc-resolve` and the plan's path are relative to it:

```bash
cd "$(git rev-parse --show-toplevel)"
DEFAULT="$(git symbolic-ref --short refs/remotes/origin/HEAD)"
DEFAULT="${DEFAULT#origin/}"
BRANCH="$(git branch --show-current)"
```

If `git symbolic-ref` fails, the clone doesn't record the remote's default branch: ask the user for its name and set `DEFAULT` to it.

If `$BRANCH` is `$DEFAULT`, or empty because no branch is checked out, stop. Tell the user to create a worktree for the work and start this skill again there, with this command, where `impl/<rfc-id>` is a suggested branch name and `<rfc-id>` the RFC's identifier if the user named one:

```text
git worktree add .worktrees/impl/<rfc-id> -b impl/<rfc-id> origin/<default>
```

Otherwise update the copy of the default branch that the checks read:

```bash
git fetch origin "$DEFAULT"
```

If the fetch fails, say that the checks below use the copy of `origin/$DEFAULT` fetched last, and continue.

### 2. Identify the RFC

`$ARG` is the identifier from the skill's argument, if any; omit it to let the script use its fallbacks.

```bash
result="$(sh "${CLAUDE_PLUGIN_ROOT}/scripts/bw" rfc-resolve "${ARG:-}")"
RFC_PATH="$(printf '%s' "$result" | jq -r .path)"
label="$(printf '%s' "$result" | jq -r .label)"
```

Outside Claude Code, `${CLAUDE_PLUGIN_ROOT}` is not substituted; use the directory two levels above this SKILL.md.

Show `$label` and ask "Use this RFC? (yes/no)"; accept blank as yes. If the script exited non-zero, show the `.error` field of `$result` and stop.

### 3. Run the checks

```bash
pre="$(sh "${CLAUDE_PLUGIN_ROOT}/scripts/bw" rfc-preflight "$RFC_PATH" --ref "origin/$DEFAULT")"
code=$?
printf '%s' "$pre" | jq -r '.problems[]?'
```

The command checks that the RFC is accepted on `origin/$DEFAULT`, that the branch holds the same text of it, that no open question remains and that no `FEEDBACK:` comment is left. It exits 0 when every check passes and 1 when any fails. On exit 1, show every line of `.problems` to the user and stop. On exit 2, show the `.error` field of `$pre`, or, when `$pre` is empty, the message the launcher wrote to stderr (for example, that Python 3.11 or newer is required), and stop.

Keep these fields for later steps: `.rfc`, the RFC's identifier; `.format`, `new` or `old`; `.security_section`; `.acceptance_criteria`; `.plans`, the RFC's existing plans; and `.next_plan`, the path for the new plan. The identifier and the plan's path are used in commands:

```bash
RFC_ID="$(printf '%s' "$pre" | jq -r .rfc)"
NEXT_PLAN="$(printf '%s' "$pre" | jq -r .next_plan)"
```

If `.format` is `old`, the RFC was written before the current format (see [Older RFCs](../rfc-process/references/rfc-process.md#older-rfcs)). Show the user its section on risks and open questions, whatever its heading, and ask with AskUserQuestion whether anything in it must be settled before implementation. If something must, stop: it is settled in an amendment, a pull request of its own.

### 4. Write the plan

Read the whole RFC and every plan in `.plans`. Each plan ends its `## Acceptance criteria` section with the criteria that remain after it; the criteria this plan works from are those that remain after the last existing plan, or all of the RFC's criteria when there is no plan yet. If `.acceptance_criteria` is `false`, which happens only in an older RFC, propose criteria from the RFC's text; the developer confirms them in step 5.

Invoke the `superpowers:writing-plans` skill with the RFC as the Spec and `$NEXT_PLAN` as the path to save the plan at, in place of the skill's default location. Tell it that:

- the plan's Global Constraints section holds the five run rules above, word for word, and the RFC's contracts, the exact text the RFC fixes, copied word for word;
- the plan has an `## Acceptance criteria` section that lists the criteria it covers and the criteria that remain after it, or says that none remain;
- the RFC decides the scope, the contracts and the logged decisions, and the plan decides everything else;
- in an older RFC, the file list, implementation steps and code are reference material, not instructions, because they may be out of date.

### 5. Get the plan approved

Show the plan, and say which acceptance criteria it covers and which remain. Ask with AskUserQuestion, with these options:

- approve, and carry out the plan with separate agents (`superpowers:subagent-driven-development`);
- approve, and carry out the plan in this session (`superpowers:executing-plans`);
- request changes.

On a request for changes, revise the plan with `superpowers:writing-plans` and ask again.

### 6. Carry out the plan

Commit the plan:

```bash
git add "$NEXT_PLAN"
git commit -m "docs(rfcs): plan for $RFC_ID"
```

Then invoke the skill the developer chose, `superpowers:subagent-driven-development` or `superpowers:executing-plans`, with the plan's path. Repeat the five run rules in the request, word for word: superpowers gives priority to direct requests and project instructions, not to plans.

### 7. When the run stops on a contradiction

If the run stops because a task would contradict the RFC, tell the developer what conflicts and wait. The RFC is changed in an amendment, a pull request of its own (see [Changing an accepted RFC](../rfc-process/references/rfc-process.md#changing-an-accepted-rfc)). Once that pull request is merged:

1. Run `git fetch origin "$DEFAULT"` and merge `origin/$DEFAULT` into the branch, so the branch holds the amended RFC, and run the checks in step 3 again.
2. Revise the plan to match the amendment, with `superpowers:writing-plans`.
3. If the revision changes the plan's task numbers, delete the plan's superpowers workspace, `.superpowers/sdd/<plan-basename>/`, where `<plan-basename>` is the plan's filename without `.md`, because superpowers skips tasks that its records there mark complete.
4. Get the plan approved again as in step 5, commit it, and resume the run as in step 6.

Any other stop under the run rules is reported to the developer, who decides how to continue.

### 8. Finish

After the final whole-branch code review and its fixes, the run reports the rulings it made. Do these steps in order.

**Record the decisions.** Append a `## Decisions made during implementation` section to the plan file, holding the run's "Rulings I made", and commit it:

```bash
git add "$NEXT_PLAN"
git commit -m "docs(rfcs): decisions made implementing $RFC_ID"
```

**Check the Security section.** If `.security_section` was `true`, spawn `bytewyrd:security-engineer` with `model: "opus"`. Give it `$RFC_PATH` and ask it to compare the output of `git diff "origin/$DEFAULT"...HEAD` with the RFC's Security section (in an older RFC, its Security Considerations section), quote the RFC and the code for every finding, and report only. Check each finding against its evidence. Spawn one agent to fix all the confirmed problems, with signed commits and the project's tests passing, and tell the developer which findings were discarded and why.

**Update the guide.** Invoke the `docs-review` skill with `--auto` and the scope `branch`. Keep the items it reports for the pull request description.

**Push and open the pull request.**

```bash
git push origin "HEAD:refs/heads/$BRANCH"
```

Never force a push. If the push is refused, report it and stop.

Open the pull request with the GitHub MCP server's `create_pull_request` tool, in the repository that `origin` points to, from `$BRANCH` into `$DEFAULT`. If the repository has a pull request template, such as `.github/PULL_REQUEST_TEMPLATE.md`, `.github/pull_request_template.md` or a file in `.github/PULL_REQUEST_TEMPLATE/`, structure the description with it. The description names the RFC and lists the decisions made during implementation, the items `docs-review` reported and anything left unresolved.

**Record the pull request in the RFC.** With `$PR_URL` the URL of the new pull request:

```bash
sh "${CLAUDE_PLUGIN_ROOT}/scripts/bw" rfc-add-implemented-by "$RFC_PATH" "$PR_URL"
```

If the plan's `## Acceptance criteria` section says that no criteria remain, also set the status:

```bash
sh "${CLAUDE_PLUGIN_ROOT}/scripts/bw" rfc-set-status "$RFC_PATH" Implemented
```

Each prints JSON and exits 0; on exit 2, show the `.error` field and stop. Then commit and push:

```bash
git add "$RFC_PATH"
git commit -m "rfc($RFC_ID): record $PR_URL"
git push origin "HEAD:refs/heads/$BRANCH"
```

The change takes effect when the pull request is merged. Agents never merge it.

### 9. Report

Tell the user the pull request's URL, the decisions made during implementation, what `docs-review` reported, whether the status was set to `Implemented` or which criteria remain for a later plan, and anything left unresolved.
