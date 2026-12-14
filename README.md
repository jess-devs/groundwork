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
the skill for every project, so `npx skills update` keeps it current.

- Leave out `-g` to install it in the current project only.
- Add `--agent claude-code` to install for one agent only.
- `npx skills update` updates it, and `npx skills remove groundwork` removes it.

Without the CLI, copy the directory:

```sh
git clone https://github.com/jess-devs/groundwork.git
cp -r groundwork/skills/groundwork ~/.claude/skills/groundwork
```

It follows the open Agent Skills standard, so the same directory works in other
agent CLIs.

## How it works

Groundwork keeps these files in step with the code. This example uses Spanish
names. The [templates](skills/groundwork/references/templates.md#names-and-language)
list their English equivalents.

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

1. No code without a story.
2. Record any decision someone could later want to reverse.
3. Verify by observation. What could not be observed is `blocked`, not passed.

A change smaller than its documentation skips the process.

### The checker

```sh
python <skill directory>/scripts/check_docs.py docs/
```

It fails on references to requirements, stories, criteria or decisions that
don't exist, identifiers defined twice, requirements no story covers, stories
with no criterion, and pointers to missing files. Two more modes:

- `--status docs/` lists story statuses and counts the last valid result
  per criterion in file order. A grouped row can reopen several criteria.
  A later individual row updates only its own criterion. The report lists
  failures, blockers and criteria without a result separately. It points to
  file and line numbers and leaves evidence in the log. If several features
  declare the same criterion ID, the report names them and excludes the ID
  from the totals.
- `--count <file>` gives the number of checklist items that apply to a file.

All modes accept Spanish and English names in the same tree. Both names for
one artifact in its designated folder are a conflict. A recognized project with
no stories yet gets an explicit message from `--status` and exits with 0.
Structural problems in a check or ambiguous or unreadable records in a status
report return 1. Treat totals in a report with errors as historical until
you check the flagged rows. A missing directory or file access error returns 2.

The [validation guide](skills/groundwork/references/validation.md) describes
the Markdown conventions the checker reads. A person still has to judge
whether a criterion is observable and the evidence supports it.

## When to use it

Software with users, stories and criteria someone can observe. It is not for a
project that grows by revision rather than by feature, such as a library of
prose or a skill. This repository is one of those, so it doesn't use groundwork
on itself; its changelog does that job.

## How it was measured

Each mistake above was replayed with 0.7.0 and 0.8.0 on the same model.
Version 0.7.0 made 9 of the 11 again. In the
other two, both versions did it right. Three of them were replayed five more
times per version on DeepSeek V4 Flash, which is what the chart shows.

In ten runs per version, 0.8.0 mentioned
blocked work more often, because it now reopens criteria. A rule written to
curb that made it worse and was removed. The [changelog](CHANGELOG.md) has
every run.

## Working language

Documents use your language unless you specify another. Existing conventions
stay in place. New projects use English file names for English documents and
Spanish names for Spanish documents. Other languages default to Spanish names
unless you specify a convention. Identifiers and the mode names
(`new-project`, `adopt`, `new-feature`) stay fixed.

## Limitations

- **The skill can't load on repository state.** An agent picks skills from the
  words of a request, so "the app won't start" never loads it. The three rules
  are also written into `AGENTS.md`, which tools read anyway.
- **Handing work to another skill doesn't carry the criteria.** Two rewordings
  didn't change that.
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
│   └── scripts/            -> check_docs.py
├── assets/                 -> images for this README
└── CHANGELOG.md            -> every rule and the failure that produced it
```

Every rule exists because something went wrong without it. Read the changelog
before you remove one.

## License

Apache-2.0
