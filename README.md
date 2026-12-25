# Groundwork

An [Agent Skill](https://github.com/anthropics/skills) that writes down what a
feature must do before any code exists, then holds the code to it.

## The problem

Given a one-line request, an agent invents the missing details and builds
something plausible that nobody agreed to. More instructions in the prompt don't
fix that. A written record does. Groundwork keeps that record in `docs/` and
makes the agent read it before it writes code.

![Avoids 9 of 11 mistakes agents made in real projects. Correct runs out of 5, before and now: reopens a check when its code changes, 0% to 100%; spots a feature removed in a buried commit, 0% to 100%; asks before treating a merge as approval, 40% to 80%.](assets/results.svg)

## What your agent does with it

Each of these was a mistake an agent made in a real project. With groundwork,
your agent:

- reopens a criterion when the code it covers changes, instead of leaving it
  "passed"
- notices when a commit called "minor cleanup" removed a feature a criterion
  still requires
- asks before a check that would post to your team's real webhook
- asks whether merging a pull request approves the documents, instead of
  assuming it
- writes down the decision before it commits a run of quick tweaks
- finds out what changed a file it didn't touch before committing it
- runs a flaky model twenty times before it calls a criterion passed
- asks who will read the documents before it writes anyone's name in them
- keeps the brief or rules you hand it word for word, apart from its own files

## Install

```sh
npx skills add jess-devs/groundwork -g
```

This uses the [`skills` CLI](https://github.com/vercel-labs/skills) and installs
the skill for every project.

- Leave out `-g` to install it in the current project only.
- Add `--agent claude-code` to install for one agent only.
- `npx skills remove groundwork -g` removes it.

## Update

```sh
npx skills update groundwork -g
```

Start a new agent session afterwards so it loads the new version. Groundwork
does not check for updates on its own. Each [release](https://github.com/jess-devs/groundwork/releases)
lists what changed.

Without the CLI, copy the directory:

```sh
git clone https://github.com/jess-devs/groundwork.git
cp -r groundwork/skills/groundwork ~/.claude/skills/groundwork
```

It follows the open Agent Skills standard, so the same directory works in other
agent CLIs.

## How it works

Groundwork creates and updates these files as the project changes. The tree
uses Spanish names. See the [English and Spanish file names](skills/groundwork/references/templates.md#names-and-language).

```
docs/
├── 00-contexto.md          -> problem, users, team, methodology and why
├── 01-alcance.md           -> in scope, out of scope, assumptions
├── 02-requisitos.md        -> functional and non-functional requirements
├── 03-arquitectura.md      -> structural decisions and the decision index
├── 04-calidad.md           -> quality attributes, verification log
├── referencias/            -> material you supplied, kept word for word
└── features/<slug>/
    ├── requisitos.md       -> requirements for this feature
    ├── historias.md        -> user stories and acceptance criteria
    ├── plan.md             -> order and dependencies
    └── decisiones.md       -> decisions made while building it
```

The files live in your repository, so anyone who opens it later has the context
without installing the skill.

Three rules govern the code once the documents exist:

1. No code without an approved story. Read it and its criteria first.
   Check which rules apply and what you're allowed to do.
2. Record decisions someone might reverse, who proposed them and who approved them.
3. Verify by observation on the current revision; only the user judges looks
   or feel. Keep missing observations `blocked` and the story open until all
   criteria pass and reviews are complete.

A change smaller than its documentation skips the process.

If `docs/` contains unrelated or generated files, Groundwork leaves them
alone and asks you to agree on a separate directory at the repository root.
Use that path in place of `docs/` throughout, including checker commands.

With partial documentation, Groundwork keeps prior approvals and recovers
only what the task needs. If you authorized implementation and local checks
for the same approved work, it proceeds from one to the other without asking
again. You still decide whether to approve documents or change scope.

### Sharing rules across tools

Groundwork puts the index and rules in the root `AGENTS.md` with the
first documents or when you authorize instruction updates. An existing
project `CLAUDE.md` imports the shared file once and keeps its own instructions.
Moving existing rules requires permission. Personal, tool-specific and
subdirectory rules keep their original scope. In a read-only review, you get
proposed text without file changes. See the [migration steps](skills/groundwork/references/templates.md#repository-instructions).

The agent checks project sources for terms, conventions and standards relevant
to the work. It cites the basis for suggestions and waits for approval.
Citing a standard alone says nothing about compliance.

### Decisions and handoffs

When a decision depends on an external fact, the agent records the source
and time of the check. It checks again if conditions change or sources
disagree. Before delivery it compares the target branch's required checks
with what triggers CI. If it can't confirm relevant permissions or repository
visibility, it flags the gap and pauses only work that depends on it.

Each handoff separates what you approved, what the next person may do and
what someone observed. Suppose adding an invalid item should show an error
and leave a list unchanged. If you only saw the error, the agent records
your observation and keeps the list check open until it has evidence.

### The checker

```sh
python "<skill directory>/scripts/check_docs.py" docs/
```

Run this from the project root. Replace `docs/` with your documentation
folder if it differs. Both the structural check and `--status` can suggest
a child folder, but only check the folder you pass.
Replace `<skill directory>` with the folder
containing the loaded `SKILL.md`. If the script is missing, Groundwork reports
the expected path.

Run `python "<skill directory>/scripts/check_docs.py" --selftest` to test the
checker. Only this command loads `selftest_docs.py` from the same directory.

The checker reports undefined references, conflicting IDs, requirements
no story covers, stories with no criterion and pointers to missing files.
Decision IDs are global by default. If features number their decisions
independently, see [how to declare local numbering](skills/groundwork/references/templates.md#decision-numbering).

The checker also supports two reporting modes.

- `--status docs/` shows story statuses and counts the last valid result per
  criterion in log order. It identifies criteria without a result, points to the
  source rows for failures and blockers, and excludes duplicate criterion IDs
  from the totals. It flags stories marked `verified` or `verificada` if any
  criterion failed, is blocked or lacks a valid result. Evidence stays in the log.
- `--count <file>` gives the number of checklist items that apply to a file.
  Pass a name such as `plan.md` or a file path. The file can be new.
  A directory or an empty argument returns code 2.
  Groundwork reports counts only after obtaining that number and reviewing
  every item. Otherwise it names the pending checks. Acceptance criterion
  results stay separate.

All modes accept Spanish and English names in the same tree. Keep one name per
document in its designated folder. `--status` reports when a recognized project
has no stories and exits with code 0. Structural errors, invalid or ambiguous
status records and contradictory closures return code 1. If the status report
lists errors, review the flagged rows before relying on the totals. A missing
directory or a file read error returns code 2.

The checker can't tell whether evidence still holds, which instructions a
client loaded or whether CI will run. Review those separately. See the
[Markdown conventions in the validation guide](skills/groundwork/references/validation.md).

## When to use it

Software with users, stories and criteria someone can observe. It is not for a
project that grows by revision rather than by feature, such as a library of
prose or a skill. This repository is one of those, so it doesn't use groundwork
on itself; its changelog does that job.

## How it was measured

Versions 0.7.0 and 0.8.0 ran the same 11 cases on the same model. Version
0.7.0 repeated 9 mistakes. Both versions handled the other two cases correctly.
The chart shows five more runs per version for each of three cases on
DeepSeek V4 Flash.

In ten runs per version, 0.8.0 reported blocked work more often because it
reopened criteria. A rule to curb those reports increased them and was removed.
See the [run results in the changelog](CHANGELOG.md).

## Working language

Groundwork writes documents in your language unless you specify another. It
uses the repository's naming convention. New projects use English file names
for English documents and Spanish names for other languages unless you specify
a convention. Identifiers and mode names (`new-project`, `adopt`, `new-feature`)
stay fixed.

## Limitations

- **Tools load different instructions.** A request like "the app won't start"
  may never load the skill. Check shared and local rules in fresh sessions
  of each client at the root and in affected subdirectories. Groundwork
  reports which checks it lacked access or permission to run.
- **A handoff can lose criteria.** Check the recipient got the IDs, wording
  and thresholds. A handoff grants no permission.
- **After a long session the skill can drop out of context entirely.** Keeping
  `SKILL.md` under the size that survives compaction helps only when it is
  re-loaded at all.
- **Nothing forces the checker to run.** There is no hook or CI step.
- **The evidence can't be re-run by others.** The eval suite and the test
  scenarios are not in this repository.

## Repository layout

```
.
├── skills/groundwork/      -> the skill, which is what you install
│   ├── SKILL.md            -> the rules
│   ├── references/         -> interview, templates, methodology, checklist, rationale
│   └── scripts/            -> check_docs.py, selftest_docs.py
├── assets/                 -> images for this README
└── CHANGELOG.md            -> every rule and the failure that produced it
```

Every rule exists because something went wrong without it. Read the changelog
before you remove one.

## License

Apache-2.0
