---
rfc: "2026-11-18-design-only-rfcs"
title: "Design-only RFCs"
author: "Rodrigo Kochenburger"
status: "Implemented"
created: "2026-11-18"
drop_reason: ~
implemented_by: ["https://github.com/bytewyrd/claude-bytewyrd/pull/122"]
---

## Summary

This RFC changes what an RFC contains, how it is reviewed, how its status is tracked and how it is implemented. An RFC will describe the problem, the proposed solution and the decisions behind it, and will no longer include an implementation plan. `/rfc-implement` will create the plan with `writing-plans`, a skill from the third-party superpowers plugin, and the developer will approve it before any code is written. Agents will then implement the plan, update the user guide in `docs/guide/` with `/docs-review` and open a pull request without further approval. superpowers becomes a dependency of the bytewyrd plugin. RFCs will be reviewed by a few agents with different tasks, instead of by domain reviewers and then five identical reviewers. The Draft status is removed: an RFC is a draft while its pull request is open and accepted once it is merged. After that, an RFC is marked only when it is implemented or dropped.

## Why

### RFCs combine design and implementation detail

An RFC is written to think through a change before building it and to record why it was built that way. At the time of writing, our process also requires it to be "[the implementation spec that agents follow][r1:L14]" [[1](#ref-1)], with [a table of every file to change][r1:L112-L119] [[1](#ref-1)] and [the exact code for each step][r19:L88-L90] [[19](#ref-19)]. This makes RFCs long: [the median of the 24 RFCs in this repository in November 2026 is 9,013 words][r2] [[2](#ref-2)]. A person deciding whether to approve the design has to read through implementation detail that doesn't affect the decision.

### Implementation detail goes out of date

The code in an RFC is written against the repository as it was at the time. If the RFC isn't implemented soon after approval, the repository changes and the code in the RFC no longer matches it. [Three RFCs approved in May 2026 were still unimplemented in November 2026][r2] [[2](#ref-2)]. Whoever implements them will have to check each step against the current code.

### Documentation updates require a person

The author prefers to review a finished pull request rather than approve steps during a session, so agents should be able to go from an approved plan to an open pull request without help. At the time of writing they can't, because updating the user guide in `docs/guide/` is part of the work, and Claude isn't allowed to start `/docs-review`, the command that does it. [Only the user can start it][r3:L5], and [it waits for approval before changing anything][r3:L136-L142] [[3](#ref-3)]. [A hook reminds Claude to ask the user to run it][r5:L39] [[5](#ref-5)], but the user still has to act.

### The stored status can disagree with the pull request

At the time of writing, every RFC stores [one of four statuses: Draft, Approved, Done or Dropped][r1:L55-L58] [[1](#ref-1)]. Draft and Approved repeat what the pull request already shows, and each change takes its own commit. [`/rfc-approve` commits the change to Approved][r18:L72-L76] [[18](#ref-18)], and [the change to Done is made after the implementation is merged][r24:L58-L66] [[24](#ref-24)], which [for the most recently completed RFC took a separate pull request][r62] [[62](#ref-62)]. The stored status can also be wrong: in November 2026, [one RFC on the main branch was still marked Draft][r63:L5] [[63](#ref-63)], six months after it was added there.

### RFC reviewers repeat each other

At the time of writing, a new RFC is reviewed twice by agents. [Reviewers chosen by the domains it touches][r1:L163-L188] [[1](#ref-1)] read it first. Then [five copies of the same reviewer][r14:L58-L60] read it with the same instructions, and the number that report a finding decides what happens to it. A verified error is always fixed, but [a concern about the design raised by only one or two reviewers is skipped by default][r14:L104] [[14](#ref-14)].

Agreement between AI reviewers is weak evidence, because models tend to make the same mistakes. In a 2026 study of classification tasks, [nine models from seven families gave about as much information as two independent ones][r64] [[64](#ref-64)]. Our five reviewers are copies of one model, so they have even less reason to differ. The reviews also didn't check whether an RFC can be understood. The first draft of this RFC passed the five reviewers, and the author then found it hard to read.

## Proposed solution

### RFC format

An RFC is written for a person who knows the project but hasn't followed the discussion. It gives the context needed to understand the problem before describing the solution, and explains the reasoning in connected prose. It introduces outside tools it depends on, but doesn't explain the project itself. Lists are used only for items that are separate from each other, such as acceptance criteria. The language is plain: it states facts and reasons directly, without figures of speech or dramatic phrasing.

An RFC is also read long after it is written, often after the change it proposes has been made. Statements about the current state therefore say when they were true, with "at the time of writing" or a date, so that a later reader doesn't take them as a description of the present. Words such as "today" and "currently" are avoided, because they don't say which day is meant.

Every RFC has the same top-level headings:

- **Summary** states what the RFC proposes, in one paragraph.
- **Why** explains the problem and the context needed to understand it.
- **Proposed solution** covers everything about how the change will work and how it will be built, including its costs and a brief description of the alternatives considered.
- **Open questions** lists what is still undecided, or says "None."
- **Acceptance criteria** describe how to verify that the problem in Why has been solved.
- **Decision log** records every choice made while writing the RFC, and every change made to it after that and before it is implemented. Each entry says who made the decision and what the alternatives were.

References follow at the end. Why and Proposed solution have subheadings chosen by the author. If the change touches authentication, secrets, permissions, user data, outside services, third-party code or what agents may do without approval, one of the solution's subheadings is Security. Our security reviewer, which at the time of writing [looks for a section called Security Considerations][r23:L80] [[23](#ref-23)], will look for this one instead.

The proposed solution also defines any contracts, in the subsection they relate to. A contract is something that determines the architecture, how components interact or how a user interacts with the system. Examples are:

- a file format that two tools share;
- an assumption that several parts of the system rely on;
- the interface of a key component;
- the high-level design of something a user interacts with, such as the commands and output of a CLI tool, or a mockup of a UI element that is worth documenting.

An RFC can include code that helps explain the design, such as interface definitions, conceptual code or example output. It doesn't include a comprehensive list of the changes to make, which is left to the plan along with the order of the steps. A mockup can be an image or a working visual prototype instead of code or text. The author chooses the medium that communicates the design best in each case.

An RFC should be as short as it can be while still explaining itself, and there is no word limit. When an RFC gets long, the drafting agent checks whether it should be split into several RFCs, or whether some of its detail belongs in the plan. If so, it recommends the split and the author decides. Content is not condensed or cut only to reduce length.

An RFC describes the benefits and costs of making the change and of not making it, and doesn't recommend whether to approve it. A claim about code or documentation links straight to the lines that support it, pinned to a commit, and each numbered marker links to an entry in References. A claim that couldn't be verified [is marked as unverified where it appears][r16:L170-L177] [[16](#ref-16)]. If the proposal depends on it, it is also listed as a cost.

These rules are defined only in the `rfc-process` skill. The drafting agent's [own copy of the section list][r16:L50-L59] [[16](#ref-16)] is removed, and [the template in `/rfc-new`][r19:L64-L108] [[19](#ref-19)] is reduced to the frontmatter and the headings.

The text of existing RFCs is not rewritten, and only their status changes, as described under RFC status. The tools recognise a new one by its Decision log, a heading [none of the 24 RFCs written before this one has][r17] [[17](#ref-17)]. When an RFC is changed after it is written, for example after feedback or because implementation would contradict it, the affected text is rewritten and the log records what changed and why. Log entries are dated and numbered, and a reversal is a new entry that names the one it replaces.

### Handling open questions

Agents draft most of our RFCs. When the drafting agent reaches a question that the request, the code and earlier decisions don't answer, and the answer would change what gets built, it asks the user. [Subagents can't ask the user directly][r21#available-tools] [[21](#ref-21)], so the agent writes the question under Open questions, with the options and their consequences, and returns to `/rfc-new`. That skill asks the user, [up to four questions at a time][r20#limitations] [[20](#ref-20)], and [resumes the same agent with the answers][r21#resume-subagents] [[21](#ref-21)]. An answered question is removed from the section and recorded in the decision log. Questions raised by later reviews are handled the same way.

If the user isn't ready to answer a question, it stays under Open questions while the RFC is discussed in its pull request. The pull request shouldn't be merged until every question is answered. `/rfc-implement` also checks the section and doesn't start while a question remains, so that nothing undecided reaches implementation. If a question was left open when the pull request was merged, it is answered in an amendment, which is described under Implementing an accepted RFC.

### Reviewing an RFC

Before an RFC is presented to the author, agents with different tasks and different information review it in parallel:

- The **cold reader** is given only the RFC, without the repository, the conversation or the sources it links to. It states the problem, the proposed solution and the reasons for it in its own words, and lists what it couldn't follow. It is told that readers know the project, so a missing introduction to the project isn't a finding. Whatever it misunderstood is rewritten.
- The **fact and design checker** has the repository, the linked sources and the web. It checks the RFC's claims against them, and looks for contradictions, missing decisions, unclear contracts, a missing Security section, and acceptance criteria that wouldn't show that the problem is solved.
- The **security reviewer** runs only when the RFC has a Security section, and checks whether that section covers the risks of the design.
- Up to two **domain specialists**, such as a database or Kubernetes agent, run if the author chooses them. `/rfc-new` can suggest them with a reason, and by default there are none. Each is given a specific question, such as whether a migration can run without blocking writes, and stays within its domain.

Every finding quotes the RFC and gives evidence. Reviewers report what they find. They don't edit files or write to GitHub.

The cold reader and the checker are separate because one must not have the context that the other needs. In a [1995 experiment on requirements documents][r66] [[66](#ref-66)], people who each searched for different kinds of fault found more than people who used a checklist or no method. Giving agents different roles isn't enough by itself: in a [study of code review][r65] [[65](#ref-65)], splitting one model into four specialists that all saw the same input gave no measurable improvement, and repeating a single reviewer three times scored slightly higher, though the difference wasn't statistically significant. This is why each reviewer here has its own task, information or question, and not only a role. We found no study that tests this split on design documents, so whether it finds more than the current process is [UNVERIFIED].

Findings aren't counted or voted on. The session that runs the review checks each one against its evidence. It has confirmed errors and unclear text fixed, discards findings that are wrong, and brings every remaining design concern to the author as an open question. The review then ends, with three exceptions. If the review led to a Security section being added, the security reviewer reads it. If the cold reader misunderstood the problem, the solution or the reasons, a new cold reader reads the rewritten RFC, and the author is told about anything that reader still misunderstood. If a fix changed the design, the checker reads the changed parts again.

None of the reviewers asks for implementation detail. At the time of writing, our code reviewer looks for [gaps that "the implementor will have to invent"][r22:L60] [[22](#ref-22)], which would have that effect, so the checker gets its own instructions. `/rfc-new` runs the review, and a new `/rfc-review` command runs it again on request. `/rfc-consensus-review` and the table of domain reviewers are removed.

### RFC status

An RFC is proposed in its own pull request. While that pull request is open, the RFC is a draft. When it is merged, the RFC is accepted, so merging is how a person approves an RFC, and agents don't merge RFC pull requests. The tools treat an RFC as accepted only if it is on the remote's default branch, because the copy on the RFC's own branch already says Accepted. If the proposal is abandoned before it is accepted, the pull request is closed, and the discussion stays there.

The file's `status` field has three values:

- **Accepted** is the value the RFC is written with. It takes effect when the pull request is merged, so accepting an RFC needs no further commit.
- **Implemented** is set by `/rfc-implement` in the pull request that completes the work, and also takes effect when that pull request is merged. The `implemented_by` field lists every pull request that implemented part of the RFC, and each one adds itself.
- **Dropped** means an accepted RFC won't be implemented, or that another RFC has superseded it. `/rfc-drop` makes this change in a pull request and records why in `drop_reason`, which is still required. When an RFC is superseded, the reason names the one that replaces it. An RFC that was already implemented stays Implemented, because the status records what was built. One that is only partly implemented can be dropped, and its `implemented_by` field still shows what was built.

`/rfc-approve` is removed. At the time of writing it [shows the Summary and asks for confirmation][r18:L55] [[18](#ref-18)], which reviewing and merging the pull request replaces. `/rfc-summary` lists the accepted RFCs that haven't been implemented, and lists drafts from the open pull requests that add an RFC.

The implementation updates the status of every existing RFC in this repository. Done becomes Implemented, and Approved becomes Accepted, except for the three approved RFCs that this one replaces, which become Dropped. One RFC is still marked Draft, and the author decides before the implementation is merged whether it becomes Accepted or Dropped.

Other repositories that use bytewyrd have RFCs with the old values too. `/drift`, which already reports files left over from older versions, will list those RFCs with the change each one needs. Until they are changed, the tools read Approved as Accepted and Done as Implemented. They don't treat an RFC that is marked Draft on the default branch as accepted, because nobody approved it: `/rfc-summary` lists it as needing a decision, and `/rfc-implement` refuses it.

This RFC already follows these rules: it is written as Accepted, and merging its pull request accepts it. The tools don't recognise that value until this RFC is implemented, so `/rfc-summary` leaves it out until then. The author will use `writing-plans` directly to plan its implementation, because the current `/rfc-implement` expects the plan to be in the RFC. The new reviewers were tried on this RFC in December 2026. The decision log entries from D55 on record most of what changed as a result. The RFC had been rewritten since its earlier review, so this doesn't show how the two kinds of review compare.

### Implementing an accepted RFC

The plan will be written by superpowers, a plugin in Anthropic's official marketplace. Its `writing-plans` skill breaks a design into small tasks, and its other skills carry out the tasks and record what was done. bytewyrd will declare it as a dependency, which [our marketplace already permits][r39:L7] [[39](#ref-39)].

Claude can start `/rfc-implement` when the user asks for an RFC to be implemented, but not on its own initiative. The command runs on a feature branch. It first checks that the RFC is accepted and that the branch has the same text as the default branch, that no open question remains, and that no `FEEDBACK:` comment, which is how [a person leaves a comment in the file][r15:L3-L5] [[15](#ref-15)], is unanswered. These checks replace [the current scan for `REVIEW:` markers and placeholder text][r24:L45-L47] [[24](#ref-24)]. The command then asks `writing-plans` for a plan [with the RFC as its spec][r25:L67-L68] [[25](#ref-25)].

The plan is saved beside the RFC as `docs/rfcs/<rfc-id>.plan.md`. If the work is too large for one pull request, each later one gets its own plan, `<rfc-id>.<n>.plan.md`. Every plan states which acceptance criteria it covers and which remain, and the developer confirms this when approving it. The pull request that covers the last remaining criterion sets the RFC to Implemented. The suffix is how our tools tell plans from RFCs: [the code that finds RFCs][r30:L30-L61] [[30](#ref-30)] and [the code that lists them][r31:L27-L33] [[31](#ref-31)] will skip any file ending in `.plan.md`.

The developer reads and approves the plan before any code is written, and chooses whether it is carried out by separate agents or in the current session. No other approval is needed during the session unless the plan has to change because the RFC does. The agents then work without further approval until a pull request is open. When separate agents do the work, superpowers picks their models: [cheaper ones for mechanical tasks][r26:L144] and [the most capable for the final review][r26:L148-L150] [[26](#ref-26)]. Our own `feature-engineer` agent, which [implements RFCs at the time of writing][r28:L71] [[28](#ref-28)], will no longer do so.

The RFC determines the scope, the contracts and the logged decisions. The plan determines everything else. If the work would contradict the RFC, the agents stop and tell the developer. The RFC is amended in a pull request of its own, as is any other change to an accepted RFC. Once that is merged, the plan is revised to match and approved by the developer, and the work continues. Choices that don't contradict the RFC don't need a new approval. In an RFC written in the old format, the file list, the steps and their code are reference material and don't bind the plan, because they may be out of date. Its section on risks and open questions is shown to the developer, who decides whether anything in it has to be settled first. If the old RFC has no acceptance criteria, its first plan proposes them and the developer confirms them when approving it. A section called Security Considerations counts as its Security section.

These rules are written into the plan. A plan has a Global Constraints section [that binds every task][r25:L70-L75] [[25](#ref-25)], and [unlike the conversation, a file survives when the session's context is compacted][r27:L115-L119] [[27](#ref-27)]. `/rfc-implement` puts the RFC's contracts there, along with these instructions:

- Work in the current checkout and [don't create another worktree][r29:L33-L45] [[29](#ref-29)].
- Stop if the work would contradict the RFC.
- Stop before the first task if the existing tests already fail.
- Keep superpowers' own four stops: a destructive operation, a security-sensitive action, a side effect outside the checkout that would normally need permission, and a plan too broken to follow. Pushing the feature branch and opening its pull request, which `/rfc-implement` does at the end, are not among them.
- End after superpowers' final code review.

Stopping when the work contradicts the RFC differs from what superpowers does by default. Its skills tell agents to [settle conflicts themselves, record the decision and keep going][r26:L19-L25], and to stop [only in those four situations][r26:L27-L31] [[26](#ref-26)]. superpowers gives priority to [direct requests and project instructions][r11:L65] [[11](#ref-11)] and doesn't mention plans, so `/rfc-implement` also gives these instructions directly to the agent that carries out the plan. That this is enough to make agents stop is [UNVERIFIED], and the acceptance criteria test it.

The instruction to end after the final review is needed because superpowers normally ends a run by [asking the developer what to do with the branch][r45:L78-L82] [[45](#ref-45)], and [one of the answers merges it locally and deletes the worktree][r45:L159-L174] [[45](#ref-45)]. Here the run should end with a pull request, so `/rfc-implement` does the final steps itself. It saves the decisions made during implementation in the plan file. If the RFC has a Security section, the security reviewer compares the finished code with it, and confirmed problems are fixed. `/rfc-implement` then runs `/docs-review`, pushes the branch, opens the pull request and updates the RFC's status fields. The pull request description lists those decisions and anything left unresolved.

### Updating the guide

Claude will be able to run `/docs-review` itself, at the end of `/rfc-implement` and before any other finished change is ready to merge. The approval step and [the reminder hooks][r4:L3-L27] [[4](#ref-4)] are removed. `/rfc-implement` calls the skill directly. For other changes, bytewyrd adds this rule to the conventions it loads in every session:

```text
6. Docs: in repositories whose docs/guide/ holds Markdown pages, run the docs-review skill on the branch's changes once a change is implemented, before its pull request is ready to merge.
```

Because there is no approval step, what an automatic run can do is limited. It runs only in repositories that have a guide in `docs/guide/`, checks only what the branch changed, and edits only the guide. Every automatic run ends by confirming that its commits touch nothing outside `docs/guide/`, and reports any that do. [`README.md` is also in the command's scope][r3:L185] [[3](#ref-3)], but an automatic run only reports a problem there in the pull request, and fixing it is left to a run that the user starts. [Each fix is a separate commit][r3:L155] [[3](#ref-3)], so it can be reviewed and reverted on its own. If a page is missing, the run reports it in the pull request and doesn't create the page. On the default branch, both `/docs-review` and `/rfc-implement` stop and give the command for creating a worktree.

`/docs-review` and `/refactor` can also be given an RFC to say which files to work on. At the time of writing, [both][r3:L82] [[3](#ref-3)] [read the RFC's table of files][r37:L78] [[37](#ref-37)], which new RFCs don't have. For a new RFC they take the files from its plans, or work from the proposed solution if there is no plan yet.

### Integrating superpowers

[Everyone who enables bytewyrd gets superpowers too][r8#dependencies] [[8](#ref-8)], and superpowers [loads its own instructions into every session][r9:L49] [[9](#ref-9)]. At the time of writing, they tell Claude to use a skill if there is "[even a 1% chance][r11:L11]" it applies, and to [brainstorm before designing][r11:L30], which conflicts with our RFC process. [The user's own instructions take priority over them][r11:L65] [[11](#ref-11)], so we resolve the conflict with instructions in two places. The design rule that bytewyrd adds to every session becomes:

```text
3. Design: repositories with a docs/rfcs/ directory use RFCs, not superpowers' brainstorming, for changes that need design (rfc-new skill), and, when the user asks, implement an accepted RFC with the rfc-implement skill, which plans with writing-plans (process in the rfc-process skill).
```

The `CLAUDE.md` we seed, and this repository's own, also gain a line. superpowers writes its documents [inside the repository][r25:L16-L17] [[25](#ref-25)] [unless the user prefers somewhere else][r40:L245-L248] [[40](#ref-40)], and for work that has no RFC we want them kept elsewhere, so that `docs/` holds only RFCs and their plans:

```text
- superpowers keeps its own specs and plans in ~/.claude/superpowers/<project>/, <project> being the repository root's absolute path with each character other than a letter or digit turned into -; docs/ holds only RFCs and their plans. With docs/rfcs/, start design with /bytewyrd:rfc-new, not superpowers' brainstorming.
```

superpowers promises priority only to project instructions and direct requests, not to rules a plugin adds to the session, so the `CLAUDE.md` line is the more reliable of the two. Repositories that already have a `CLAUDE.md` have to add it by hand. Adopters whose personal instructions already say where plans go, or forbid `writing-plans`, will need to change them first. The guide's upgrade note will cover both.

### Costs

The dependency is the largest cost. superpowers adds instructions to every session, and [its content can change without our review][r12:L3827-L3837] [[12](#ref-12)], whenever the marketplace moves to a newer commit. People who already use bytewyrd get superpowers through [an ordinary update][r67#when-a-dependency-installs-automatically] [[67](#ref-67)], which needs Claude Code 2.1.319 or later and doesn't install it if non-essential network traffic is turned off. [bytewyrd doesn't load while a plugin it depends on is missing][r67], so in those cases the user has to install superpowers by hand, and the upgrade note will give the command.

Accepting an RFC no longer has a separate confirmation step. Someone who merges an RFC's pull request accepts the RFC, even if they only meant to merge the document.

There is also less review before the pull request. At the time of writing, [five reviewers][r14:L58-L60] [[14](#ref-14)] read the implementation steps as part of the RFC. Under this proposal fewer agents read the RFC and may miss errors that more would have found, and no agent other than its writer reviews the plan before the developer does. The code is still reviewed by superpowers' reviewers, and by our security reviewer when the RFC has a Security section. Documentation changes are first reviewed in the pull request.

The migration affects the process document, most of the RFC skills, several agents, the hooks and [ten pages of the guide][r13] [[13](#ref-13)], and `docs/rfcs/` will contain RFCs in two formats. The tools also have to keep reading the old status values, for repositories that haven't updated their RFCs.

Reverting the pull request restores most of the old behaviour. It doesn't uninstall superpowers, which adopters who don't want it [have to remove by hand][r42#plugin-prune] [[42](#ref-42)], and any plans already written would need to move out of `docs/rfcs/`, where the old tools would mistake them for RFCs.

### Security

superpowers is third-party code that will run on the machine of everyone who uses bytewyrd. It [runs a hook at the start of each session][r10:L3-L9] [[10](#ref-10)], [outside the sandbox, as all hooks do][r5:L42] [[5](#ref-5)], and [helper scripts while a plan is being carried out][r27:L173-L175] [[27](#ref-27)]. It can read whatever the user can. At the time of writing, [the official marketplace pins it to a single commit][r12:L3827-L3837] [[12](#ref-12)], but [plugins from that marketplace update automatically by default][r68#keep-plugins-updated] [[68](#ref-68)]. When the pin moves, a new release reaches users without our review. We accept this risk, and the upgrade note will say that updating bytewyrd installs superpowers and its hook. superpowers' optional visual companion, part of its brainstorming skill, also [loads a logo from the vendor's website that reveals the installed version][r69:L398-L400] [[69](#ref-69)], unless the user turns that off.

Between plan approval and the pull request, agents change code, push and use GitHub with the user's credentials, without asking. bytewyrd doesn't loosen the user's permission mode or sandbox for this. The agents push only the feature branch, open the pull request in the same repository, and never force-push or merge. These limits, and the stops written into the plan, are instructions and not technical barriers. The same is true of the rule that agents don't merge RFCs, which matters more now that merging is the approval. A repository that wants it enforced should require an approving review on its default branch.

Agents also read text written by others: web pages, linked sources and, through `/rfc-summary`, pull requests that anyone can open on a public repository. They treat this text as evidence and never as instructions. A person still merges the RFC and approves the plan before any of it leads to code.

Letting Claude edit documentation unprompted reverses an earlier change that [stopped it from starting `/docs-review` on its own][r44:L47] [[44](#ref-44)]. The risk is limited by the check that its commits touch only `docs/guide/` and by review of the pull request. The same change also stopped Claude from starting `/rfc-implement`, which it will now be able to do. That it waits for the user to ask is an instruction, so the developer's approval of the plan is what prevents unwanted code.

### Alternatives considered

**Keeping the current process.** This needs no new dependency and no migration, five reviewers would still review the implementation steps, and documentation changes would still be approved before they are made. The problems described in Why would remain.

**Using superpowers only where it is installed**, with Claude Code's plan mode otherwise. This doesn't require the dependency, but we would have to support two kinds of plan.

**Listing superpowers in our own marketplace**, at a commit we choose. No release would reach users without our review, but we would have to review and publish every update.

**Writing our own planning skill.** This avoids the dependency, but we would have to build and maintain something that already exists.

**Keeping the plan in the RFC but making it shorter.** RFCs would be shorter, but the plan would still be written before implementation starts and could still go out of date.

**Keeping the five identical reviewers**, for every RFC or on request. Repetition may find more errors, and in [one study of code review][r65] [[65](#ref-65)] it scored slightly higher than specialists, though not significantly. But identical reviewers share the same blind spots, none of ours noticed that an RFC was hard to read, and counting votes hides concerns that only one of them raises.

**Adding a reviewer from another AI developer.** It may find errors that Claude misses, but every user would need an account with a second provider.

**Keeping a Draft status in the file.** The status would be visible without looking at the pull request, but it has to be updated by hand and can be wrong, as described in Why.

### Related RFCs

At the time of writing, [other RFCs are planned][r6] [[6](#ref-6)] that will revise the RFC workflow and how our agents are organised. The status change described here was part of the workflow RFC, and the review of RFCs was part of the agents RFC. Both move into this one. How `/rfc-new` creates the branch and the pull request stays with the workflow RFC, and which agent definitions the plugin keeps stays with the other. This RFC goes first so that they can use the new format.

Three approved RFCs that haven't been implemented are no longer needed. [Approved RFCs can be dropped][r7:L39], so the implementation marks them Dropped, [with this RFC as the reason][r7:L57-L60] [[7](#ref-7)]:

- [`2026-05-12-post-approval-discretionary-revisions`][r2:post-approval] defines how to record changes made after approval, which the rules for amending an RFC now cover.
- [`2026-05-10-iterative-consensus-convergence`][r2:iterative] makes `/rfc-consensus-review` repeat until it finds no more errors, and that command is removed.
- [`2026-05-15-unify-rfc-review-markers-rename-rfc-read-reviews`][r2:unify] [[2](#ref-2)] renames `FEEDBACK:` comments to `REVIEW:` and adds a check to `/rfc-approve`. That command is removed, and `FEEDBACK:` stays.

## Open questions

None.

## Acceptance criteria

1. Someone who knows the project but hasn't followed the discussion can read a new RFC and say what the problem is, what was chosen and why. The last cold reading before the RFC is presented confirms this.
2. A reader can decide on a new RFC without reading a full list of changes or implementation steps, because it contains none. Any code in it is there to explain the design.
3. A question still open when an RFC is presented appears under Open questions, and implementation can't start while one remains.
4. An RFC accepted months earlier can be implemented without first correcting code or steps in it, because its plan is written against the repository as it is when work starts.
5. After the developer approves the plan, an open pull request is the next thing that needs them, unless one of the stops written into the plan applies. Given a task that contradicts the RFC, agents stop and don't settle it themselves.
6. In a repository with a guide, a change that makes a page wrong arrives for review with that page already corrected, without anyone having asked. A repository without a guide sees no documentation step.
7. Merging an RFC's pull request is enough to accept it, and merging the pull request that completes it is enough to mark it implemented. Neither needs another commit or pull request.
8. Anyone can tell from the repository and its open pull requests whether an RFC is a draft, accepted, partly implemented, implemented or dropped, and why it was dropped.
9. Older RFCs can still be listed, implemented without following outdated code in them, and used as a scope, and no tool mistakes a plan for an RFC. Once this RFC is implemented, no RFC in this repository has a status of Draft, Approved or Done.
10. [A clean install of bytewyrd][r41:L414-L422] [[41](#ref-41)] and, where Claude Code can install a new dependency, an update of an existing one both bring superpowers without errors, and in a repository with `docs/rfcs/`, whose `CLAUDE.md` has the new line, a request that needs design still starts an RFC.
11. No two reviewers of an RFC have the same task. Every finding from an RFC's review is fixed, shown to be wrong, or put to the author. None is skipped because only one reviewer raised it.

## Decision log

### 2026-11-18

**D1. Four parts; Trade-offs make no recommendation; Design holds no plan** (user)
Alternatives: today's structure. Why: faster iteration, shorter reading, quicker triage and feedback.

**D2. Every decision is logged; questions are asked before the RFC is final** (user)
Alternatives: a "Risks and open questions" section. Why: a finished RFC leaves nothing open.

**D3. The developer reviews and approves a `writing-plans` plan in the session before any code; then agents work alone to an open PR, stopping only at the RFC/plan boundary** (user)
Alternatives: the RFC carries the plan; no in-session plan review, with the plan reviewed in the PR next to the code. Why: the plan stays the one in-session review. After it, "Agents should work independently as much as possible all the way to pushing changes up to a PR for my review."

**D4. superpowers is a declared dependency** (user)
Alternatives: `writing-plans` if installed, else plan mode; plan mode only; bytewyrd's own step. Why: always available, one plan format, accepting `using-superpowers`' rules in every session.

**D5. Its own RFC, the first in the new format** (user)
Alternatives: a direct PR; part of the RFC-workflow revision. Why: [#118's later RFCs follow its format][r6] [[6](#ref-6)].

**D6. Plans live at `docs/rfcs/<rfc-id>.plan.md`, committed in the implementing PR** (user)
Alternatives: `docs/superpowers/plans/`; a `plans/` folder; outside the repository. Why: found from the RFC's id and reviewed with the code.

**D7. superpowers' handoff runs the plan, subagent-driven or native as the developer picks; `feature-engineer` doesn't** (user)
Alternatives: `feature-engineer` runs the plan; always subagent-driven. Why: one flow for every plan, with a ledger and rulings built in.

**D8. `[n]` markers and an end References list; a source keeps its number; claims are still checked in the session** (user)
Alternatives: inline citations; citing only load-bearing claims. Why: claims read cleanly and still point to sources.

**D9. Testable acceptance criteria always; rollback only when a revert wouldn't undo the change** (user)
Alternatives: both always; neither. Why: criteria give the plan and the PR review a target; most changes revert with their PR.

**D10. Claude runs `/docs-review`, ungated, at the end of `/rfc-implement` and before any PR is ready; reminders retire; in this RFC** (user)
Alternatives: user-run and gated, with reminders; a separate RFC. Why: the user's work-independently principle; PR review, one commit per finding and the docs-agent's boundary keep it safe.

**D11. Problem through Security aim for about 1,500 words and stay within 2,000; the Decision log and References aren't counted, but each entry stays short** (user)
Alternatives: counting the whole body, with this RFC as an exception; cutting this RFC to 2,000. Why: the budget is for the part read to triage.

**D12. `2026-05-12-post-approval-discretionary-revisions` is dropped once this RFC's implementation lands, and stays Approved until then** (user)
Alternatives: leaving it to [#118's RFC-workflow revision][r6] [[6](#ref-6)]. Why: the RFC/plan boundary makes its section unnecessary.

**D13. Execution keeps superpowers' model choices; the Opus rule covers only writing and reviewing RFCs** (user)
Alternatives: an Opus floor for every executor subagent. Why: cheaper runs, since the approved plan carries the design.

**D14. superpowers keeps its own specs and plans outside the repository, and only RFCs and their plans go under `docs/`, in every seeded repository; a `CLAUDE.md` line says so and starts design in RFC repositories with `/rfc-new`** (user)
Alternatives: keeping `docs/superpowers/` for small work; the plugin rule alone. Why: in the user's words, "for small things, superpower should store outside of the repository"; read as covering every seeded repository, not only RFC ones.

**D15. The other format rules** (agent)
Alternatives: no-placeholders for Design; Security inside Design; a Related RFCs section; appendices; per-agent copies; [rule-bearing template comments][r19:L84-L90] [[19](#ref-19)]; rewriting old RFCs. Why: completeness now means decisions; [a Security section adds security reviewers][r1:L106] [[1](#ref-1)]; [scaffold-and-drift's spec appendix alone is about 11,000 words][r2:appendix-b] [[2](#ref-2)]; [copies][r16:L50-L59] [drift][r1:L93-L102] [[1](#ref-1), [16](#ref-16)]; old RFCs are records.

**D16. Questions go through `/rfc-new`; reviewers, `code-reviewer` and `security-engineer` included, judge the design; rulings are logged** (agent)
Alternatives: guessing; waiting for `FEEDBACK:` markers; redesigning review now. Why: [subagents can't ask the user][r21#available-tools] [[21](#ref-21)]; [the lens-review RFC owns review][r6] [[6](#ref-6)], and [a completeness test hunting for gaps "the implementor will have to invent"][r22:L60] [[22](#ref-22)] would ask for the plan back.

**D17. The RFC/plan boundary** (agent)
Alternatives: an approved plan overrides the RFC; any departure needs approval again. Why: approval keeps its meaning without re-approving code-level choices, and `post-approval-discretionary-revisions` needs no section.

**D18. No worktree is created, and `/rfc-implement` and `/docs-review` stop on the default branch; the executor ends before finishing, and `/rfc-implement` records the rulings, runs `/docs-review`, pushes and opens the PR** (agent)
Alternatives: superpowers creates a worktree; answering the finishing menu up front; the executor pushing; rulings only in the PR. Why: [the finishing skill always waits for an answer][r45:L78-L82], and [its local merge deletes `.worktrees/` worktrees][r45:L159-L174] [[45](#ref-45)], [where developers make theirs][r46:L77] [[46](#ref-46)]; [rulings outlive the run only in a committed file][r27:L293-L304] [[27](#ref-27)].

**D19. Rules 3 and 6, the description as a second trigger, and superpowers in every install list** (agent)
Alternatives: [the seeded `AGENTS.md` line alone][r47:L17] [[47](#ref-47)]; the description alone; bytewyrd's install pulling superpowers in. Why: [scaffold seeds `AGENTS.md` only where missing][r48:L32] [[48](#ref-48)]; [descriptions apply only when a task calls for them][r33#frontmatter-reference] [[33](#ref-33)]; [install lists keep updates resolved][r38:L8] [[38](#ref-38)], at [one `template-changed` drift per seeded repository][r43:L226-L230] [[43](#ref-43)]. Both rules fit: [rule 3 grows from 140 to 266 characters, and with rule 6 the always-on context is 1,282][r35:L1] of [the 2,000 its test allows][r34:L86-L92] [[34](#ref-34), [35](#ref-35)].

**D20. The docs and refactor scopes; only the docs reminder retires** (agent)
Alternatives: the implementing diff for RFC identifiers; the Design's names; [also dropping `state-touch` and the sh fallback][r6] [[6](#ref-6)]. Why: [plans always map their files][r25:L23-L25] [[25](#ref-25)]; [`/refactor` runs before any diff exists][r5:L56] [[5](#ref-5)]; [`state-touch`][r49:L276] and [the fallback][r50:L59-L72] still serve the 0.2.x PreCompact sentinel [[49](#ref-49), [50](#ref-50)] and [drift's legacy fix][r43:L86] [[43](#ref-43)].

**D21. Plans are told apart by `.plan.md`, and later PRs get `<rfc-id>.<n>.plan.md`** (agent)
Alternatives: by their missing RFC frontmatter; one plan file per RFC. Why: a name check needs no read; [the `*.md` glob catches plans][r32:L336] [[32](#ref-32)], and [`rfc-resolve` guesses the last name in code point order][r30:L53-L61], [which is the last RFC's plan once it has one][r51] [[30](#ref-30), [51](#ref-51)]. Each PR's plan stays next to its code.

**D22. A number per source, with its lines in the entry; `[UNVERIFIED]` stays inline, and a load-bearing one is a Trade-offs cost** (agent)
Alternatives: a number per claim; unverified notes in References; [a risks section, as `rfc-architect` asks today][r16:L190] [[16](#ref-16)]. Why: numbers stay stable, uncertainty stays visible at the claim, and Trade-offs is where costs now live.

**D23. The docs step runs only where `docs/guide/` holds a Markdown file** (agent)
Alternatives: every repository; any `docs/guide/` directory. Why: [bytewyrd reaches every project at user scope][r52:L3] [[52](#ref-52)], and [outside a docs tree documentation-writer owns new docs][r36:L85] [[36](#ref-36)]; a bare `.gitkeep` holds no pages.

**D24. Automatic runs list missing pages instead of creating them** (agent)
Alternatives: [creating them, as Phase 6 does today][r3:L153] [[3](#ref-3)]. Why: a whole new page deserves a request, not an unreviewed side effect.

**D25. The run rules live in the plan's Global Constraints** (agent)
Alternatives: instructions in `/rfc-implement` alone. Why: [Global Constraints bind every task][r25:L70-L75] [[25](#ref-25)], and [a file survives compaction where conversation memory doesn't][r27:L115-L119] [[27](#ref-27)].

**D26. After a boundary stop, the existing plan is revised, and its workspace cleared when task numbers change** (agent)
Alternatives: a fresh plan; keeping the workspace. Why: [a ledger naming the plan skips tasks marked complete][r53:L6-L8] [[53](#ref-53)], so renumbered tasks could be skipped.

**D27. Formats are told apart by `## Summary`** (agent)
Alternatives: `## Problem`, [which one old RFC has, in a code fence][r17:problem]; a frontmatter field. Why: [all 24 old RFCs have the heading][r17], and the new format has none [[17](#ref-17)].

**D28. The open-question marker is the line `<!-- OPEN Qn -->`, found by a helper at line starts in the Decision log, outside code fences** (agent)
Alternatives: any occurrence in the file; a visible word marker. Why: anchoring lets an RFC describe the marker, as this one does, without tripping its own check, and a comment stays hidden when rendered.

**D29. The docs-agent's allow-list widens to all of `docs/guide/**`** (agent)
Alternatives: today's list, [which leaves out pages such as `concepts.md`][r36:L31] [[36](#ref-36)]. Why: [on 2026-11-15 the user decided that pages for users belong in `docs/guide/` and that the docs-agent should cover them][r6]; this absorbs [#118's pending item][r6] [[6](#ref-6)].

**D30. The rule against inline RFC work narrows to writing, reviewing and updating RFCs** (agent)
Alternatives: keeping it, which [rules out native execution][r1:L134] [[1](#ref-1)]. Why: the user's executor decision includes native, inline execution.

**D31. superpowers' outside location is `~/.claude/superpowers/<project>/`, named as Claude Code names project directories** (agent)
Alternatives: stripping the leading `/` and turning each other `/` into `-`; a git-ignored folder in the repository. Why: it follows [Claude Code's naming][r54#cleaned-up-automatically], in which [every character other than a letter or digit becomes `-`][r54#session-scratchpad-directory] [[54](#ref-54)]; outside the repository nothing gets committed by accident.

### 2026-11-20

**D32. Every reference is a link, and claims link to their evidence: the words stating a claim link to its lines, and `[n]` jumps to its References entry; this amends D8** (user)
Alternatives: plain-text entries, as D8 had them; the `[n]` marker as the only link, straight to the lines; `[n]` linking only to its entry. Why: in the user's words, "Parts of the RFC that state the claim should be a link to the reference"; one click reaches the evidence, and the entry still gathers a source's lines.

**D33. Links pin a commit, with `?plain=1` for Markdown; entries open with `<a name>` anchors; docs links carry a section anchor; measurements link their inputs; URLs are reference-style** (agent)
Alternatives: branch links, [whose lines move with new commits][r55#file-views-show-the-latest-version-on-a-branch] [[55](#ref-55)]; short SHAs, [which name a commit only while no other object shares the prefix][r56#_specifying_revisions] [[56](#ref-56)]; GFM footnotes, [shown as superscripts][r57#footnotes] and [numbered by first use][r58] [[57](#ref-57), [58](#ref-58)]; text fragments, [which stop matching when a page's text changes][r59#concepts_and_usage] [[59](#ref-59)]; inline URLs; a link checker beside the repository's, [which skips `https:` links][r60:L9-L11] [[60](#ref-60)]. Why: [a commit ID pins the file][r55#press-y-to-permalink-to-a-file-in-a-specific-commit], [`?plain=1` gives Markdown line anchors][r61#linking-to-markdown], and [`<a name>` anchors][r57#custom-anchors] let a hand-numbered `[n]` link to its entry [[55](#ref-55), [57](#ref-57), [61](#ref-61)]. Reference-style URLs keep the raw text readable for line comments and `FEEDBACK:` edits, and give a claim and its entry one URL; self-review reads every linked range, so a checker adds little.

### 2026-12-14

**D34. An RFC is a narrative for a human reader: the problem, what was considered and how it shaped the decision, and the context needed to follow both; this supersedes the four-part structure in D1, whose other rules stand** (user)
Alternatives: fixed sections of bullet points, as this RFC's first draft had. Why: in the user's words, "It should be a evolving narrative, not a list of sections of bullet lists."

**D35. Only what people and tools look up has a fixed heading; the author chooses the rest; exact wording moves to a Contracts section after the narrative; this amends D15** (agent)
Alternatives: no fixed headings at all; contracts inside the narrative; contracts left to the plan. Why: tools find the log and the criteria by heading, and the plan must not choose the contracts, but exact wording interrupts an explanation.

**D36. There is no word limit: an RFC is as short as it can be, and a long one prompts a recommendation to split it; this supersedes D11** (user)
Alternatives: D11's 2,000 words; a limit on the narrative alone. Why: in the user's words, "we definitely don't want to force a overly condensed or cutoff RFC".

**D37. One reviewer reads the RFC cold and retells it** (agent)
Alternatives: a style rule alone. Why: the first draft passed five reviewers and a link check, and none of them asked whether a person could follow it.

**D38. Every RFC has the top-level headings Summary, Why, Proposed solution, Open questions, Acceptance criteria and Decision log; Why and Proposed solution have subheadings of their own, and discarded solutions appear briefly in the second; this amends D34 and supersedes D35's free choice of headings** (user)
Alternatives: only the parts tools look up having fixed headings, as in D35. Why: the fixed headings show a reader where everything is, and the narrative continues inside them. References still close the document, as D8 and D32 have it.

**D39. Everything about how the change works or is built belongs in Proposed solution, and contracts are defined there, where they drive the architecture or how components interact; this supersedes D35's Contracts section** (user)
Alternatives: a Contracts section after the narrative; one as the solution's last subsection. Why: in the user's words, "Contracts is not a fixed section". Wording and checks that drive neither are left to the plan.

**D40. Acceptance criteria show that the original problem is solved; this amends D9** (user)
Alternatives: criteria that check the implementation piece by piece, as this RFC had. Why: in the user's words, they are "how we make sure that the original problem is actually solved when implemented". Checks on the pieces belong to the plan.

**D41. An open question is an entry under Open questions, which reads "None." when there are none; a Draft can be presented with one, and `/rfc-approve` stops while one remains; this supersedes D28 and D2's rule that a presented RFC has none** (agent)
Alternatives: D28's hidden marker in the log; approving with questions open. Why: the section the user asked for shows questions to every reader, and approval still means that everything is decided.

**D42. A new-format RFC is one with a `## Decision log` heading; this supersedes D27** (agent)
Alternatives: `## Summary`, which both formats now have; a frontmatter field. Why: [none of the 24 old RFCs has it][r17] [[17](#ref-17)].

**D43. RFCs use plain language, and the Summary only states what the RFC is about** (user)
Alternatives: the more figurative style this RFC had. Why: in the user's words, "That flavourful writing does not fit an RFC."

**D44. Statements about the current state say when they were true, with "at the time of writing" or a date** (user)
Alternatives: undated present tense, as this RFC had. Why: an RFC is read long after the state it describes has changed.

**D45. The decision log also records changes made to the RFC after it is written and before it is implemented** (user)
Alternatives: only the decisions made while writing. Why: the design can change in that period, and the log is where a reader looks for the reason.

**D46. The Draft status is removed: an RFC is a draft while its pull request is open and accepted once merged; only Implemented and Dropped are tracked after that, Dropped includes superseded RFCs, and `drop_reason` stays** (user)
Alternatives: the four stored statuses. Why: the pull request already shows whether an RFC is a draft. This moves the status change here from the planned workflow RFC.

**D47. An RFC is written with `status: "Accepted"`, which takes effect on merge, and `/rfc-implement` sets Implemented and `implemented_by` in the pull request that completes the work** (agent)
Alternatives: no status until an RFC is implemented or dropped; a commit after each merge. Why: the file on the default branch always states its status, and no transition needs a separate commit.

**D48. `/rfc-approve` is removed, and `/rfc-implement` checks that no open question remains; this amends D41** (agent)
Alternatives: turning `/rfc-approve` into a check run before merging; a required CI check. Why: merging is the approval, and the check belongs where an undecided question would cause harm.

**D49. Amending an accepted RFC takes its own pull request; this amends D17 and D26** (agent)
Alternatives: amending it in the implementing pull request. Why: an amendment has to be accepted before work continues, and acceptance is a merge.

**D50. Tools read Approved as Accepted and Done as Implemented, and treat an RFC on the default branch marked Draft as undecided** (agent)
Alternatives: editing every existing file, in every repository that uses the plugin; treating such a Draft as accepted. Why: old files keep working without a migration, and nobody approved that Draft.

**D51. Contracts include shared assumptions, the interfaces of key components, and the high-level design of what a user interacts with, such as a CLI's interface or a UI mockup; this extends D39** (user)
Alternatives: only the architecture and how components interact. Why: these also need to be agreed before implementation, and one example didn't show the range.

**D52. An RFC can include code that explains the design, such as interface definitions and conceptual code, but not a comprehensive list of changes; mockups can be visual, and the author chooses the medium case by case** (user)
Alternatives: code only where prose can't state a contract precisely. Why: code or a visual is sometimes the clearest way to explain a design, and what made RFCs long was listing every change.

**D53. RFCs are reviewed by two or three reviewers with different tasks instead of five identical ones; this amends D16 and D37** (user)
Alternatives: keeping the five, always or on request; one reviewer for everything; a reviewer from another AI developer. Why: copies of one model repeat each other's mistakes, and [role names alone don't help][r65] [[65](#ref-65)], so the reviewers differ in what they do and what they see.

**D54. The reviewers are a cold reader, a fact and design checker, and a security reviewer when there is a Security section; findings are judged on evidence, not counted; they also replace the domain reviewers, and `/rfc-review` replaces `/rfc-consensus-review`** (agent)
Alternatives: domain reviewers as well; no command for running the review again. Why: the checker reads the sources a domain reviewer would, and a review is worth repeating after a large change. This moves the review of RFCs here from the planned agents RFC.

**D55. The author can add up to two domain specialists to a review, each with a specific question; this amends D54** (user)
Alternatives: none, as D54 had it; every domain an RFC touches, as before. Why: some RFCs need knowledge the checker wouldn't think to apply, and the author knows when. The question is needed because a role name alone adds little.

**D56. An RFC's reader knows the project, so an RFC doesn't explain it** (user)
Alternatives: introducing the project in each RFC, as the cold reader asked. Why: in the user's words, "This is a bytewyrd repository, so some level of context is to be expected".

**D57. superpowers stays in the official marketplace and its automatic updates are an accepted, disclosed risk** (user)
Alternatives: listing it in our marketplace at a commit we choose. Why: no upkeep, and users are told.

**D58. When an RFC has a Security section, the security reviewer also checks the finished code before the pull request opens** (user)
Alternatives: listing the missing review as a cost. Why: RFCs no longer contain the code that the security reviewers used to read.

**D59. Claude can start `/rfc-implement` when the user asks for an RFC to be implemented** (user)
Alternatives: only the user can start it, as at the time of writing. Why: the session rule tells Claude to use it, and the developer still approves the plan before any code.

**D60. `2026-05-10-iterative-consensus-convergence` and `2026-05-15-unify-rfc-review-markers-rename-rfc-read-reviews` are dropped with the RFC named in D12** (user)
Alternatives: amending the second to keep its rename. Why: both change commands that this RFC removes.

**D61. `/rfc-implement` gives the stop rules to the executing agent directly as well as in the plan; this amends D25** (agent)
Alternatives: the plan alone. Why: [superpowers tells agents to settle conflicts and keep going][r26:L19-L25] [[26](#ref-26)], and [gives priority to direct requests, not plans][r11:L65] [[11](#ref-11)].

**D62. Each plan states which acceptance criteria it covers, each pull request adds itself to `implemented_by`, and the one that covers the last criterion sets Implemented; this amends D47** (agent)
Alternatives: the developer judging completeness without a record. Why: otherwise a partly implemented RFC looks untouched, or is marked Implemented too early.

**D63. Acceptance is read from the remote's default branch; only RFCs that haven't been implemented can be dropped** (agent)
Alternatives: trusting the `status` in the working copy; marking a superseded implemented RFC as Dropped. Why: an RFC's own branch already says Accepted, and Implemented should keep recording what was built.

**D64. An old RFC's file list, steps and code are reference material for the plan** (agent)
Alternatives: treating them as binding, as `/rfc-implement` does at the time of writing. Why: they may be out of date, and each difference would need an amendment.

**D65. A new cold reader reads the RFC again if the first misunderstood the problem, the solution or the reasons; this amends D54** (agent)
Alternatives: one reading; repeating until nothing is reported. Why: otherwise nobody checks whether the rewrite can be understood.

**D66. The checker reports a missing Security section, whose triggers now include third-party code and what agents may do without approval; reviewers only report; outside text is evidence, not instructions** (agent)
Alternatives: relying on the drafting agent to include the section. Why: if it is wrongly left out, the security reviewer doesn't run.

**D67. Automatic `/docs-review` runs report problems in `README.md` without fixing them** (agent)
Alternatives: editing it; ignoring it. Why: D10's unprompted edits were justified by staying inside the guide.

**D68. superpowers' four stops stay in force, and pushing the feature branch and opening its pull request are not among them; this amends D61** (agent)
Alternatives: stopping before any effect outside the checkout. Why: read literally, that would stop the run before its pull request.

**D69. An old RFC without acceptance criteria gets them in its first plan, and a partly implemented RFC can be dropped; this amends D62 and D63** (agent)
Alternatives: leaving both undefined. Why: without criteria nothing would mark an old RFC Implemented, and `implemented_by` already records what was built.

**D70. A Security section added because of the review is read by the security reviewer, the author hears what a second cold reader misunderstood, and every automatic `/docs-review` run checks its own commits; this amends D65, D66 and D67** (agent)
Alternatives: checking only the runs that `/rfc-implement` starts. Why: each closes a gap that the fixes from the review had left. Rule 3 also gains "when the user asks", for D59, which brings it to 287 characters and the always-on context to 1,303; this updates the lengths in D19.

**D71. This RFC follows the status rules it proposes: it is written as Accepted and accepted by merging its pull request, without `/rfc-approve`** (user)
Alternatives: running `/rfc-approve` before the merge; writing Approved, which the tools in place at the time of writing recognise. Why: the merge is the approval under this proposal, and the file won't need another change later.

**D72. The implementation updates the status of this repository's existing RFCs; this supersedes D50's choice not to edit existing files** (user)
Alternatives: leaving the files as they are and translating the old values when reading them. Why: in the user's words, "it should be updated, as part of the implementation". One set of status values is easier to read.

**D73. Only the status changes, not the text; the RFCs named in D12 and D60 are marked Dropped in the same pull request; in other repositories `/drift` reports the old values, and the tools keep reading them** (agent)
Alternatives: converting old RFCs to the new format; dropping the three afterwards; editing other repositories' files automatically. Why: old RFCs are records, marking RFCs Accepted just before dropping them serves no purpose, and `/drift` never edits files.

## References

1. <a name="ref-1"></a>verified: [`skills/rfc-process/references/rfc-process.md`][r1] [L14][r1:L14], [L55–L58][r1:L55-L58], [L78][r1:L78], [L93–L102][r1:L93-L102], [L106][r1:L106], [L112–L119][r1:L112-L119], [L134][r1:L134], [L136][r1:L136], [L163–L188][r1:L163-L188]
2. <a name="ref-2"></a>measured: `awk '/^---$/{c++; next} c>=2' FILE | wc -w` for each RFC in [`docs/rfcs/`][r2]: 24 RFCs, median 9,013 words; [scaffold-and-drift's Appendix B, L391–L907][r2:appendix-b], 11,011 words. Approved and dated May 2026 in their frontmatter: [`2026-05-10-iterative-consensus-convergence`][r2:iterative], [`2026-05-12-post-approval-discretionary-revisions`][r2:post-approval] and [`2026-05-15-unify-rfc-review-markers-rename-rfc-read-reviews`][r2:unify], each at L5
3. <a name="ref-3"></a>verified: [`skills/docs-review/SKILL.md`][r3] [L5][r3:L5], [L52–L60][r3:L52-L60], [L82][r3:L82], [L136–L142][r3:L136-L142], [L153][r3:L153], [L155][r3:L155], [L185][r3:L185]
4. <a name="ref-4"></a>verified: [`hooks/hooks.json`][r4] [L3–L17][r4:L3-L17], [L3–L27][r4:L3-L27]
5. <a name="ref-5"></a>verified: [`CLAUDE.md`][r5] [L39][r5:L39], [L42][r5:L42], [L56][r5:L56]
6. <a name="ref-6"></a>GitHub: [bytewyrd/claude-bytewyrd#118][r6], the issue body as edited on 2026-11-19, with no comments: scaffold-and-drift's history; the RFCs to write or revise (design-only RFCs, agent layout and lens review, RFC workflow, reminder hooks); the cleanup PR's items; the 2026-11-15 decisions
7. <a name="ref-7"></a>verified: [`skills/rfc-drop/SKILL.md`][r7] [L39][r7:L39], [L57–L60][r7:L57-L60]
8. <a name="ref-8"></a>Exa: [Plugin manifest reference][r8], sections [dependencies][r8#dependencies] and [defaultEnabled][r8#defaultenabled]
9. <a name="ref-9"></a>GitHub: [obra/superpowers@22f0b46 `hooks/session-start`][r9] [L49][r9:L49]
10. <a name="ref-10"></a>GitHub: [obra/superpowers@22f0b46 `hooks/hooks.json`][r10] [L3–L9][r10:L3-L9]
11. <a name="ref-11"></a>GitHub: [obra/superpowers@22f0b46 `skills/using-superpowers/SKILL.md`][r11] [L6–L8][r11:L6-L8], [L11][r11:L11], [L30][r11:L30], [L65][r11:L65]
12. <a name="ref-12"></a>GitHub: [anthropics/claude-plugins-official@6d49181 `.claude-plugin/marketplace.json`][r12] [L3827–L3837][r12:L3827-L3837], the superpowers entry and its pinned commit
13. <a name="ref-13"></a>measured: `git grep -li -e 'implementation spec' -e 'file structure table' -e SubagentStop -e 'compact.reminder' -e last-feature-engineer-stop -e 'docs-review.*\(approv\|seven-phase\|auto-apply\)' -e '\(approv\|seven-phase\|auto-apply\).*docs-review' 596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4 -- docs/guide` over [`docs/guide/`][r13]: ten pages, [`concepts.md`][r13:concepts], [`contributing.md`][r13:contributing], [`how-to/docs-review.md`][r13:how-to-docs-review], [`how-to/refactor.md`][r13:how-to-refactor], [`how-to/rfc-process.md`][r13:how-to-rfc-process], [`how-to/rfc-workflow.md`][r13:how-to-rfc-workflow], [`index.md`][r13:index], [`reference/hooks.md`][r13:reference-hooks], [`reference/skills.md`][r13:reference-skills] and [`tutorials/getting-started.md`][r13:tutorials-getting-started]
14. <a name="ref-14"></a>verified: [`skills/rfc-consensus-review/SKILL.md`][r14] [L58–L60][r14:L58-L60], [L104][r14:L104]
15. <a name="ref-15"></a>verified: [`scripts/bytewyrd/commands/rfc_feedback_list.py`][r15] [L3–L5][r15:L3-L5]
16. <a name="ref-16"></a>verified: [`agents/rfc-architect.md`][r16] [L50–L59][r16:L50-L59], [L154–L166][r16:L154-L166], [L170–L177][r16:L170-L177], [L190][r16:L190]
17. <a name="ref-17"></a>measured: `grep -l` for `^## Summary$`, `^## Problem$` and `^## Decision log$` over the RFCs in [`docs/rfcs/`][r17]: all 24 have `## Summary`; one has `## Problem`, [in a code fence][r17:problem]; none has `## Decision log`
18. <a name="ref-18"></a>verified: [`skills/rfc-approve/SKILL.md`][r18] [L55][r18:L55], [L72–L76][r18:L72-L76]
19. <a name="ref-19"></a>verified: [`skills/rfc-new/SKILL.md`][r19] [L64–L108][r19:L64-L108], [L84–L90][r19:L84-L90], [L88–L90][r19:L88-L90]
20. <a name="ref-20"></a>Exa: [Handle approvals and user input][r20], section [Limitations][r20#limitations]
21. <a name="ref-21"></a>Exa: [Create custom subagents][r21], sections [Available tools][r21#available-tools] and [Resume subagents][r21#resume-subagents]
22. <a name="ref-22"></a>verified: [`agents/code-reviewer.md`][r22] [L60][r22:L60]
23. <a name="ref-23"></a>verified: [`agents/security-engineer.md`][r23] [L80][r23:L80]
24. <a name="ref-24"></a>verified: [`skills/rfc-implement/SKILL.md`][r24] [L12][r24:L12], [L45–L47][r24:L45-L47], [L58–L66][r24:L58-L66]
25. <a name="ref-25"></a>GitHub: [obra/superpowers@22f0b46 `skills/writing-plans/SKILL.md`][r25] [L16–L17][r25:L16-L17], [L23–L25][r25:L23-L25], [L67–L68][r25:L67-L68], [L70–L75][r25:L70-L75]
26. <a name="ref-26"></a>GitHub: [obra/superpowers@22f0b46 `skills/subagent-driven-development/SKILL.md`][r26] [L19–L25][r26:L19-L25], [L27–L31][r26:L27-L31], [L144][r26:L144], [L148–L150][r26:L148-L150]
27. <a name="ref-27"></a>GitHub: [obra/superpowers@22f0b46 `skills/executing-plans/SKILL.md`][r27] [L8–L10][r27:L8-L10], [L115–L119][r27:L115-L119], [L173–L175][r27:L173-L175], [L293–L304][r27:L293-L304]
28. <a name="ref-28"></a>verified: [`agents/feature-engineer.md`][r28] [L71][r28:L71]
29. <a name="ref-29"></a>GitHub: [obra/superpowers@22f0b46 `skills/using-git-worktrees/SKILL.md`][r29] [L33–L45][r29:L33-L45]
30. <a name="ref-30"></a>verified: [`scripts/bytewyrd/commands/rfc_resolve.py`][r30] [L30–L61][r30:L30-L61], [L53–L61][r30:L53-L61], [L76–L81][r30:L76-L81]
31. <a name="ref-31"></a>verified: [`scripts/bytewyrd/commands/rfc_summary.py`][r31] [L27–L33][r31:L27-L33]
32. <a name="ref-32"></a>verified: [`tests/py/test_frontmatter.py`][r32] [L336][r32:L336]
33. <a name="ref-33"></a>Exa: [Extend Claude with skills][r33], sections [Control who invokes a skill][r33#control-who-invokes-a-skill] and [Frontmatter reference][r33#frontmatter-reference]
34. <a name="ref-34"></a>verified: [`tests/py/test_hooks.py`][r34] [L86–L92][r34:L86-L92]
35. <a name="ref-35"></a>measured: `len()` in Python of the `additionalContext` in [`hooks/always-on-rules.json`][r35] [L1][r35:L1], before and after rule 3 is replaced and rule 6 added as Design gives them: 968 and 1,282 characters; rule 3 goes from 140 to 266, and rule 6 is 187. With D70's wording, 1,303 characters, rule 3 at 287
36. <a name="ref-36"></a>verified: [`agents/docs-agent.md`][r36] [L16–L31][r36:L16-L31], [L31][r36:L31], [L59][r36:L59], [L85][r36:L85]
37. <a name="ref-37"></a>verified: [`skills/refactor/SKILL.md`][r37] [L78][r37:L78]
38. <a name="ref-38"></a>verified: [`templates/scaffold/CLAUDE.md.tpl`][r38] [L1–L10][r38:L1-L10], [L5–L8][r38:L5-L8], [L8][r38:L8]
39. <a name="ref-39"></a>verified: [`.claude-plugin/marketplace.json`][r39] [L7][r39:L7]
40. <a name="ref-40"></a>GitHub: [obra/superpowers@22f0b46 `skills/brainstorming/SKILL.md`][r40] [L245–L248][r40:L245-L248]
41. <a name="ref-41"></a>verified: [`.github/workflows/ci.yml`][r41] [L414–L422][r41:L414-L422]
42. <a name="ref-42"></a>Exa: [Plugin commands reference][r42], section [plugin prune][r42#plugin-prune]
43. <a name="ref-43"></a>verified: [`scripts/bytewyrd/commands/drift.py`][r43] [L86][r43:L86], [L226–L230][r43:L226-L230]
44. <a name="ref-44"></a>verified: [`CHANGELOG.md`][r44] [L47][r44:L47]
45. <a name="ref-45"></a>GitHub: [obra/superpowers@22f0b46 `skills/finishing-a-development-branch/SKILL.md`][r45] [L78–L82][r45:L78-L82], [L159–L174][r45:L159-L174]
46. <a name="ref-46"></a>verified: [`docs/CONTRIBUTING.md`][r46] [L77][r46:L77]
47. <a name="ref-47"></a>verified: [`templates/scaffold/AGENTS.md.tpl`][r47] [L17][r47:L17]
48. <a name="ref-48"></a>verified: [`AGENTS.md`][r48] [L32][r48:L32]
49. <a name="ref-49"></a>verified: [`skills/best-practices-extract/SKILL.md`][r49] [L276][r49:L276]
50. <a name="ref-50"></a>verified: [`scripts/bw`][r50] [L59–L72][r50:L59-L72]
51. <a name="ref-51"></a>measured: `python3 -c "print(sorted(['x-v2.md', 'x.md', 'x.plan.md', 'x.2.plan.md']))"` prints `x-v2.md`, `x.2.plan.md`, `x.md`, `x.plan.md`, as [Python compares strings by code point][r51]
52. <a name="ref-52"></a>verified: [`docs/guide/installation.md`][r52] [L3][r52:L3]
53. <a name="ref-53"></a>GitHub: [obra/superpowers@22f0b46 `skills/subagent-driven-development/references/resuming.md`][r53] [L6–L8][r53:L6-L8]
54. <a name="ref-54"></a>Exa: [Explore the .claude directory][r54], sections [Session scratchpad directory][r54#session-scratchpad-directory] and [Cleaned up automatically][r54#cleaned-up-automatically]
55. <a name="ref-55"></a>Exa: [Getting permanent links to files][r55], sections [File views show the latest version on a branch][r55#file-views-show-the-latest-version-on-a-branch] and [Press Y to permalink to a file in a specific commit][r55#press-y-to-permalink-to-a-file-in-a-specific-commit]
56. <a name="ref-56"></a>Exa: [gitrevisions][r56], section [Specifying revisions][r56#_specifying_revisions]
57. <a name="ref-57"></a>Exa: [Basic writing and formatting syntax][r57], sections [Custom anchors][r57#custom-anchors] and [Footnotes][r57#footnotes]
58. <a name="ref-58"></a>measured: test snippets rendered by [GitHub's Markdown API][r58] (`POST https://api.github.com/markdown`): in `gfm` mode, footnotes numbered in order of first reference, as superscripts; in `gfm` and `markdown` modes, `[[7](#ref-7)]` as a bracketed link to `#ref-7`, `<a name="ref-7">` kept as `user-content-ref-7`, and reference-style links resolved
59. <a name="ref-59"></a>Exa: [Text fragments][r59] on MDN, section [Concepts and usage][r59#concepts_and_usage]
60. <a name="ref-60"></a>verified: [`.github/scripts/check-links.py`][r60] [L9–L11][r60:L9-L11]
61. <a name="ref-61"></a>Exa: [Creating a permanent link to a code snippet][r61], section [Linking to Markdown][r61#linking-to-markdown]
62. <a name="ref-62"></a>GitHub: [bytewyrd/claude-bytewyrd#119][r62], which marked `2026-11-09-scaffold-and-drift` Done
63. <a name="ref-63"></a>verified: [`docs/rfcs/2026-05-10-ci-qa-bytewyrd-github-app.md`][r63] [L5][r63:L5]
64. <a name="ref-64"></a>Exa: [Nine Judges, Two Effective Votes][r64], arXiv preprint, May 2026; abstract
65. <a name="ref-65"></a>Exa: [Do Specialist Agents Help Code Verifiers?][r65], arXiv preprint, version 4, December 2026; abstract and excerpts. It measured functional bugs only
66. <a name="ref-66"></a>Exa: [Comparing detection methods for software requirements inspections][r66], IEEE Transactions on Software Engineering, June 1995; abstract
67. <a name="ref-67"></a>Exa: [Plugin dependencies][r67], section [When a dependency installs automatically][r67#when-a-dependency-installs-automatically]
68. <a name="ref-68"></a>Claude Code docs: [Install and manage plugins][r68], section [Keep plugins updated][r68#keep-plugins-updated], read on 2026-12-14
69. <a name="ref-69"></a>GitHub: [obra/superpowers@22f0b46 `README.md`][r69] [L398–L400][r69:L398-L400]

<!-- link definitions -->
[r1]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-process/references/rfc-process.md
[r1:L14]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-process/references/rfc-process.md?plain=1#L14
[r1:L55-L58]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-process/references/rfc-process.md?plain=1#L55-L58
[r1:L78]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-process/references/rfc-process.md?plain=1#L78
[r1:L93-L102]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-process/references/rfc-process.md?plain=1#L93-L102
[r1:L106]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-process/references/rfc-process.md?plain=1#L106
[r1:L112-L119]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-process/references/rfc-process.md?plain=1#L112-L119
[r1:L134]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-process/references/rfc-process.md?plain=1#L134
[r1:L136]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-process/references/rfc-process.md?plain=1#L136
[r1:L163-L188]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-process/references/rfc-process.md?plain=1#L163-L188
[r2]: https://github.com/bytewyrd/claude-bytewyrd/tree/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/rfcs
[r2:post-approval]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/rfcs/2026-05-12-post-approval-discretionary-revisions.md?plain=1#L5
[r2:iterative]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/rfcs/2026-05-10-iterative-consensus-convergence.md?plain=1#L5
[r2:unify]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/rfcs/2026-05-15-unify-rfc-review-markers-rename-rfc-read-reviews.md?plain=1#L5
[r2:appendix-b]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/rfcs/2026-11-09-scaffold-and-drift.md?plain=1#L391-L907
[r3]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/docs-review/SKILL.md
[r3:L5]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/docs-review/SKILL.md?plain=1#L5
[r3:L52-L60]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/docs-review/SKILL.md?plain=1#L52-L60
[r3:L82]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/docs-review/SKILL.md?plain=1#L82
[r3:L136-L142]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/docs-review/SKILL.md?plain=1#L136-L142
[r3:L153]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/docs-review/SKILL.md?plain=1#L153
[r3:L155]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/docs-review/SKILL.md?plain=1#L155
[r3:L185]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/docs-review/SKILL.md?plain=1#L185
[r4]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/hooks/hooks.json
[r4:L3-L17]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/hooks/hooks.json#L3-L17
[r4:L3-L27]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/hooks/hooks.json#L3-L27
[r5]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/CLAUDE.md
[r5:L39]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/CLAUDE.md?plain=1#L39
[r5:L42]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/CLAUDE.md?plain=1#L42
[r5:L56]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/CLAUDE.md?plain=1#L56
[r6]: https://github.com/bytewyrd/claude-bytewyrd/issues/118
[r7]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-drop/SKILL.md
[r7:L39]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-drop/SKILL.md?plain=1#L39
[r7:L57-L60]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-drop/SKILL.md?plain=1#L57-L60
[r8]: https://code.claude.com/docs/en/plugins/manifest-reference
[r8#dependencies]: https://code.claude.com/docs/en/plugins/manifest-reference#dependencies
[r8#defaultenabled]: https://code.claude.com/docs/en/plugins/manifest-reference#defaultenabled
[r9]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/hooks/session-start
[r9:L49]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/hooks/session-start#L49
[r10]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/hooks/hooks.json
[r10:L3-L9]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/hooks/hooks.json#L3-L9
[r11]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/using-superpowers/SKILL.md
[r11:L6-L8]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/using-superpowers/SKILL.md?plain=1#L6-L8
[r11:L11]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/using-superpowers/SKILL.md?plain=1#L11
[r11:L30]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/using-superpowers/SKILL.md?plain=1#L30
[r11:L65]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/using-superpowers/SKILL.md?plain=1#L65
[r12]: https://github.com/anthropics/claude-plugins-official/blob/6d491811023d7af2c96a7fab274935922b29ed01/.claude-plugin/marketplace.json
[r12:L3827-L3837]: https://github.com/anthropics/claude-plugins-official/blob/6d491811023d7af2c96a7fab274935922b29ed01/.claude-plugin/marketplace.json#L3827-L3837
[r13]: https://github.com/bytewyrd/claude-bytewyrd/tree/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/guide
[r13:concepts]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/guide/concepts.md
[r13:contributing]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/guide/contributing.md
[r13:how-to-docs-review]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/guide/how-to/docs-review.md
[r13:how-to-refactor]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/guide/how-to/refactor.md
[r13:how-to-rfc-process]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/guide/how-to/rfc-process.md
[r13:how-to-rfc-workflow]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/guide/how-to/rfc-workflow.md
[r13:index]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/guide/index.md
[r13:reference-hooks]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/guide/reference/hooks.md
[r13:reference-skills]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/guide/reference/skills.md
[r13:tutorials-getting-started]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/guide/tutorials/getting-started.md
[r14]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-consensus-review/SKILL.md
[r14:L58-L60]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-consensus-review/SKILL.md?plain=1#L58-L60
[r14:L104]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-consensus-review/SKILL.md?plain=1#L104
[r15]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/scripts/bytewyrd/commands/rfc_feedback_list.py
[r15:L3-L5]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/scripts/bytewyrd/commands/rfc_feedback_list.py#L3-L5
[r16]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/rfc-architect.md
[r16:L50-L59]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/rfc-architect.md?plain=1#L50-L59
[r16:L154-L166]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/rfc-architect.md?plain=1#L154-L166
[r16:L170-L177]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/rfc-architect.md?plain=1#L170-L177
[r16:L190]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/rfc-architect.md?plain=1#L190
[r17]: https://github.com/bytewyrd/claude-bytewyrd/tree/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/rfcs
[r17:problem]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/rfcs/2026-05-10-project-brief-sync-source-of-truth.md?plain=1#L118
[r18]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-approve/SKILL.md
[r18:L55]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-approve/SKILL.md?plain=1#L55
[r18:L72-L76]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-approve/SKILL.md?plain=1#L72-L76
[r19]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-new/SKILL.md
[r19:L64-L108]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-new/SKILL.md?plain=1#L64-L108
[r19:L84-L90]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-new/SKILL.md?plain=1#L84-L90
[r19:L88-L90]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-new/SKILL.md?plain=1#L88-L90
[r20]: https://code.claude.com/docs/en/agent-sdk/user-input
[r20#limitations]: https://code.claude.com/docs/en/agent-sdk/user-input#limitations
[r21]: https://code.claude.com/docs/en/sub-agents
[r21#resume-subagents]: https://code.claude.com/docs/en/sub-agents#resume-subagents
[r21#available-tools]: https://code.claude.com/docs/en/sub-agents#available-tools
[r22]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/code-reviewer.md
[r22:L60]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/code-reviewer.md?plain=1#L60
[r23]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/security-engineer.md
[r23:L80]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/security-engineer.md?plain=1#L80
[r24]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-implement/SKILL.md
[r24:L12]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-implement/SKILL.md?plain=1#L12
[r24:L45-L47]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-implement/SKILL.md?plain=1#L45-L47
[r24:L58-L66]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/rfc-implement/SKILL.md?plain=1#L58-L66
[r25]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/writing-plans/SKILL.md
[r25:L16-L17]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/writing-plans/SKILL.md?plain=1#L16-L17
[r25:L23-L25]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/writing-plans/SKILL.md?plain=1#L23-L25
[r25:L67-L68]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/writing-plans/SKILL.md?plain=1#L67-L68
[r25:L70-L75]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/writing-plans/SKILL.md?plain=1#L70-L75
[r26]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/subagent-driven-development/SKILL.md
[r26:L19-L25]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/subagent-driven-development/SKILL.md?plain=1#L19-L25
[r26:L27-L31]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/subagent-driven-development/SKILL.md?plain=1#L27-L31
[r26:L144]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/subagent-driven-development/SKILL.md?plain=1#L144
[r26:L148-L150]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/subagent-driven-development/SKILL.md?plain=1#L148-L150
[r27]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/executing-plans/SKILL.md
[r27:L8-L10]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/executing-plans/SKILL.md?plain=1#L8-L10
[r27:L115-L119]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/executing-plans/SKILL.md?plain=1#L115-L119
[r27:L173-L175]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/executing-plans/SKILL.md?plain=1#L173-L175
[r27:L293-L304]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/executing-plans/SKILL.md?plain=1#L293-L304
[r28]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/feature-engineer.md
[r28:L71]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/feature-engineer.md?plain=1#L71
[r29]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/using-git-worktrees/SKILL.md
[r29:L33-L45]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/using-git-worktrees/SKILL.md?plain=1#L33-L45
[r30]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/scripts/bytewyrd/commands/rfc_resolve.py
[r30:L30-L61]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/scripts/bytewyrd/commands/rfc_resolve.py#L30-L61
[r30:L53-L61]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/scripts/bytewyrd/commands/rfc_resolve.py#L53-L61
[r30:L76-L81]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/scripts/bytewyrd/commands/rfc_resolve.py#L76-L81
[r31]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/scripts/bytewyrd/commands/rfc_summary.py
[r31:L27-L33]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/scripts/bytewyrd/commands/rfc_summary.py#L27-L33
[r32]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/tests/py/test_frontmatter.py
[r32:L336]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/tests/py/test_frontmatter.py#L336
[r33]: https://code.claude.com/docs/en/skills
[r33#control-who-invokes-a-skill]: https://code.claude.com/docs/en/skills#control-who-invokes-a-skill
[r33#frontmatter-reference]: https://code.claude.com/docs/en/skills#frontmatter-reference
[r34]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/tests/py/test_hooks.py
[r34:L86-L92]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/tests/py/test_hooks.py#L86-L92
[r35]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/hooks/always-on-rules.json
[r35:L1]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/hooks/always-on-rules.json#L1
[r36]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/docs-agent.md
[r36:L16-L31]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/docs-agent.md?plain=1#L16-L31
[r36:L31]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/docs-agent.md?plain=1#L31
[r36:L59]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/docs-agent.md?plain=1#L59
[r36:L85]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/agents/docs-agent.md?plain=1#L85
[r37]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/refactor/SKILL.md
[r37:L78]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/refactor/SKILL.md?plain=1#L78
[r38]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/templates/scaffold/CLAUDE.md.tpl
[r38:L1-L10]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/templates/scaffold/CLAUDE.md.tpl#L1-L10
[r38:L5-L8]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/templates/scaffold/CLAUDE.md.tpl#L5-L8
[r38:L8]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/templates/scaffold/CLAUDE.md.tpl#L8
[r39]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/.claude-plugin/marketplace.json
[r39:L7]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/.claude-plugin/marketplace.json#L7
[r40]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/brainstorming/SKILL.md
[r40:L245-L248]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/brainstorming/SKILL.md?plain=1#L245-L248
[r41]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/.github/workflows/ci.yml
[r41:L414-L422]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/.github/workflows/ci.yml#L414-L422
[r42]: https://code.claude.com/docs/en/plugins/cli-reference
[r42#plugin-prune]: https://code.claude.com/docs/en/plugins/cli-reference#plugin-prune
[r43]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/scripts/bytewyrd/commands/drift.py
[r43:L86]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/scripts/bytewyrd/commands/drift.py#L86
[r43:L226-L230]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/scripts/bytewyrd/commands/drift.py#L226-L230
[r44]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/CHANGELOG.md
[r44:L47]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/CHANGELOG.md?plain=1#L47
[r45]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/finishing-a-development-branch/SKILL.md
[r45:L78-L82]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/finishing-a-development-branch/SKILL.md?plain=1#L78-L82
[r45:L159-L174]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/finishing-a-development-branch/SKILL.md?plain=1#L159-L174
[r46]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/CONTRIBUTING.md
[r46:L77]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/CONTRIBUTING.md?plain=1#L77
[r47]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/templates/scaffold/AGENTS.md.tpl
[r47:L17]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/templates/scaffold/AGENTS.md.tpl#L17
[r48]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/AGENTS.md
[r48:L32]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/AGENTS.md?plain=1#L32
[r49]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/best-practices-extract/SKILL.md
[r49:L276]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/skills/best-practices-extract/SKILL.md?plain=1#L276
[r50]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/scripts/bw
[r50:L59-L72]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/scripts/bw#L59-L72
[r51]: https://docs.python.org/3/reference/expressions.html#value-comparisons
[r52]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/guide/installation.md
[r52:L3]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/guide/installation.md?plain=1#L3
[r53]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/subagent-driven-development/references/resuming.md
[r53:L6-L8]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/subagent-driven-development/references/resuming.md?plain=1#L6-L8
[r54]: https://code.claude.com/docs/en/claude-directory
[r54#cleaned-up-automatically]: https://code.claude.com/docs/en/claude-directory#cleaned-up-automatically
[r54#session-scratchpad-directory]: https://code.claude.com/docs/en/claude-directory#session-scratchpad-directory
[r55]: https://docs.github.com/en/repositories/working-with-files/using-files/getting-permanent-links-to-files
[r55#file-views-show-the-latest-version-on-a-branch]: https://docs.github.com/en/repositories/working-with-files/using-files/getting-permanent-links-to-files#file-views-show-the-latest-version-on-a-branch
[r55#press-y-to-permalink-to-a-file-in-a-specific-commit]: https://docs.github.com/en/repositories/working-with-files/using-files/getting-permanent-links-to-files#press-y-to-permalink-to-a-file-in-a-specific-commit
[r56]: https://git-scm.com/docs/gitrevisions
[r56#_specifying_revisions]: https://git-scm.com/docs/gitrevisions#_specifying_revisions
[r57]: https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax
[r57#footnotes]: https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#footnotes
[r57#custom-anchors]: https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#custom-anchors
[r58]: https://docs.github.com/en/rest/markdown/markdown#render-a-markdown-document
[r59]: https://developer.mozilla.org/en-US/docs/Web/URI/Reference/Fragment/Text_fragments
[r59#concepts_and_usage]: https://developer.mozilla.org/en-US/docs/Web/URI/Reference/Fragment/Text_fragments#concepts_and_usage
[r60]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/.github/scripts/check-links.py
[r60:L9-L11]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/.github/scripts/check-links.py#L9-L11
[r61]: https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-a-permanent-link-to-a-code-snippet
[r61#linking-to-markdown]: https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-a-permanent-link-to-a-code-snippet#linking-to-markdown
[r62]: https://github.com/bytewyrd/claude-bytewyrd/pull/119
[r63]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/rfcs/2026-05-10-ci-qa-bytewyrd-github-app.md
[r63:L5]: https://github.com/bytewyrd/claude-bytewyrd/blob/596640fdbe45a7d0ccde09f54bb9e2615bd6cbd4/docs/rfcs/2026-05-10-ci-qa-bytewyrd-github-app.md?plain=1#L5
[r64]: https://arxiv.org/abs/2605.29800v1
[r65]: https://arxiv.org/abs/2511.16708v4
[r66]: https://ieeexplore.ieee.org/document/391380/
[r67]: https://code.claude.com/docs/en/plugins/dependencies
[r67#when-a-dependency-installs-automatically]: https://code.claude.com/docs/en/plugins/dependencies#when-a-dependency-installs-automatically
[r68]: https://code.claude.com/docs/en/plugins/install
[r68#keep-plugins-updated]: https://code.claude.com/docs/en/plugins/install#keep-plugins-updated
[r69]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/README.md
[r69:L398-L400]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/README.md?plain=1#L398-L400
