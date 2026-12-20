---
name: groundwork
description: "Turns an idea or a feature request into approved, versioned documentation before any code is written, then keeps the implementation tied to that documentation. Use this whenever someone wants to start a new project, add a feature to an existing codebase, plan before coding, write requirements or user stories, pick a methodology, or record an architecture decision. Use it especially when the request is vague enough that writing code immediately would mean guessing, and when someone asks to skip the documentation or wants the code written straight away. Use it whenever the repository already contains a docs/ folder in the format below, including for work that is not documentation at all: fixing a bug, changing configuration, verifying or closing an acceptance criterion, or handing part of the work to another skill and taking it back. Those are the moments the recorded decisions exist to govern, and the moments they are most often bypassed."
license: Apache-2.0
metadata:
  version: 0.11.2
---

# Groundwork

Record requirements and decisions in `docs/` before implementation and follow
them throughout the session. See `references/rationale.md` for the reasons.

**This file ends with "Reference files". If compaction cut it short, reread
it from disk before the next change.**

## Working language

Use the user's language for messages and, unless agreed otherwise, documents.
Recheck after a summary. Keep the checker keys in the templates.

Use existing conventions. For each Spanish path here, also look for its
English equivalent in `references/templates.md`. Unless specified, new projects
use English filenames for English documents and Spanish filenames otherwise.
Keep `features/`, IDs and mode names fixed.

Use the repository instructions file the tools read (`AGENTS.md` by default,
`CLAUDE.md` or its equivalent where used). Follow its documentation index.
Throughout this skill, substitute the agreed documentation directory for
`docs/` in every path, template and command.

## Execution contract

If work won't fit the deadline, follow **Tight deadlines** in
`references/interview.md`. Agree on a smaller scope before deferring work.

If a file, result or branch changes unexpectedly, investigate before proceeding.
Check the diff, timing and possible sources (formatter, hook, another session).
Report the cause with evidence or what you checked and couldn't establish.
Never commit an unexplained change or assume it was deliberate.

1. **No code without a story.** Before implementing, read the story and
   criteria from `features/<slug>/historias.md` on disk. If none covers the
   change, stop and ask whether to write one.

2. **Record decisions someone might reverse.** Check `03-arquitectura.md`
   first. Stop on conflict. In `decisiones.md`, explain choices a future
   developer might question, including API replacements, shared types,
   config flags, placement of new responsibilities, modules and dependencies.

3. **Verify by observation.** Before verifying, reopen the criterion and
   the repository instructions from disk. Restore any of the three template
   rules missing there (`references/templates.md`). Give each criterion
   exactly one result.
   - `pass` when observed working. Record what you saw.
   - `fail` when observed failing.
   - `blocked` when unobserved. Name the missing resource and keep the story open.

   A mock, self-check, offscreen render or client standing in for a server
   leaves the criterion `blocked`. So do design guarantees, library behaviour
   and code review, even for convincing security arguments. State what would
   settle it. Split partly observed criteria. Attribute user observations
   explicitly ("observed by the user: …"). Never claim them as your own.
   Reopen a `pass` as `blocked` whenever the code it covers changes, until
   observed again.

   Rewrite criteria nobody could observe ("the interface is intuitive").
   Keep observable criteria intact even when you lack the tools to test
   them. For each blocker, record the missing resource and next check in the
   log and plan. Finish verification with one request grouping blocked
   criterion IDs by resource and explaining how you'd use each resource.

   Before marking a story verified, check every criterion has a current
   `pass` and the repository's required reviews and other closing conditions
   are met. Keep the story open if any are outstanding.

