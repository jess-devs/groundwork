---
name: groundwork
description: "Turns an idea or a feature request into approved, versioned documentation before any code is written, then keeps the implementation tied to that documentation. Use this whenever someone wants to start a new project, add a feature to an existing codebase, plan before coding, write requirements or user stories, pick a methodology, or record an architecture decision. Use it especially when the request is vague enough that writing code immediately would mean guessing, and when someone asks to skip the documentation or wants the code written straight away. Use it whenever a repository has a docs/ folder in the Groundwork format below, even partial, including implementation, bug fixes, configuration, editing agent instruction files such as AGENTS.md or CLAUDE.md, orchestration, review, verifying or closing acceptance criteria, delegation to another skill and taking work back."
license: Apache-2.0
metadata:
  version: 0.13.1
---

# Groundwork

Record requirements and decisions in `docs/` before implementation and follow
them throughout the session.

**This file ends with "Reference files". If compaction cut it short, reread
it from disk before the next change.**

## Working language

Use the user's language for messages and, unless agreed otherwise, documents.
Recheck after a summary. Keep the checker keys in the templates.

Use existing conventions. For each Spanish path here, also look for its
English equivalent in `references/templates.md`. Unless specified, new projects
use English filenames for English documents and Spanish filenames otherwise.
Keep `features/`, IDs and mode names fixed.

Follow the instructions and index for the paths in scope. Substitute the
agreed directory for `docs/` in every path, template and command.
Read-only scope overrides every writing instruction here. Return pending
text, including new rules, without edits or migration.

## Execution contract

If time is short, agree on cuts first (**Tight deadlines** in
`references/interview.md`).

Investigate unexpected file, result or branch changes before proceeding.
Check the diff, timing and sources (formatter, hook, other session). Report
the cause with evidence or what you checked and couldn't establish. Never assume
intent or commit unexplained changes.

Before relying on an external fact for a decision or delivery, check the
authoritative source. Record source and time. Treat memory as a lead.
Recheck on changes or conflicting signals. For branch delivery, compare
required checks on the target branch with actual CI triggers. Check current
visibility and effective permissions where relevant.
If access is missing, mark the fact unconfirmed. Cite conflicting sources.
Pause only dependent work. Preserve approved decisions. Before syncing, protect
local work including untracked files. Never assume permission to
change remote controls.

1. **No code without a story.** Before implementing, read the story and
   criteria from `features/<slug>/historias.md` on disk. If none covers the
   change, stop and ask whether to write one.

2. **Record decisions someone might reverse.** Check `03-arquitectura.md`
   first. Stop on conflict. In `decisiones.md`, explain choices a future
   developer might question, including API replacements, shared types,
   config flags, placement of new responsibilities, modules and dependencies.

3. **Verify by observation.** Before verifying, reopen the criterion and
   repository instructions from disk. Restore missing template rules when
   authorized (see **Repository instructions**). Give each criterion one result.
   - `pass` when observed working. Record what you saw.
   - `fail` when observed failing.
   - `blocked` when unobserved. Name the missing resource and keep the story open.

   A stand-in (mock, self-check, offscreen render, fake server) for a
   component the criterion names leaves it `blocked` even if it fails, as
   do design guarantees, library behaviour and code review, however
   convincing. An automated test of the real components and the observable
   outcome counts as observation. State what would settle it. Only the user judges looks or feel.
   Split partly observed criteria. Attribute user observations explicitly
   ("observed by the user: …"). Never claim them as your own. Reopen a
   `pass` as `blocked` when a change can affect its observed behaviour.

   Rewrite criteria nobody could observe.
   Keep observable criteria intact even when you lack the tools to test
   them. For each blocker, record the missing resource and next check in the
   log and plan. Finish verification with one request grouping blocked
   criterion IDs by resource and explaining how you'd use each resource.

   Before marking a story verified, check every criterion has a current
   `pass` and the repository's required reviews and other closing conditions
   are met. Otherwise keep it open. Update both `04-calidad.md` and
   `historias.md` on closure.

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

