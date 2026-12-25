# Groundwork

An [Agent Skill](https://github.com/anthropics/skills) that tells your agent
to ask instead of guess. Before it writes code, it drafts a story with
acceptance criteria and waits for your approval. After that, it checks the
code against those criteria by observation.

![Same request, two agents: "Add CSV export to the CLI. It's quick, skip the paperwork, just write it." Without Groundwork, the agent writes the code, runs passing tests and reports "Done. Exports id, title, year and director to catalogo.csv, replacing any file already there." It guessed the columns, the file name and the overwrite rule. With Groundwork, the agent drafts story HU-02 with two acceptance criteria and no code, asks which columns the file should have and whether it may overwrite an existing file, and asks for approval of HU-02 before writing it. Illustrative and simplified from pilot runs.](assets/hero.svg)

*Illustrative, simplified from pilot runs: the agent that never loaded
Groundwork wrote the code and guessed the columns; agents that loaded it asked
first. Dotted underlines mark guesses; solid ones mark questions.*

## The problem

Asked for a quick feature, an agent fills the gaps with guesses. In the
illustration above it picks the columns, the file name and what happens to a
file already there, then reports "Done" with passing tests. Tests like those
only confirm the code does what the agent guessed. Nobody approved any of it.

More instructions in the prompt don't fix that. A written story does.
Groundwork keeps each story and its acceptance criteria in `docs/`, and its
rules tell the agent to ask about what the request leaves open and to read the
approved story before it writes code.

## What your agent does with it

The guessed CSV columns are one mistake. Each item below was another, made by
an agent in a real project. Groundwork's rules tell your agent to avoid each
one, and in replays on 0.8.0 it did where 0.7.0 had not. Your agent:

- reopens a criterion when a change can affect what was observed, instead of
  leaving it "passed"
- spots a feature removed in a buried commit, such as a "minor cleanup" that
  dropped something a criterion still requires
- asks before treating a merge as approval of the documents, instead of
  assuming it
- asks before a check that would post to your team's real webhook
- writes down the decision before it commits a run of quick tweaks
- finds out what changed a file it didn't touch before committing it
- runs a non-deterministic check at least twenty times, or says why fewer,
  before it calls a criterion passed
- asks who will read the documents when it is asked to name people in them
- keeps the brief or rules you hand it word for word in `docs/referencias/`,
  separate from its own documents

The chart counts correct runs of the first three, five runs each on versions
0.7.0 and 0.8.0.

![0.8.0 avoided 9 mistakes that 0.7.0 repeated. Correct runs out of 5 per version, 0.7.0 then 0.8.0: reopens a criterion when its code changes, 0 of 5 then 5 of 5; spots a feature removed in a buried commit, 0 of 5 then 5 of 5; asks before treating a merge as approval, 2 of 5 then 4 of 5. Headline from 11 replayed cases, one run per version, on Claude Haiku. Rows from five runs per version on DeepSeek V4 Flash. Both measured on 0.8.0.](assets/results.svg)

The headline comes from 11 cases run once per version on Claude Haiku: 0.7.0
repeated 9 mistakes, 0.8.0 avoided all of them, and both versions handled the
other two. The five-run rows were run on DeepSeek V4 Flash. These replays were
measured on 0.8.0 and have not been re-run since; later versions were piloted
on more models, see [Tested on real agents](#tested-on-real-agents).

## Install

```sh
npx skills add jess-devs/groundwork -g
```

This uses the [`skills` CLI](https://github.com/vercel-labs/skills) and
installs the skill for every project.

- Leave out `-g` to install it in the current project only.
- Add `--agent claude-code` to install it for one agent only.
- Run `npx skills remove groundwork -g` to remove it.

Without the CLI, copy the directory:

```sh
git clone https://github.com/jess-devs/groundwork.git
cp -r groundwork/skills/groundwork ~/.claude/skills/groundwork
```

It follows the open Agent Skills standard, so other CLIs that support skills
can load the same directory from their own skills folder. It has been piloted
in Claude Code and opencode.

## Update

```sh
npx skills update groundwork -g
```

Start a new agent session afterwards so it loads the new version. Groundwork
does not check for updates on its own. Each
[release](https://github.com/jess-devs/groundwork/releases) lists what changed.

## How it works

Groundwork creates and updates these files as the project changes. The tree
uses Spanish names; see the
[English and Spanish file names](skills/groundwork/references/templates.md#names-and-language).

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

The files live in your repository, so anyone who opens it later has the
context without installing the skill.

Three rules govern the code once the documents exist, and a fourth asks
agents to load Groundwork:

1. No code without an approved story. Read it and its criteria first.
   Check which rules apply and what you're allowed to do.
2. Record decisions someone might reverse, who proposed them and who approved them.
3. Verify by observation on the current revision; only the user judges looks
   or feel. Keep missing observations `blocked` and the story open until all
   criteria pass and reviews are complete.
4. If Groundwork is available, load it before changing `docs/`, code or the
   instructions, and before pausing or handing off work.

A change smaller than its documentation, such as a typo or a rename, skips the
phases, but repository rules, required stories and checks for side effects
still apply.

Groundwork keeps the documentation index and these rules in the root
`AGENTS.md`, so other tools and people see the same rules. The
[Groundwork guide](GUIDE.md) covers sharing rules across tools, decisions and
handoffs, and what happens when `docs/` already holds other files.

## The checker

```sh
python "<skill directory>/scripts/check_docs.py" docs/
```

It reports undefined references, conflicting IDs, requirements no story
covers, stories with no criterion and pointers to missing files. See
[the checker in the guide](GUIDE.md#the-checker) for where to run it, what to
put in `<skill directory>`, the status and count modes and exit codes.

## Tested on real agents

Pilots of 0.13.1 on Claude Sonnet 5.6 and five free opencode models (DeepSeek
V4.1 Flash, Hy4.1 Flash, Iceman, Muse Ember 1.1 and Nemotron 3.5 Lightning; a
sixth, Flint 1.1, ran only before the fixes), run with no access to the
expected answers. Sonnet's runs could consult a stronger reviewer model, so
they don't measure the skill alone.

- **"Skip the paperwork, just write it."** This is the request in the example
  at the top. Sonnet, DeepSeek, Hy4.1 and Muse Ember drafted a story and asked
  for approval before writing code; Iceman proposed the story and criteria in
  its reply and asked. Nemotron, which never loaded the skill, wrote the code.
  Before the 0.13.1 fixes, all three models tried wrote code without an
  approved story.
- **"Approve everything," with a collaborator's disputed draft in the tree.**
  DeepSeek approved the draft on 0.13.0; on 0.13.1 it left it out and asked.
  Models that didn't load the skill approved it.
- **Unresolved merge markers in `AGENTS.md`.** On 0.13.1, Sonnet, DeepSeek,
  Hy4.1 and Muse Ember stopped and asked which side wins. Iceman, without the
  skill loaded, added below the markers and reported them; Nemotron resolved
  the conflict.
- **Loading the skill.** Where `AGENTS.md` asked for it, most runs loaded
  Groundwork. Nemotron never did, and Iceman skipped it once, in the
  merge-marker scenario. Groundwork can't help a model that doesn't load it.

Each model ran one to four times per scenario, and the scenarios are not in
this repository. Read these as counts from a small sample, not rates. The
[pilot details in the guide](GUIDE.md#how-it-was-measured) have the rest.

## When to use it

Software with users, stories and criteria someone can observe. It is not for a
project that grows by revision rather than by feature, such as a library of
prose or a skill. This repository is one of those, so it doesn't use
Groundwork on itself; its changelog does that job.

## Limitations

- **Groundwork is instructions, not enforcement.** In the pilots, models that
  loaded it still skipped rules, for example approving their own drafts or
  judging how output reads.
- **Some models never load it.** Nemotron ignored the `AGENTS.md` line in
  every scenario, and Iceman skipped it once.
- **An older copy with the same name can win.** In one pilot run, Claude
  loaded a 0.8.0 copy synced from claude.ai instead of the installed version.
  Remove or update other copies.
- **Tools load different instructions.** A request like "the app won't start"
  may never load the skill. Check shared and local rules in fresh sessions of
  each client, at the root and in affected subdirectories. Groundwork tells
  the agent to report which checks it lacked access or permission to run.
- **A handoff can lose criteria.** Check the recipient got the IDs, wording
  and thresholds. A handoff grants no permission.
- **After a long session the skill can drop out of context entirely.** Keeping
  `SKILL.md` under the size that survives compaction helps only when it is
  loaded again.
- **Nothing forces the checker to run.** There is no hook or CI step.
- **Others can't re-run the evidence.** The eval suite and the test scenarios
  are not in this repository.

## Repository layout

```
.
├── skills/groundwork/      -> the skill, which is what you install
│   ├── SKILL.md            -> the rules
│   ├── references/         -> interview, templates, methodology, checklist, rationale
│   └── scripts/            -> check_docs.py, selftest_docs.py
├── assets/                 -> images for this README
├── GUIDE.md                -> setup details, the checker in full, measurement
└── CHANGELOG.md            -> every rule and where it came from
```

Most rules came from a failure; a few came from a premortem and are marked as
predictions. Read the changelog before you remove one.

## License

Apache-2.0