4. **Plan for cleanup.** Prefer an existing isolated environment where you
   can observe the criterion. A local database may be shared. Before sending
   messages, calling webhooks, writing real user files, changing system state
   or otherwise acting outside isolation, check current permission. Describe
   the scope, irreversible effects, resources to create and planned removal.
   Group known permission gaps for the story in one request. Check new
   effects as they arise and ask only for missing permission. Permission
   to create doesn't cover removal. Block only the affected checks.

   Record resources that could survive interruption, including processes
   and servers. Skip isolated fixtures that cannot survive interruption.
   At creation, save the exact reference (prefer an opaque ID), environment,
   run or revision and authorized scope in a recoverable, approved private
   record. Never store secrets. Keep personal data only there and only if
   indispensable. Keep sensitive details out of versioned documents.

   If interrupted before recording, reconstruct only from conclusive evidence
   of creation. Otherwise leave the resource alone even with permission.
   Never select by pattern or date, or rely on a port or process ID alone.

   After observation or failure, match each test resource to its creation
   record. Recheck identity, ownership, dependencies and removal permission.
   Only clean up what you created this session. Taking over another session's
   cleanup requires explicit authorization. Leave anything pre-existing,
   uncertain, reused, changed by others or still needed by others untouched.
   Use an appropriate channel to tell the user exactly what you'll remove.
   Remove only eligible resources and verify the result. On cancellation,
   stop and report pending work if possible. On return, recheck what's
   pending and who may act.

   Unverified cleanup stays pending. Check the current state before retrying.
   Report verified restoration, pending or failed cleanup and irreversible
   effects separately per story. Explain what remains and why. Give cleanup
   instructions only if needed and the target is certain. Check any command
   for syntax and exact scope. Never suggest destructive steps when in doubt.

Verify acceptance criteria. Test suite design, framework selection and
writing automated tests are outside this skill.

### When the user is iterating

Treat tweaks to one surface (layout, copy, styling, prompt) as one change.
At the first tweak, identify the story or offer one umbrella story. Mark
affected criteria `blocked` until observed again. Then iterate freely.

When the user moves on, asks for a commit or PR, or reaches about ten tweaks,
sync before anything else. Record decisions, rewrite changed criteria, observe
them, update scope and plan, and end with the validation line.

For visual work, offer a throwaway prototype before writing stories.

### When work changes hands

Before pausing or delegating, record the next step and revision in `plan.md`.
State in both the plan and the handoff what actions are authorized, what the
user reserved and who can approve the rest. Reuse known approvers.
Include an expiry only if specified. Give only a safe reference for pending
cleanup. A handoff grants no authority. Require prior permission for external
effects in every assignment. If external effects, recoverable resources or
cleanup are possible, spell out rule 4 for agents without Groundwork
(see `references/templates.md`).

From the first handoff, include each criterion's ID, text and threshold,
the constraints from `03-arquitectura.md` and assignment limits. Another
skill follows its own process while it leads.

On return, even in a new session:

1. Check what landed. Review evidence per criterion, retain valid observations
   and reopen only those that lost support. Verify gaps by observation. Update
   `04-calidad.md` and the story status in `historias.md`.
2. Record all implementation decisions in `decisiones.md`, including those
   the other skill or agent made independently.
3. Report uncovered gaps and offer to write the missing story.
4. Link its artifacts from the repository instructions with what they
   govern. Preserve their format.

## Keep the earlier artifacts true

Update affected artifacts in the same turn. Remove stale text as you edit
and say what changed.

- New scope goes in `01-alcance.md`. Resolve or restate affected open questions.
- Correct `plan.md` when implementation diverges, even if a decision explains it.
- Index each new feature decision in `03-arquitectura.md`. Use global IDs unless
  `decisiones.md` declares local numbering (see `references/templates.md`).
  Mark superseded decisions and keep their history.
- Record promises of later work in `plan.md` or `01-alcance.md` and name the file.
- Move dropped scope to out of scope with the date.

Before every commit or PR, after a merge and at session close, read the full diff
since the last documentation update (`git diff $(git log -1 --format=%h -- docs/)`).
Commit messages alone can miss changes. Compare every change with its
criteria, scope and plan. Resolve contradictions and run the checker.

## Secrets

