# Use the RFC process

An RFC (Request for Comments) is a short design document written *before* implementation. It explains a problem, the proposed solution and the decisions behind it, so that you can decide whether to accept the design, and so that a later reader can find out why the change was built the way it was. This guide explains the process from your perspective: when to write an RFC, what a good one looks like, and what happens at each stage.

For the syntax of each `/rfc-*` skill, see [RFC workflow](rfc-workflow.md).

The full process ships with the plugin as the `rfc-process` skill ([`skills/rfc-process/references/rfc-process.md`](../../../skills/rfc-process/references/rfc-process.md)), and Claude reads it from there, so your repository keeps no copy. It is the only place the rules are defined; this page summarizes them. A repository opts in to RFCs by having a `docs/rfcs/` directory. Project-specific extensions to the process go in its `AGENTS.md`.

---

## When to write an RFC, and when to skip it

**Write an RFC for:**

- A new feature or capability
- An architectural change, such as a new module structure, data flow or infrastructure layout
- A migration of tools, protocols or schemas
- Any other change where there is a design choice to make and record. Work expected to take more than one focused session usually has one.

**Skip the RFC for:**

- A bug fix with an obvious, local solution
- A change to documentation only
- A small configuration change with no design trade-off
- Work that implements an RFC that has already been accepted

When it isn't clear, write one.

**Scope check before writing:** if your idea covers several subsystems that can be built and tested independently, write one RFC for each. Subsystems that are tightly coupled and have to be designed together belong in one RFC.

---

## From idea to RFC

An idea that isn't ready for an RFC can be recorded with `/rfc-braindump <idea>`, which adds one entry to `docs/rfc-braindump.md`. When you start `/rfc-new` without a description, it lists the recorded ideas so you can pick one.

When you are ready to design, run `/rfc-new <description>`. The skill asks which model should draft the RFC, has the `rfc-architect` agent write it, asks you the questions the agent couldn't answer, reviews it and presents the result. It doesn't commit. You commit the file and open a pull request for it.

---

## What an RFC contains

An RFC has six sections, in this order, and then its references:

- **Summary:** what the RFC proposes, in one paragraph, without arguing for it.
- **Why:** the problem and the context a reader needs to understand it.
- **Proposed solution:** how the change will work and how it will be built, including its costs and the alternatives that were considered. If the change touches authentication, secrets, permissions, user data, outside services, third-party code or what agents may do without approval, it has a `### Security` subsection.
- **Open questions:** what is still undecided, or the single line `None.`.
- **Acceptance criteria:** how to verify that the problem in Why has been solved.
- **Decision log:** every choice made while writing the RFC, and every change made to it before it is implemented, numbered `D1`, `D2` and on.

An RFC doesn't contain an implementation plan: no list of every file to change and no step-by-step instructions. When the RFC is implemented, `/rfc-implement` writes a plan against the repository as it is at that time, and you approve the plan before any code is written. This keeps the RFC short enough to decide on, and means it doesn't go out of date when the code changes before implementation starts.

The proposed solution does define the RFC's contracts: anything that determines the architecture, how components interact or how a user interacts with the system, such as a file format two tools share or the commands and output of a CLI. The plan follows the contracts and doesn't choose them.

