# Artifact templates

The example environment file keeps every variable with an empty value and marks
which are secret and which are safe to expose to a client.

With a filesystem, use the agreed directory wherever `docs/` appears below.
Without one, present one Markdown document per message and name its file.

Material the user supplies so that agents have it (a brief, a challenge
statement, rules, notes) goes in `docs/referencias/`, one file named for what
it is, kept word for word under one first line: "Supplied by the user on
<date>; original text, unedited." Link it from the documentation
index in the repository instructions. The checker skips supplied material.

## Names and language

Look up each document by either name in the table, including documents in the
examples below. Keep existing files in place. If both names exist in the same
folder, report the conflict before choosing one. Use the repository's convention
for new files. Where none exists, use English names for English documents and
Spanish names otherwise unless the project specifies a convention.

| Spanish | English |
| --- | --- |
| `00-contexto.md` | `00-context.md` |
| `01-alcance.md` | `01-scope.md` |
| `02-requisitos.md` | `02-requirements.md` |
| `03-arquitectura.md` | `03-architecture.md` |
| `04-calidad.md` | `04-quality.md` |
| `referencias/` | `references/` |
| `requisitos.md` | `requirements.md` |
| `historias.md` | `stories.md` |
| `decisiones.md` | `decisions.md` |

Keep `features/<slug>/` and `plan.md` in both layouts. Use the actual paths
in the documentation index and references to other files. Keep identifiers and
mode names fixed. Write the slug, headings, story statuses and evidence in the
agreed document language. For example, use `pendiente` for `pending` in Spanish.

For documents in other languages, keep `Covers:`, `**Status.**` and the
`Result` column with its English result codes. Translate the story status
value and write the evidence in the document language. French stories may
use `Couvre :` immediately below the story heading and `**Statut.**` for status.

Start every artifact, including `decisiones.md`, with these three lines.

```markdown
> Status: draft | approved
> Last updated: YYYY-MM-DD
> Mode: new-project | adopt | new-feature (these three stay in English)
```