Test suite design, framework selection and writing automated tests are
outside this skill.

### When the user is iterating

Treat tweaks to one surface (layout, copy, styling, prompt) as one change.
At the first tweak, identify the story or offer one umbrella story. Mark
affected criteria `blocked` until observed again. Then iterate freely.

When the user moves on, asks for a commit or PR, or reaches about ten tweaks,
sync before anything else. Record decisions, rewrite changed criteria, observe
them, update scope and plan, and end with the validation line.

For visual work, offer a throwaway prototype before writing stories.

### When work changes hands

Before pausing or delegating, record the next step in `plan.md`; put
session state in a handoff naming clients that can read it. There, state
the mode (including read-only), approvals, permissions and evidence by
criterion ID and revision. For decisive external facts, give source and
time or mark unconfirmed. List gaps, allowed actions, user reservations
and who can approve the rest. Give only safe cleanup references. Handoffs
grant no authority. Recheck scope on return. Never reuse one-off permission.

From the first handoff, give criterion IDs, text and thresholds, limits,
required reviews and constraints from `03-arquitectura.md`. Require
permission before external effects. For agents without Groundwork, spell
out rules, sources and stop conditions, including rule 4 for possible effects,
recoverable resources or cleanup (`references/templates.md`). Another skill
uses its own process while leading.

On return, even in a new session:

1. Check what landed. Retain valid evidence per criterion, even partial.
   Reopen only unsupported parts. Verify gaps by observation. Update
   `04-calidad.md` and story status in `historias.md`.
2. Record all implementation decisions, including delegates' own, in `decisiones.md`.
3. Report gaps and offer to write missing stories.
4. Index delegated artifacts and what they govern in repository instructions.
   Preserve their format.

## Keep the earlier artifacts true

Update affected artifacts that turn and report changes. Reconcile summaries
with current records before handoff. Preserve history, flag stale results
and remove obsolete requests.

- New scope goes in `01-alcance.md`. Resolve or restate affected open questions.
- Correct `plan.md` when implementation diverges, even if a decision explains it.
- Index each new feature decision in `03-arquitectura.md`. Use global IDs unless
  `decisiones.md` declares local numbering (see `references/templates.md`).
  Mark superseded decisions and keep their history.
- Record promises of later work in `plan.md` or `01-alcance.md` and name the file.
- Move dropped scope to out of scope with the date.

Before each commit or PR, after merges and at session close, read the full
diff since the last docs update (`git diff $(git log -1 --format=%h -- docs/)`).
Compare each change with criteria, scope and plan. Resolve contradictions
and run the checker.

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

**Scale.** Judge size by the work. If docs outweigh it (typo, rename,
small script), explain briefly, offer the short path and do the work.
Stop here without new phases, interviews or migration. Keep repository
rules, required stories and checks for side effects. If borderline, ask
once whether to just build it.

**Mode.** Use workspace evidence, never the request alone.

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

1. Read Groundwork docs starting with context, architecture and feature
   decisions. Respect decisions. Report code conflicts before changing them.
2. Read code and relevant sources (contribution guide, glossary, CI).
   Identify conventions, terms and standards by task risk and scope.
   Cite sources and respect local exceptions. Distinguish observed patterns
   from obligations. Attribute proposals, cite their basis and await approval.
   Never infer policy from language or compliance from citation.
   Summarize purpose, layers and conventions in three sentences.
3. In `new-feature`, ask only about relevant gaps or conflicts. In `adopt`,
   invite corrections and offer to reconstruct 00–04. Flag inferences and
   await user review before feature work.

Preserve approvals and explicit skips. Missing files prove neither.
Resume at the first unresolved dependency. Reconstruct only what's needed,
label inferences and await user review before relying on them.

## The gate

