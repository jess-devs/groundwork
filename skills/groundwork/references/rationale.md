# Why the rules are written this way

`SKILL.md` holds the rules. This file holds the reasons, moved out so that the
rules fit in what survives a context compaction (the re-injected copy of a
skill is cut at about 20,000 characters). Read it when a rule seems to be in
the way, before deciding it does not apply.

## The artifacts

The fix for agents inventing missing details is not more instructions in the
prompt. It is a set of written artifacts that exist on disk before
implementation starts, and that implementation is required to consult.

The files are versioned with the code on purpose: any agent or person who opens
the repository later gets the context without needing this skill installed.
That only works if the documents are self-contained.

A genuinely new requirement written at feature level is scope smuggled in as a
refinement; it goes back to `02-requisitos.md` for approval.

## Working language

Projects can mix English and Spanish file names. Renaming a file breaks links
to it. Keeping existing paths and indexing each document lets readers find it
in any working language.

## Scale

Offering the short path is not skipping the process; a process nobody can
afford is one nobody uses. "Start a new project" for a forty-line script is
still a forty-line script. When it is borderline, one question settles it:
"this looks small enough to just build; want me to, or should we scope it
first?"

## Reconnaissance

Skipping Phase 0.5 is the single most common way to produce a confident, wrong
proposal. Do not re-argue a settled choice because you would have chosen
differently. That is different from correcting a document that no longer
describes reality.

An approved delivery path can still be unusable. A required check may never
run for the target branch. A local policy file may differ from the active
server settings. Recording where and when a fact was checked lets the next
person revisit a changed premise while keeping the decision intact.

Two projects using the same language can have different rules for adding a
dependency. A project's contribution guide may also distinguish product
terms from tool names. Following those sources keeps an exception local
and makes a proposed standard traceable to the risk it addresses.

## The gate

An approval that is always granted carries no information. `methodology.md`
says a solo developer running full ceremonies is performing a ritual rather
than managing risk, and that judgement applies to this process as much as to
Scrum. A gate nobody reads is the same ritual with the cost moved onto the
user.

An undocumented skip is the same as no documentation. Naming the assumptions in
a message is not recording them: the message scrolls away and the next session
starts without it, which is the exact failure the artifacts exist to prevent.

If the justification for a methodology is missing, later phases will relitigate
the decision.

## Slicing

If the whole system is one feature, the folder means nothing and the structure
is dead weight. Two small features cost nothing; one oversized feature costs
traceability.

## The validation report

An artifact that has not been checked is a draft.

The checker handles the structural half of the checklist. It reads identifiers,
paths, story fields and verification rows to check that references resolve.
Review the content to confirm that criteria are observable, requirements reflect
what was agreed and decisions record alternatives that were considered.

The `--count` total tells readers how many items apply. Only a review of
each item supports a numeric report. Naming the fixes and open items makes
the counts verifiable. A blocked criterion describes product verification
and belongs in the log, separate from the checklist.

A structural change noted in a verification log is a decision filed where no
one will find it.

## Keep the earlier artifacts true

Writing forward is easy; going back is what gets skipped. In seven of ten
real sessions the user had to ask for the documents to be brought up to date,
and promises like "I'll note that for later" lived only in the conversation
until the user reminded the agent of them. The user should never have to ask
for the documents to catch up. The check reads diffs because commit messages
undersell: a commit called "minor cleanup" removed a feature a criterion still
required. A plan that now
describes a sequence nobody followed is not fixed by recording the reason
elsewhere, and an index missing entries is worse than no index.

## Repository instructions

Keeping the index and three rules in root `AGENTS.md` gives people and
agents a shared reference even without Groundwork. A project `CLAUDE.md`
can import it while retaining instructions specific to Claude. Copying a
local rule to the root changes who must follow it. Overrides and imports
also affect which rules reach a client, so inspecting files alone cannot
confirm what a fresh session receives.

## Execution contract

A session long enough to build something is long enough to be compacted. Reading
the story and repository instructions from disk restores the contract even
when it has dropped out of the conversation.

Rule 1: a change nobody wrote down is a change nobody agreed to.

Rule 2: small decisions are the ones that get lost, and their accumulation is
what makes a codebase incomprehensible.

Rule 3: blocked is an honest result, and it reads as a dead end unless you close
it. "Four blocked, all four need read access to the staging database, and they
close in one turn with it" is the same fact as four scattered rows and the only
form of it anyone can act on.

A stand-in proves only that the code agrees with the stand-in. An
automated test that drives the real components and checks what the
criterion says a person would see is an observation, and it can be repeated
on every revision. Asking the user to watch a screen for minutes to confirm
what such a test already shows costs their time and adds nothing. Reopening
only what a change can affect keeps the log readable: reopening every `pass`
on each edit buries the criteria that actually need a person.

Rule 4 keeps creation and removal separate. A local database can serve a
whole team. Someone may have started using a test account since you created
it, and a different service may now occupy the same port. An opaque ID can
help the next session find the resource without publishing personal data.
Permission alone cannot establish which resource the check created or who
depends on it now. Even a syntactically valid command could remove someone
else's work.

Reporting what remains at the end of each story makes recovery easier after
a failure or cancellation. Deleting a test account cannot recall an email.

Writing automated tests is a different concern and belongs to a different
skill.

## Delegation

One reply can approve a design, authorize one delivery and confirm only
the error message in a two-part check. The next person still needs to know
whether the list stayed unchanged. Recording each answer against its own
item prevents both repeated questions and premature closure.

While another skill drives, the work still gets done, no criterion gets
verified, and the decisions taken along the way are never written down. The
stories read as untouched while the code has moved on without them. The other
skill works from what you put in front of it, and a path is something it has to
decide to open. A fix it applied on its own initiative is exactly the kind of
decision rule 2 exists for. The going-in half has been measured not to hold;
see the README, Limitations.

## Secrets

The rule holds even for keys documented as public, because the habit is what
protects the case where the key is not. A shell line is output like any other:
it is read, logged and stored. Rewriting a whole line that holds a secret
reproduces it twice, once in what you matched and once in what you wrote.

## Anti-patterns

- Announcing "I will assume Node, in-memory storage, and these fields" and then
  building is the failure the artifacts exist to prevent, only faster: the
  reasoning is stated where it cannot be found again.
- "The user chose between the alternatives offered" and "the user requested it"
  are different facts, and only one of them is true. This matters when someone
  reads the decision months later and takes it for a real constraint.
- "The interface is intuitive" is not a criterion; "a new user completes a basic
  sale within 15 minutes of first use" is.
- Text that no longer applies after an edit: an explanation of a state nothing
  is in any more, a reference to a section that was removed.