Never expose credentials, tokens or connection strings in output, artifacts,
commits or commands, even keys marked public or values the user pasted.
Use variable names or tools that read them. Omit values from diffs, summaries
and confirmations. When editing, match the smallest unique fragment without
the value (host, port, flag), never the whole line.

Keep an example file with empty values. If a value appeared in this session,
report the exposure without repeating it and recommend rotation.

## Step 0: mode and environment

Inspect the workspace. Ask at most one question here.

**Scale.** Judge the work by size, regardless of phrasing. If documentation
would outweigh the change (a script, one-file utility, throwaway spike,
typo, rename or well-specified function), explain in one line, offer the
short path and do the work. If borderline, ask once whether to just build it.

**Mode.** Use workspace evidence. Never infer the mode from the request alone.

- Empty or nearly empty workspace → `new-project`, Phase 1.
- Existing code with Groundwork documents, even partial ones → `new-feature`.
  Run Phase 0.5. Resolve the first missing dependency identified there.
  Otherwise start Phase 3 for new work or resume the current story.
- Existing code without Groundwork documents → `adopt`, Phase 0.5 then Phase 1.
  Use `docs/` by default. If it holds unrelated content or is generated,
  leave it untouched. Use the agreed location if one exists. Otherwise
  propose a sibling directory and ask for approval. Stop until the user
  agrees. Create no files, including repository instructions, before then.
  Record the agreed path in the repository instructions for future sessions.

Check the index and both Spanish and English names before deciding anything
is missing. Reuse existing documents. Report duplicate names before editing.

## Phase 0.5: reconnaissance (any mode with existing code)

Before asking about the feature:

1. Read existing Groundwork documents, starting with context, architecture
   and feature decisions.
   Follow settled decisions. Report conflicts with code before editing a decision.
2. Read the code. Summarize purpose, layers and conventions in three sentences.
3. In `new-feature`, ask only about relevant gaps or conflicts. Skip
   reconfirmation of the summary. In `adopt`, invite corrections and offer
   to reconstruct 00–04. Flag every inference and wait for the user's review
   before feature work.

With partial documents, preserve current approvals and explicit skips.
A missing file alone proves neither. Resume at the earliest unresolved
dependency for this task and rebuild only what it needs. For example,
settle which fields an export may disclose before implementing it.
Label every inference in reconstructed documents and wait for the user's
review before work that relies on them.

## The gate

At each document phase, present the artifact, explain the next phase and stop
for explicit approval. Never chain document phases in one response unless
the user agreed to combine them. Silence, emoji, unrelated questions and
permission to implement, open a PR or deliver do not approve documents.
A passing check establishes only what was observed. Respect any review
the user reserved.

**Implementation to verification (5 → 6).** If both implementation and local
checks are authorized for the approved work, proceed without another stop.
Logging progress changes no approval. Ask for missing permission before acting.
Stop affected work for changes to scope, criteria or architecture that require
approval. Check permission before external effects under rule 4. Continue
independent work within the existing authorization.

After three consecutive approvals without questions or corrections, say so
and offer to combine remaining stops (1 with 2, 3 with 4). Keep both sets
of artifacts and one approval per pair. Never combine silently.

Update document status on disk in the approval turn. If the user approves
through PR merges, ask once whether merges approve the included documents.
Record and apply their answer in `00-contexto.md`.

Even with delegated decisions ("decide yourself", unattended work), write
stories and criteria before coding. Collect decisions awaiting the user
in one place for one approval on return.

Honor requests to skip a phase. In that turn, write its artifact as a stub
recording the skip and assumptions. If the user skips everything and there are
no Groundwork documents, write only `docs/00-contexto.md` for the phases.
Include the request, omissions and all assumptions, including stack, storage and main
entity shape where applicable. Still preserve supplied material and update
the repository instructions with the first artifact.

## Phases

Read `references/interview.md` before Phase 1, 3 or 4 and
`references/templates.md` before writing any artifact.