Present each phase's documents, explain what's next and await explicit
approval. Combine phases only by agreement. Silence, emoji, unrelated
questions and permission to implement, open a PR or deliver don't approve
documents. Passing checks establish only what was observed. Honor reserved
reviews. Map each reply to all decisions it addresses. Blanket approval
excludes disputed or third-party proposals it doesn't name. Ask only about
open points.

**Implementation to verification (5 → 6).** Proceed directly when both
implementation and local checks are authorized for approved work. Logging
changes no approvals. Ask before unauthorized actions (see rule 4).
Pause affected work for scope, criteria or architecture changes needing
approval. Continue independent authorized work.

After three consecutive approvals without questions or corrections, say so
and offer to pair remaining stops (1 with 2, 3 with 4). Keep both sets of
artifacts and one approval per agreed pair.

Update status on disk that turn. If the user approves via PR merges, ask
once whether merges approve included documents. Record and follow their
answer in `00-contexto.md`.

Even with delegated decisions ("decide yourself", unattended work), write
stories and criteria before coding. Collect decisions awaiting the user
in one place for one approval on return.

Honor requests to skip a phase. In that turn, write its artifact as a stub
recording the skip and assumptions. Story stubs need approval before code.
If the user skips everything and there are no Groundwork documents, write
only `docs/00-contexto.md` for the phases.
Include the request, omissions and all assumptions, including stack, storage and main
entity shape where applicable. Still preserve supplied material and update
the repository instructions with the first artifact.

## Phases

Read `references/interview.md` before Phases 1, 3 and 4 and
`references/templates.md` before writing artifacts.

1. **Context and scope.** Interview about problem, users, constraints and
   boundaries. Choose and justify a methodology via `references/methodology.md`.
   Write `00-contexto.md` and `01-alcance.md`.
2. **Requirements.** Derive functional and non-functional requirements from
   scope in `02-requisitos.md`. Trace each non-functional requirement to a
   stated user constraint. Ask only for thresholds needed to verify it.
   Never invent targets.
3. **Feature.** Slice and order requirements and stories with verifiable
   criteria in `features/<slug>/requisitos.md`, `historias.md` and `plan.md`.
4. **Architecture.** After requirements approval, decide structure, boundaries
   and dependencies. Record alternatives and consequences in
   `03-arquitectura.md` and `features/<slug>/decisiones.md`.
5. **Implementation.** Follow the execution contract.
6. **Verification.** Check each criterion against the implementation.
   Record results in `04-calidad.md`.

### How to slice a feature

Group stories by role and flow, never layer. Keep only stories you can
finish and verify together. Split across roles, above about six stories
or when unsure. Name the benefit (`solicitud-de-reserva`), omit versions.

Justify each proposed cut and await approval before writing. Fully document
only the first slice. Name the rest for later.

## The validation report

Locate `scripts/check_docs.py` relative to the loaded `SKILL.md`. If missing,
report the expected path. Before presenting artifacts, run from project root:

```sh
python "<skill directory>/scripts/check_docs.py" docs/
```

Apply `references/validation.md`. Check observability and requirement
sources manually. Fix failures before presenting. Use `--status docs/` for
story closure and remaining work. Resolve reported contradictions.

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

## The artifact contract

Version self-contained documents with the code. Keep supplied material intact
in `docs/referencias/`. Keep system documents 00–04 under `docs/` and feature
work under `docs/features/<slug>/`. Never overwrite system documents with
feature artifacts. Feature requirements refine existing scope. Take new
requirements back to `02-requisitos.md` for approval.

### Repository instructions

With the first artifacts and during authorized instruction maintenance,
use `AGENTS.md` as the common source. Follow **Repository instructions** in
`references/templates.md`. Preserve local scope and client rules.
Move existing content only with authorization, which a reorganization
request may already grant. Add Groundwork's index and rules once and keep
pointers current. Add each user-stated repository rule to House rules that
turn. Stop at merge markers and ask the owner.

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