Translate the labels and status (`Estado: borrador | aprobado`,
`Última actualización:`, `Modo:`). Keep the three mode values in English for
Step 0. Decision files can add a [numbering field](#decision-numbering).

Mark anything inferred rather than confirmed with `[inferred]`, written
`[inferido]` in the working language, at the end of the line. Readers must be
able to tell what was decided from what was guessed.

---

## 00-contexto.md

```markdown
# Context

## Problem

One paragraph. What is broken or missing today, stated without naming a
solution.

## Users

Who uses this, and what each type needs from it. One line each.

## Constraints

Technical, temporal, budgetary, regulatory. Only constraints the user stated.

## Team

Solo or group. If a group, what each role contributed (backend, design,
research). Use roles, not names, unless the user asks for the names; either
way, ask who will read these documents, because a name in a commit stays in the
history. If you know only some
contributions, say the rest is not recorded; never list part of the team as the
whole of it.

## Methodology

Chosen: <name>
Reason: <two or three sentences tying the choice to the constraints above>
Consequences: <what this commits the project to>

## Glossary

Domain terms and their agreed meaning. Prevents the same thing being called
three different names later.
```

The methodology block is load-bearing. Without the reason recorded, every later
phase reopens the argument.

---

## 01-alcance.md

```markdown
# Scope

## In scope

Bulleted. Each item concrete enough to be recognisably done or not done.

## Out of scope

Bulleted. What was considered and deliberately excluded, with a short why.
This section prevents more rework than the previous one.

## Assumptions

Things taken as true without confirmation. Each one is a risk.

## Open questions

Unresolved items, with who needs to answer them.
```

---

## 02-requisitos.md

Requirements are numbered so that stories and tests can reference them. Prefix
`RF` for functional, `RNF` for non-functional.

```markdown
# Requirements

## Functional

### RF-01: <short title>

The system must <capability>.
Source: <where this came from, e.g. user statement, constraint, regulation>

## Non-functional

### RNF-01: <short title>

The system must <quality>, measured as <concrete threshold>.
Source: <the stated constraint this derives from>
```

A non-functional requirement without a measurable threshold and a traceable
source is filler. Ask for the number instead of choosing one.

A document the user supplied as binding (a challenge statement, a contract, a
client brief, a regulation) counts as something the user stated. A requirement
taken from it cites the file in `docs/referencias/` as its source and is not
marked inferred.

---

## features/&lt;slug&gt;/requisitos.md

Same structure as `02-requisitos.md`, but scoped to the feature, and each entry
references the system-level requirement it refines:

```markdown
### RF-04.1: <short title>

Refines: RF-04
The system must <capability>.
```

---

## features/&lt;slug&gt;/historias.md

Each requirement becomes one or more stories. List the requirement IDs under
the story heading on a `Covers:` line (`Cubre:` in Spanish). Start each
criterion list item with its ID, after the checkbox if it has one. Put
cross-references in the description.

```markdown
# User stories

## HU-01: <short title>

Covers: RF-01

**Story.** As a <role>, I want <capability> so that <benefit>.

**Acceptance criteria.**

1. CA-01.1: <observable, checkable statement>
2. CA-01.2: <observable, checkable statement>

**Status.** pending | in progress | verified
(in the working language: `pendiente` | `en progreso` | `verificada`)
```

Number each criterion `CA-<story-number>.<n>` (e.g. `CA-01.1`). Use the ID in
`04-calidad.md`. Include the ID, text and threshold in each handoff so the
recipient knows exactly what to verify.

Keep the story open until every criterion has a current passing observation
and all required repository reviews and closing conditions are complete.

Criteria are written so that a person can look at the running system and say yes
or no without interpretation. Compare:

- Bad: the system is fast.
- Good: searching available time slots returns results in under one second.
- Bad: the interface is pleasant.
- Good: the layout adapts without horizontal scrolling on screens from 320px up.

Non-functional requirements become stories too. They are the ones most often
skipped, and the ones that most often force rework.

---

## features/&lt;slug&gt;/plan.md

```markdown
# Plan

## Order

1. HU-01: <why first>
2. HU-03: depends on HU-01

## Dependencies

Which stories block which, and why.

## Assignment

Solo: leave this section out entirely.
Group: who takes what, and which stories can proceed in parallel.

## Risks

What could force this plan to change.
```

When work pauses or changes hands, record the story, revision and next step
under Order. In both Order and the handoff, state the authorized actions,
what the user reserved and who can approve the rest. Reuse known approvers.
Include an expiry only if specified. Link to the verification log for the
observations behind the current status. For each deferred check, name what
would let it resume and what to do next.

Require prior permission for external effects in every assignment. Give
only a safe reference for pending cleanup. If external effects, recoverable
resources or cleanup are possible, include these instructions so the agent
can work without Groundwork.

> Prefer isolation where you can observe the criterion. Group known
> permission gaps per story, spelling out scope, irreversible effects,
> creation and removal separately. Check new effects as they arise and ask
> only for missing permission. Block only affected checks.
>
> Record anything that could survive interruption, including processes and
> servers. Skip isolated fixtures that cannot survive interruption.
> At creation, save the exact reference (prefer an opaque ID), environment,
> run or revision and authorized scope in a recoverable, approved private
> record. Never store secrets. Keep personal data only there and only if
> indispensable. Omit sensitive details from versioned documents.
> After interruption, reconstruct records only from conclusive evidence
> of creation. Otherwise leave the resource untouched even with permission.
>
> After a check or failure, match each resource to its creation record.
> Never select by pattern or date, or rely on a port or process ID alone.
> Recheck identity, ownership, dependencies and removal permission. Leave
> anything pre-existing, shared, reused, changed by others or uncertain
> alone. Stay within this session's work unless explicitly authorized to
> take over cleanup.
> Use an appropriate channel to tell the user exactly what you'll remove
> before acting. Verify and report what was restored, what remains, what
> failed and what's irreversible. Unverified cleanup stays pending. Check
> the current state before retrying. Give cleanup instructions only if needed
> and safe for the exact target. Check command syntax and scope. Stop on
> cancellation and report pending work if possible. Recheck pending work
> and authority on return.

---

## 03-arquitectura.md

```markdown
# Architecture

## Overview

Three to five sentences. What the pieces are and how they relate.

## Boundaries

What each module owns, and what it is not allowed to know about.

## Conventions

Naming, layering, error handling, where business logic lives.

## Decisions

Add each decision to the index as you write it, newest last.
```

### Decision numbering

Decision IDs are global by default, regardless of story numbering. To number
decisions within a feature, add `> Numbering: local` or `> Numeración: local`
to the initial header of its `decisions.md` or `decisiones.md`. Use one field
at most. Both labels accept `local` and `global`. The setting applies to
every decision in the file, including superseded entries.

Keep the index under `## Decisions` or `## Decisiones` in the architecture
document. Entries under `Notes` or `Notas` do not count, even in subsections.

An ID can repeat only in different features whose decision files all declare
local numbering. In the architecture index, start each entry with its ID and
put its relative path on the same line. For example, use one bullet per
decision with a Markdown link.

```markdown
- [AD-01](features/payments/decisions.md#ad-01-payment-retries) Payment retries
- [AD-01](features/booking/decisions.md#ad-01-slot-reservations) Slot reservations
```

In a table, the path can also go in backticks on the same row.

```markdown
| ID    | Decision          | File                             |
| ----- | ----------------- | -------------------------------- |
| AD-01 | Payment retries   | `features/payments/decisions.md` |
| AD-01 | Slot reservations | `features/booking/decisions.md`  |
```

When citing a repeated ID from outside its feature, link to the decision
so readers can tell which one you mean. Check references when moving a
decision or changing a header. Either can change which entry an ID denotes.

---

## features/&lt;slug&gt;/decisiones.md

Start with the header and follow the [numbering rules](#decision-numbering).
Write one entry per decision.

```markdown
## AD-01: <the decision, stated as a sentence>

Date: YYYY-MM-DD
Context: what forced a choice here.
Alternatives considered: A, B, C, and why each was rejected.
Decision: what was chosen.
Consequences: what this now commits us to, including the costs.
Status: active | superseded by AD-NN
```

Never delete a superseded decision. Mark it. The record of what was rejected is
worth as much as the record of what was chosen.

---

## 04-calidad.md

```markdown
# Quality

## Quality attributes

Which attributes matter for this system and why, each tied to an RNF.

## Verification log

| Story | Criterion                                 | Result  | Date       | Evidence               |
| ----- | ----------------------------------------- | ------- | ---------- | ---------------------- |
| HU-01 | CA-01.1: Search returns in under 1s       | pass    | 2026-03-04 | measured locally, 0.4s |
| HU-04 | CA-04.1: Stored password is not readable  | blocked | 2026-03-04 | needs DB access        |
```

Fill in all five cells. Use `pass`, `fail` or `blocked` in the `Result` column.
In Spanish, use `Resultado` with `pasa`, `falla` or `bloqueado`. Record what
you observed in the evidence. If the design suggests a result you could not
verify, record `blocked` and explain what prevented verification.

For results from another session, identify the observer and the revision
they checked in Evidence. If sessions shared a login or data, record the
order of events and what ties the effect to the action under test. For
example, if two sessions sold the same item, a lower stock count alone
cannot tell you which sale succeeded. Look for a receipt or repeat the
check with isolated stock.

Append observations and reopenings in order and keep earlier rows. The last
valid row for each identifiable criterion determines its current result. For
grouped rows, list the story IDs in the first cell and the criterion IDs in the
second. Separate IDs with commas. Use a colon or em dash before an optional
description. A later row changes the result only for the IDs it lists. If
features reuse an ID, check the evidence to identify the feature the row covers.

---

## Repository instructions

Use the file the repository's tools read (`AGENTS.md`, `CLAUDE.md` or an
equivalent). If none exists, create `AGENTS.md` at the repository root.
Name the file you used. With the first artifacts, add the documentation
index and all three rules below. Preserve the existing text and order.
Update these sections in place without duplicating rules or files.
For a directory other than `docs/`, use Markdown links or prefix directory
paths in the root instructions with `./` (e.g. `./groundwork-docs/features/`).

```markdown
# <project name>

## Documentation

The decisions that govern this repository live in `docs/`. Read them before
changing code.

| File                      | What it holds                                         |
| ------------------------- | ----------------------------------------------------- |
| `docs/00-contexto.md`     | problem, users, methodology                           |
| `docs/01-alcance.md`      | in scope, out of scope, assumptions                   |
| `docs/02-requisitos.md`   | system requirements                                   |
| `docs/03-arquitectura.md` | structural decisions and the decision index           |
| `docs/04-calidad.md`      | quality attributes and the verification log           |
| `docs/features/<slug>/`   | requirements, stories, plan and decisions per feature |

## Rules

- No code without a story in `features/<slug>/historias.md`.
- Any decision someone could later want to reverse goes in `decisiones.md`.
- A criterion is verified by observation. What could not be observed is recorded
  as blocked, not as passed.

## House rules

- <a rule the user gave for this repository, in their words>

## Artifacts from other tools

| Artifact | What it governs                       |
| -------- | ------------------------------------- |
| `<path>` | `<what it decides, and who wrote it>` |
```

House rules hold what the user said must always or never happen in this
repository (commits, branches, authorship, tools), added in the turn they say
it. A rule kept only in the conversation or in an agent's memory is gone at the
next compaction or the next tool. Keep the section only if it has rules.

Keep the last table only if another skill or tool wrote artifacts of its own.
Every row must point at a file that exists; an entry point with a broken pointer
is worse than no entry point.