A good RFC is written for someone who knows the project but hasn't followed the discussion. It uses plain language and connected prose, says when a statement about the current state was true ("at the time of writing"), links each claim to the lines that support it, and marks a claim it couldn't verify `[UNVERIFIED]`. It describes the benefits and costs of making the change and of not making it, and doesn't recommend whether to accept it. The full rules are in the reference's [File format](../../../skills/rfc-process/references/rfc-process.md#file-format) and [Writing an RFC](../../../skills/rfc-process/references/rfc-process.md#writing-an-rfc) sections.

---

## Open questions

When the drafting agent reaches a question that your description, the code and earlier decisions don't answer, and the answer would change what gets built, it doesn't guess. It writes the question under Open questions with the options and their consequences, and `/rfc-new` asks you, up to four questions at a time. Your answer is recorded in the decision log.

If you aren't ready to answer a question, it stays under Open questions while the RFC is discussed in its pull request. Don't merge the pull request until every question is answered: `/rfc-implement` refuses to start while one remains.

---

## The review

Before you see the RFC, reviewers with different tasks read it in parallel:

- A **cold reader** gets only the RFC's text. It restates the problem, the solution and the reasons in its own words, and lists what it couldn't follow.
- A **fact and design checker** has the repository, the linked sources and the web. It checks the claims and looks for contradictions, missing decisions, unclear contracts, a missing Security section and acceptance criteria that wouldn't show the problem is solved.
- The **security reviewer** runs when the RFC has a Security section.
- Up to two **domain specialists**, such as a database or Kubernetes agent, run if you choose them, each with a specific question. By default there are none.

Findings are not counted or voted on. The session checks each one against its evidence, has the drafting agent fix confirmed errors and unclear text, tells you in one line why it discarded a finding, and brings each remaining design concern to you as an open question.

`/rfc-new` runs this review on a new RFC. Run `/rfc-review` to review an RFC again, for example after a large change. See the reference's [Reviewing an RFC](../../../skills/rfc-process/references/rfc-process.md#reviewing-an-rfc) section for the details.

To leave a comment in the RFC yourself, add a `FEEDBACK:` line in the file where you want a change, then run `/rfc-read-feedback`. The drafting agent addresses each comment, removes the markers and logs each change in the decision log.

---

## Accepting an RFC

An RFC is proposed in its own pull request. While that pull request is open, the RFC is a draft. **Merging the pull request accepts the RFC**, so merging is how you approve it. No other step or commit is needed, and agents never merge an RFC's pull request.

Before merging, check that:

- Open questions holds only `None.`
- No `FEEDBACK:` comments remain (run `/rfc-read-feedback` if there are)
- Each `[UNVERIFIED]` claim is acceptable, or has been checked
- The acceptance criteria would show that the problem is solved

Merging accepts the RFC even if the person merging only meant to merge the document. A repository that wants GitHub to enforce this, and not only the rule that agents don't merge, should require an approving review on its default branch.

If you decide not to pursue a draft, close its pull request without merging. The discussion stays in the pull request.

---

## Implementing an RFC

Ask Claude to implement an accepted RFC, or run `/rfc-implement <rfc>` on a feature branch. Claude doesn't start it on its own initiative. The skill:

1. Checks that the RFC is accepted on the remote's default branch, that your branch has the same text of it, that no open question remains, and that no `FEEDBACK:` comment is left.
2. Writes a plan with `superpowers:writing-plans`, with the RFC as its spec, and saves it beside the RFC as `docs/rfcs/<rfc-id>.plan.md` (later plans for the same RFC are `<rfc-id>.2.plan.md` and on). The plan states which acceptance criteria it covers and which remain.
3. Asks you to approve the plan and to choose whether separate agents carry it out or the current session does. After that, nothing else needs your approval during the run unless the plan has to change because the RFC does.
4. Carries out the plan, then runs `/docs-review` on the branch's changes, has the security reviewer check the code when the RFC has a Security section, and opens the pull request. The description lists the decisions made during the run, what `/docs-review` reported and anything left unresolved.
5. Adds the pull request to the RFC's `implemented_by` field, and, when no acceptance criterion remains, sets the status to `Implemented`. Both take effect when the pull request is merged.

If the work would contradict the RFC, the agents stop and tell you. The RFC is then changed in an amendment, a pull request of its own, because the change has to be accepted the same way the RFC was. See [Changing an accepted RFC](../../../skills/rfc-process/references/rfc-process.md#changing-an-accepted-rfc).

---

## Dropping an RFC

If an accepted RFC won't be implemented, or another RFC has replaced it, run `/rfc-drop <rfc> <reason>`. It sets the status to `Dropped`, records the reason, and opens a pull request for the change. An implemented RFC can't be dropped: it stays `Implemented`, because the status records what was built. Files are never deleted, and identifiers are never reused.

---

## RFC statuses at a glance

| Status | Meaning |
|--------|---------|
| `Accepted` | The value an RFC is written with. It takes effect when the RFC's pull request is merged. |
| `Implemented` | The work the RFC describes is complete. `implemented_by` lists every pull request that built part of it. |
| `Dropped` | The RFC won't be implemented, or another RFC replaced it. `drop_reason` says why. |

There is no stored draft status: a draft is an RFC added in an open pull request. Tools treat an RFC as accepted only when it is on the remote's default branch, because the RFC's own branch already says `Accepted`.

RFCs written before this process may still store `Draft`, `Approved` or `Done`. The tools read `Approved` as `Accepted` and `Done` as `Implemented`, and treat a `Draft` on the default branch as needing a decision. `/bytewyrd:drift` lists each one with the command that changes it.

Run `/rfc-summary` at any time to see accepted RFCs that aren't implemented, RFCs that need a decision, and drafts in open pull requests.

---

## Related

- [RFC workflow](rfc-workflow.md): the syntax and behavior of each `/rfc-*` skill.
- [Concepts: the RFC process](../concepts.md#the-rfc-process-as-the-backbone-of-structured-work): the mental model behind RFC-first design.
- [The `rfc-process` reference](../../../skills/rfc-process/references/rfc-process.md): the full rules.
