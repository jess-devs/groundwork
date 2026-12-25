# Validation

Run the relevant checklist before presenting an artifact. Fix what you are
authorized to fix. In read-only work report gaps without edits. Leave missing
information as an open question.

Resolve `scripts/check_docs.py` relative to the loaded `SKILL.md`. Run it
from the project root against the agreed documentation directory. Report
the expected path if missing. Review issues marked `[checker]` alongside
the remaining items, which require manual review.

Follow the report format in `SKILL.md` outside the artifact. Skip reports
in simulations. Use numbers only after `--count <file>` returns the total
for `Every artifact` and the file's own section and you review every item.
Otherwise report validation pending and name the missing checks without
numbers. Identify each fixed or open checklist item. Report findings and
acceptance criterion results separately.

Apply the same checklist to both [file names](templates.md#names-and-language).
For example, `--count stories.md` and `--count historias.md` both include the
common and story checks.

Use these Markdown conventions for the checker.

- Under a `HU-` heading, list requirement IDs with `Covers:` or `Cubre:`.
  On the first line, you can also use `Couvre : RF-01, RNF-02`. To count a
  linked ID toward coverage, link to the feature's own requirements file.
- Declare each `CA-<story-number>.<n>` at the start of a list item in its
  story. An ID immediately after a leading checkbox (`[ ]`, `[x]` or `[X]`)
  also declares a criterion, including in tracking sections outside `Notes`
  or `Notas`. The checker skips declarations and coverage fields in those
  notes sections, including under nested headings. Record verification
  results in the quality log. Story status comes from `**Status.**`,
  `**Estado.**` or `**Statut.**`. All three labels also accept a colon after
  the bold text, as in `**Status**: verified`. The last such field outside
  `Notes` or `Notas` wins. A missing field appears as `?`.
- Put the story, criterion, result, date and evidence in that order. Along with
  `Result` and `Resultado`, the checker accepts `Estado`, `Outcome` and
  `Veredicto` as result column headings. It skips measurement tables with
  headings such as `Duration` and flags unfamiliar result headings on rows
  with story or criterion IDs. See the [verification template](templates.md#04-calidadmd).
- Begin the criterion cell with the IDs to update. Separate IDs with commas.
  The last ID can follow `and` or `y`, as in `CA-01.1, CA-01.2, and CA-01.3`.
  For an ascending range within a story, use `CA-01.1 to CA-01.3` or
  `CA-01.1 a CA-01.3`. Use the IDs exactly as declared. Range expansion
  requires digits `0`–`9` in both suffixes and consistent padding. The first
  suffix sets the minimum width, so `CA-01.09 to CA-01.11` starts at `.09`
  and `CA-01.9 to CA-01.11` starts at `.9`. A descending range or a range
  that violates either expansion rule invalidates the entire row. For
  example, `CA-01.01 to CA-01.3` has inconsistent padding. A range with
  identical endpoint IDs is treated as a single ID.
- Use a complete ID for each item and both ends of a range. A missing or
  trailing separator, an empty item or a malformed ID invalidates the whole
  row. For example, `CA-01.1 CA-01.2`, `CA-01.1 to 3` and `CA-01.1.2` are
  invalid. A description can follow the list. After a comma, the checker
  reads `ca 3 veces` as a malformed ID. Use a colon or em dash before text
  that resembles an ID or refers to another criterion. `CA-01.1, boot store`,
  `CA-01.1: ca 3 veces` and `CA-01.1 — see CA-01.2` update only `CA-01.1`.
- The checker rejects ranges longer than the number of distinct criterion
  IDs declared for that story before expanding them. Every ID in the row,
  including each ID inside a range, must have exactly one declaration and
  belong to a story listed in the first cell. If any check fails, the whole
  row is skipped and previous results stand. Repeated IDs count once.
- `--status` summarizes the last valid result for each criterion. It reports
  unknown result codes until a later valid row replaces them. Incomplete
  rows remain errors. A date or evidence cell containing only `-`, `–` or `—`
  counts as empty. Review flagged rows before relying on the totals. Read the
  original log to check past results and judge the evidence.
- `--status` checks stories whose full status is `verified` or `verificada`,
  ignoring case. It exits with code 1 if any criterion failed, is blocked or
  lacks a valid result. Ambiguous IDs and invalid results keep their own
  diagnostics. Reopen the story or record a new observation as appropriate.
  Other labels are left uninterpreted. An open story can have all its criteria
  passing while it awaits review. The checker never changes the documents.
- Simple relative Markdown links resolve from the containing file. For code
  spans, qualify local directory pointers with `./`, `../`, `docs/` or
  `features/`. Bare directory examples and generic feature file names in
  project indexes can be descriptive. Check anchors and unusual paths by hand.
  User-supplied material under `references/` or `referencias/` is skipped.

### Upgrading decision indexes

Earlier versions inferred decision numbering from story IDs. If a duplicate
appears after an upgrade or merge, compare the decisions and their references.
For independent feature sequences, [declare local numbering](templates.md#decision-numbering)
in each affected file and index each occurrence by ID and path. Keep the
existing IDs. For an accidental collision, give the new decision an unused
global ID and update its references and index entry. Preserve the history
of superseded decisions. Run the checker again on the combined tree.
After any merge, run the checker for duplicate story and requirement IDs.
If more than one feature starts at `HU-01`, story and requirement IDs are
per feature and the checker accepts repeats across features.

## Before opening any phase

- [ ] Does the change warrant new documentation? For a typo or another
      small change that needs none, take the short path. Skip new phases,
      interviews and instruction migration. Follow local rules and stay
      within the authorized scope.

## Every artifact

- [ ] Written in the user's working language.
- [ ] Self-contained: understandable by someone who has this repository and
      nothing else. No references to "what we discussed".
- [ ] Inferred statements marked as inferred.
- [ ] No content invented to fill a section. An empty section with a note is
      better than a plausible fabrication.
- [ ] [checker] Header block present on every artifact without exception,
      including `decisiones.md`, with an honest status. A document the user
      has not approved is never `aprobado`/`approved`, even with permission
      to implement.
- [ ] [checker] Every internal reference points to something that exists: a
      file, a section, an identifier. Broken pointers are the most common
      self-sufficiency failure.
- [ ] No leftover text from an earlier edit: no explanation of a state nothing
      is in, no reference to a section since removed.
- [ ] No credential, token or connection string anywhere in the file.

## 00-contexto.md

- [ ] The problem is stated without naming a solution.
- [ ] Every user type listed has a stated need.
- [ ] The methodology has a name, a reason and a consequences line.
- [ ] The reason references specific factors of this project, not general
      properties of the framework.
- [ ] Terms match the applicable product or technical glossary. Link to
      existing definitions and keep usage consistent across artifacts.

## 01-alcance.md

- [ ] "Out of scope" is not empty. If nothing was excluded, nothing was decided.
- [ ] Each in-scope item is concrete enough to be recognisably done or not done.
- [ ] Assumptions are listed separately from confirmed facts.

## 02-requisitos.md and features/*/requisitos.md

- [ ] Every requirement has a unique identifier.
- [ ] Every non-functional requirement has a measurable threshold.
- [ ] Every non-functional requirement has a source traceable to something the
      user said. Delete or query any that were generated by habit.
- [ ] No requirement specifies an implementation. "Store passwords hashed with
      bcrypt" is a decision; the requirement is that stored credentials must not
      be recoverable.
- [ ] Feature requirements reference the system requirement they refine.
- [ ] No feature requirement adds scope its parent does not have. A refinement
      narrows; if it broadens, it belongs in `02-requisitos.md` first.

## features/*/historias.md

- [ ] Every story references at least one requirement.
- [ ] [checker] Every requirement in the feature is covered by at least one
      story. List any that are not.
- [ ] [checker] Every story has at least one acceptance criterion.
- [ ] Every criterion carries a `CA-<story-number>.<n>` identifier (e.g.
      `CA-01.1`), referenced by ID in `04-calidad.md`.
- [ ] Every criterion is checkable by observation, without interpretation. Apply
      the test: could two people disagree about whether it passed? If so,
      rewrite it.
- [ ] Non-functional requirements have stories too.
- [ ] No criterion describes how the code works internally. Criteria describe
      observable behaviour.

## Feature slicing (before writing any feature artifact)

- [ ] The slice serves one user role and one coherent flow.
- [ ] Roughly six stories or fewer.
- [ ] Named for what the user gets, not for the release.
- [ ] If everything landed in one slice, that was a decision. Justify it or
      split.

## features/*/plan.md

- [ ] The order is justified, not alphabetical or arbitrary.
- [ ] Dependencies between stories are stated.
- [ ] At a pause or transfer, the plan keeps only the durable next step and
      order; session state goes in a handoff note that names which clients
      can read it. The handoff specifies authorized
      actions, reserved approvals, who can grant them and the need for
      permission before external effects. Include an expiry only if specified.
      The assignment spells out rule 4 if external effects, recoverable
      resources or cleanup are possible. Pending cleanup has a safe reference
      only. Any authority to take over cleanup is explicit.
- [ ] A recipient without Groundwork gets the mode, revision, next step,
      applicable rules with sources and scope, required reviews and stop
      conditions. Include each criterion's ID, text, threshold and current
      evidence or gap. Identify decisive external facts by source and time
      checked or mark them unconfirmed. Cited sources are readable by the
      recipient at that revision, or their text is included.
- [ ] Each part of a reply is applied to the right decision, permission or
      observation. No one-time grant carries into a new task. Ask only for
      unresolved items.
- [ ] Assignment section present only if the team is a group.

## 03-arquitectura.md and decisiones.md

- [ ] [checker] Every repeated decision ID belongs to distinct features with
      local numbering. Each has its own index entry with the matching path.
- [ ] Links to repeated IDs from other features point to the intended decision.
- [ ] Each decision lists alternatives that were genuinely considered. A single
      alternative named only to be dismissed is not a comparison.
- [ ] Each decision states its consequences, including costs. A decision with
      only benefits was not analysed.
- [ ] No decision contradicts an active decision elsewhere. If it does, the
      older one is marked superseded.
- [ ] Conventions link to applicable sources. Compare them with the code,
      record deviations as decisions and keep exceptions within their
      approved scope. Language and common practice alone establish no obligation.
- [ ] A proposed standard addresses a concrete risk. Preserve the source,
      proposer and approval status. Check any claim of compliance against
      evidence for the stated scope.

## 04-calidad.md

- [ ] Every quality attribute traces to a non-functional requirement.
- [ ] Each row identifies the criteria its evidence covers. For shared work,
      the evidence names the observer, revision and action behind the result.
- [ ] Failures are recorded, not removed.

## Before implementation

- [ ] The story being implemented exists and is approved.
- [ ] Its acceptance criteria have been read in this session.
- [ ] Any new structural element has a decision recorded.

### Before a decision or delivery

- [ ] Verify only the external facts the action depends on. Record the
      authoritative source and time checked, or mark the fact unconfirmed
      if access is missing. Recheck after changes or conflicting reports.
- [ ] For delivery, compare the required path with effective visibility,
      permissions, source and target branches, event filters and required
      check names. If a PR to `develop` needs a check that runs only for
      `main`, cite both sources, name the missing check and identify who
      can resolve the conflict. Pause only affected work. A clean structural
      report grants no exception or authority to change remote policy.

## After any phase or story that changed reality

- [ ] Scope discovered later is in `01-alcance.md`, and the open questions it
      answers are marked resolved.
- [ ] `plan.md` matches the order and dependencies actually followed.
- [ ] [checker] The decision index in `03-arquitectura.md` lists every decision
      recorded.
- [ ] Root `AGENTS.md` holds the Groundwork rules and current index with working
      links, or an unresolved migration is reported. Existing project
      `CLAUDE.md` imports it once without cycles.
- [ ] Review the [migration](templates.md#repository-instructions) for
      preserved scope, client rules, links, order and concurrent edits.
      Repeating it changes nothing. Distinguish tested client behavior
      from file inspection.
- [ ] No two artifacts contradict each other.
- [ ] Each piece of content is in the artifact that owns it: criteria and
      results in `04-calidad.md`, decisions in `decisiones.md`, order in
      `plan.md`. Environment troubleshooting belongs in none of them.

## After another skill or agent produced the work

- [ ] Every acceptance criterion its work covers has been verified and logged.
- [ ] Decisions it took are in `decisiones.md`, including ones it took on its
      own initiative.
- [ ] Gaps it exposed that no criterion covers are named, not absorbed.
- [ ] Artifacts it wrote are linked from the repository instructions with
      what they govern.

## Before closing a story

- [ ] Run `--status docs/` and confirm each criterion has a current passing
      observation. Check the repository's required reviews and other closing
      conditions separately. Leave the story open until all are met.
- [ ] Each criterion checked individually and recorded as pass, fail or blocked,
      never a partial result. Evidence from a stand-in (mock, self-check,
      offscreen render, fake server) for a component the criterion names is
      `blocked`, even when it shows a failure; report that failure as a
      defect and say what would confirm it. An automated test that runs the
      real components and checks the observable outcome counts, with its
      name, revision and output. Only the user judges how something looks or
      feels; your reading of captured output is not that judgement. What the
      user reports is recorded as theirs. A change reopens only criteria whose
      observed behaviour it can affect. If the result depends on a reading the
      criterion does not fix, or on inputs outside the approved data, say so
      in the evidence and ask whether to rewrite the criterion.
- [ ] Compare the integrated changes with the revision tested. Check for
      missing commits, changes to verified code and late reports of interference.
      For each affected criterion, append a `blocked` row naming what changed
      and reopen its story. Repeat only the affected checks. Keep independent
      observations that still apply.
- [ ] Every `pass` cites something observed, not something inferred. If the
      evidence is a design guarantee, a library's behaviour, or a code review,
      the result is `blocked`.
- [ ] When the behaviour comes from something non-deterministic (a language
      model, a random source, a network race), the evidence says how many runs
      it rests on ("19 of 20 runs"), and a criterion that must always hold
      passes only if every run held. Run it at least twenty times, or say why
      fewer. One run is a sample, not a result.
- [ ] Any criterion nobody could ever observe is rewritten, not approved. A
      criterion that could be observed with a resource you do not have is not
      rewritten: it is `blocked`, and the resource is named.
- [ ] The blocked criteria are gathered into one request naming what would
      unblock them, not left as scattered rows for the user to reassemble.
- [ ] Each external effect had prior permission. One request grouped known
      gaps for creation, removal and irreversible effects per story. New
      effects were checked without asking again for current permissions.
      Checks lacking permission stayed blocked.
- [ ] Each resource that could survive an interruption, including processes
      and servers, has a recoverable, approved private creation record with
      its exact reference (prefer an opaque ID), environment, run or revision
      and authorized scope. Isolated fixtures that cannot survive interruption
      need no record. No secrets were stored. Only indispensable personal
      data went into the private record. Versioned documents omit sensitive
      details. After interruption, only conclusive creation evidence allowed
      reconstruction. Otherwise the resource stayed untouched even with
      permission.
- [ ] Each removal matched that record and stayed within the creating session
      or an explicitly authorized handoff. Identity, ownership, dependencies
      and permission were rechecked. The user received advance notice of
      exact removals over an appropriate channel. Pre-existing, reused,
      externally changed, needed or uncertain resources stayed untouched.
- [ ] The story distinguishes verified restoration, pending or failed cleanup
      and irreversible effects. Unverified cleanup stayed pending. Any retry
      followed a check of the current state. The story explains what remains
      and why. Cancellation stopped work and pending items were reported
      where possible. On return, pending work and authority were rechecked.
      Any cleanup instructions were needed and safe for the exact target.
      Any commands were checked for syntax and scope.
- [ ] Status updated in `historias.md` _and_ in `04-calidad.md`. Both, always.
- [ ] For each reopened criterion, check every condition against the
      revision. Attribute new observations precisely and justify reuse of
      earlier evidence. Keep uncovered parts blocked. Reconcile story and
      plan summaries with the latest valid log entries and approvals.
      Retain history and remove obsolete requests from current summaries.
- [ ] Any decision taken while implementing is in `decisiones.md`, including
      the small ones: a renamed file the framework forced, a changed shape of a
      shared type, a new config flag.