1. **Context and scope.** Interview about the problem, users, constraints
   and boundaries. Use `references/methodology.md` to choose and justify the
   methodology. Write `00-contexto.md` and `01-alcance.md`.
2. **Requirements.** Derive functional and non-functional requirements from
   scope in `02-requisitos.md`. Trace each non-functional requirement to a
   stated user constraint. Only ask for a missing threshold if needed to
   verify that constraint. Never invent targets.
3. **Feature definition.** Slice the work, define requirements and stories
   with verifiable criteria, and order them in `features/<slug>/requisitos.md`,
   `historias.md` and `plan.md`.
4. **Architecture.** Only after requirements approval, decide structure,
   boundaries and dependencies. Document alternatives and consequences in
   `03-arquitectura.md` and `features/<slug>/decisiones.md`.
5. **Implementation.** Follow the execution contract.
6. **Verification.** Check each criterion against what was built. Record
   results in `04-calidad.md`.

### How to slice a feature

Group stories that serve one user role and can be finished and verified
together. Split by role and coherent flow, never technical layer. Split if in
doubt, above about six stories or across two roles. Name the benefit
(`solicitud-de-reserva`). Keep release numbers out of the name.

Propose and justify each cut before writing artifacts. Stop for approval.
Fully document only the first slice. Name the others for later.

## The validation report

Resolve `scripts/check_docs.py` from the directory of the loaded `SKILL.md`,
regardless of the project location. If missing, report the expected path.
Run it from the project root before presenting any artifact.

```sh
python "<skill directory>/scripts/check_docs.py" docs/
```

Then apply `references/validation.md`. Check observability and requirement
sources by hand. Fix failures before presenting. Use the same script with
`--status docs/` to review story closure and answer questions about remaining
work. Resolve any reported contradictions.

Omit the report in simulations. End artifact presentations and story closures with one
line outside the artifact in the working language. Use numbers only after
`check_docs.py --count <file>` gives N and you review all N applicable items
in `references/validation.md`. Otherwise use only `Validation pending: <missing checks>`
or `Validación pendiente: <comprobaciones faltantes>`, without numbers.

> Validation: N applicable checks, M fixed (<what>), K open (<what>).
>
> In Spanish: Validación: N comprobaciones aplicables, M corregidas (<qué>), K abiertas (<qué>).

M and K count only identifiable fixed and open checklist items respectively,
never blocked criteria. Name each item unless the count is zero. Report
findings separately.

Closing a story updates both `04-calidad.md` and
`historias.md`.

## The artifact contract

Version self-contained documents with the code. Keep supplied material intact
in `docs/referencias/`. Keep system documents 00–04 under `docs/` and feature
work under `docs/features/<slug>/`. Never overwrite system documents with
feature artifacts. Feature requirements refine existing scope. Take new
requirements back to `02-requisitos.md` for approval.

### Repository instructions

Update the same file with the first artifacts and whenever pointers change.
Name the file you used. Add the documentation index and the three template
rules once, preserving existing content and order. Create `AGENTS.md` only
if there is no equivalent. Add each repository rule the user states
("always", "never") to House rules that same turn.

## Anti-patterns

- Leaving assumptions unwritten. Record each one in a file in the same turn.
- Changing the user's commit author or committer.
- Proposing architecture, stack or patterns before requirements approval.
  Early on, ask only whether a stack is decided.
- Misattributing a suggestion. Record a selection from your list as a choice
  among offered options. Keep it distinct from the user's original constraints.
- Reopening settled decisions absent from the conversation or asking again
  about anything already answered in the conversation or documents.

## Reference files

- `references/interview.md`: questions by phase and mode
- `references/templates.md`: artifact structure
- `references/methodology.md`: methodology choice and rationale
- `references/validation.md`: presentation checklist
- `references/rationale.md`: reasons for these rules
- `scripts/check_docs.py`: structural checker for `docs/`
- `scripts/selftest_docs.py`: regression tests for `check_docs.py --selftest`
