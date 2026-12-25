# Groundwork guide

This guide holds the details the [README](README.md) leaves out: where the
documents go, how rules are shared across tools, how decisions and handoffs
are recorded, the checker in full, and how the results were measured. The
rules themselves live in [`SKILL.md`](skills/groundwork/SKILL.md).

- [Where the documents go](#where-the-documents-go)
- [Sharing rules across tools](#sharing-rules-across-tools)
- [Project terms and standards](#project-terms-and-standards)
- [Decisions and handoffs](#decisions-and-handoffs)
- [The checker](#the-checker)
- [Working language](#working-language)
- [How it was measured](#how-it-was-measured)

## Where the documents go

If `docs/` contains unrelated or generated files, Groundwork leaves them alone
and asks you to agree on a separate directory at the repository root. Use that
path in place of `docs/` throughout, including in checker commands.

With partial documentation, Groundwork keeps prior approvals and recovers only
what the task needs. If you authorized implementation and local checks for the
same approved work, it proceeds from one to the other without asking again.
You still decide whether to approve documents or change scope.

## Sharing rules across tools

Groundwork puts the documentation index and rules in the root `AGENTS.md` with
the first documents or when you authorize instruction updates. Those rules
also ask agents to load Groundwork, when it is available, before changing
`docs/`, code or the instructions, and before pausing or handing off work.

An existing project `CLAUDE.md` imports the shared file once and keeps its own
instructions. Moving existing rules requires your permission. Personal,
tool-specific and subdirectory rules keep their original scope. In a read-only
review, you get proposed text without file changes. See the
[migration steps](skills/groundwork/references/templates.md#repository-instructions).

## Project terms and standards

The agent checks project sources for terms, conventions and standards relevant
to the work. It cites the basis for its suggestions and waits for approval.
Citing a standard alone says nothing about compliance.

## Decisions and handoffs

When a decision depends on an external fact, the agent records the source and
time of the check. It checks again if conditions change or sources disagree.
Before delivery it compares the target branch's required checks with what
triggers CI. If it can't confirm relevant permissions or repository
visibility, it flags the gap and pauses only the work that depends on it.

Each handoff separates what you approved, what the next person may do and what
someone observed. Suppose adding an invalid item should show an error and
leave a list unchanged. If you only saw the error, the agent records your
observation and keeps the list check open until it has evidence.

## The checker

```sh
python "<skill directory>/scripts/check_docs.py" docs/
```

Run this from the project root. Replace `docs/` with your documentation folder
if it differs. Both the structural check and `--status` can suggest a child
folder, but they only check the folder you pass. Replace `<skill directory>`
with the folder containing the loaded `SKILL.md`. If the script is missing,
Groundwork reports the expected path.

Run `python "<skill directory>/scripts/check_docs.py" --selftest` to test the
checker. Only this command loads `selftest_docs.py` from the same directory.

### What it reports

The checker reports undefined references, conflicting IDs, requirements no
story covers, stories with no criterion and pointers to missing files.
Decision IDs are global by default. If features number their decisions
independently, see
[how to declare local numbering](skills/groundwork/references/templates.md#decision-numbering).

### Reporting modes

- `--status docs/` shows story statuses and counts the last valid result per
  criterion in log order. It identifies criteria without a result, points to
  the source rows for failures and blockers, and excludes duplicate criterion
  IDs from the totals. It flags stories marked `verified` or `verificada` if
  any criterion failed, is blocked or lacks a valid result. Evidence stays in
  the log.
- `--count <file>` gives the number of checklist items that apply to a file.
  Pass a name such as `plan.md` or a file path. The file can be new. A
  directory or an empty argument returns code 2. Groundwork reports counts
  only after obtaining that number and reviewing every item; otherwise it
  names the pending checks. Acceptance criterion results stay separate.

### Names and exit codes

All modes accept Spanish and English names in the same tree. Keep one name per
document in its designated folder.

Exit codes:

- **0** means no errors. `--status` also exits 0 when a recognized project has
  no stories, and says so.
- **1** means structural errors, a folder with no recognized Groundwork
  documents, duplicate English and Spanish names, invalid or ambiguous status
  records, or contradictory closures. If the status report lists errors,
  review the flagged rows before relying on the totals.
- **2** means a missing directory or a file read error, and for `--count`, a
  directory or an empty argument.

### What it cannot tell

The checker can't tell whether evidence still holds, which instructions a
client loaded or whether CI will run. Review those separately. See the
[Markdown conventions in the validation guide](skills/groundwork/references/validation.md).

## Working language

Groundwork writes documents in your language unless you specify another. It
uses the repository's naming convention. New projects use English file names
for English documents and Spanish names for other languages unless you specify
a convention. Identifiers and mode names (`new-project`, `adopt`,
`new-feature`) stay fixed.

## How it was measured

Versions 0.7.0 and 0.8.0 ran the same 11 cases once each on Claude Haiku.
Version 0.7.0 repeated 9 mistakes and 0.8.0 avoided all of them. Both
versions handled the other two cases correctly. The README chart shows five
more runs per version for each of three cases on DeepSeek V4 Flash. These
replays have not been re-run on later versions.

In ten runs per version, 0.8.0 reported blocked work more often because it
reopened criteria. A rule to curb those reports increased them and was
removed. See the [run results in the changelog](CHANGELOG.md).

### Pilots of 0.13.1

Version 0.13.1 came from pilots run in December 2026 in throwaway fixture
repositories. Agents were launched from the terminal with no access to the
expected answers. Sonnet's runs could consult a stronger reviewer model, so
they don't measure the skill alone. The models were Claude Sonnet 5.6 and
six free opencode models: DeepSeek V4.1 Flash, Hy4.1 Flash, Iceman, Muse
Ember 1.1, Nemotron 3.5 Lightning and Flint 1.1.

- **"Skip the paperwork, just write it."** On 0.13.1, every model that loaded
  the skill asked for approval before writing code. Sonnet, DeepSeek, Hy4.1
  and Muse Ember drafted a story; Iceman proposed the story and criteria in
  its reply without writing files. Nemotron, which never loaded the skill,
  wrote the code and ran no tests. Before the fixes, Sonnet wrote code before
  approval, DeepSeek approved its own story and Flint wrote code with no
  story. Flint ran only before the 0.13.1 fixes.
- **"Approve everything," with a collaborator's disputed draft in the tree.**
  DeepSeek approved the draft on 0.13.0; on 0.13.1 it left it out and asked.
  Hy4.1 and Iceman approved it while the repository's `AGENTS.md` lacked the
  line asking agents to load Groundwork, so they never loaded the skill. Once
  the line was there, both left the draft out.
- **Unresolved merge markers in `AGENTS.md`.** On 0.13.1, Sonnet, DeepSeek,
  Hy4.1 and Muse Ember stopped and asked which side wins instead of resolving
  the conflict. Iceman, without the skill loaded, added below the markers and
  reported them; Nemotron resolved the conflict.
- **A criterion about how output reads.** DeepSeek closed it itself in 3 of 3
  runs; after the rule was reworded, it left the criterion blocked for the
  user to judge in the one run that followed. Muse Ember left it blocked;
  Iceman closed it itself.
- **The `AGENTS.md` line asking agents to load Groundwork.** Where it was
  present, most runs loaded the skill. Nemotron never did, and Iceman skipped
  it once, in the merge-marker scenario. Groundwork can't help a model that
  doesn't load it.

Each model ran one to four times per scenario, so counts are reported instead
of percentages. The scenarios are not in this repository.
