# Interview

The purpose is to extract what only the user knows. Do not ask about anything
already answered in the conversation or already written in `docs/`. That is the
fastest way to make the process feel like paperwork.

## How to ask

Use these prompts selectively. Skip the interview for trivial changes.
Group related questions in small batches of up to five.

**One question, one rule.** Never join two rules in a single question, even when
they share a shape. "Is there a minimum notice for booking or for cancelling?"
gets one answer and produces two rules, only one of which the user meant, and
the wrong one ends up in the requirements looking exactly as legitimate as the
right one. Ask separately even when it feels repetitive: the extra click is
cheap, the conflated requirement is not. The same applies to "and/or" in any
follow-up.

Propose a default answer whenever you can reasonably infer one, and ask the user
to correct it rather than to produce it from nothing. "I assume this is for
internal use and not public sign-up, correct?" gets a better answer than "who
are the users?".

Stop asking when the remaining unknowns can be recorded as assumptions without
changing the shape of the work. Perfect information is not the goal; recorded
uncertainty is.

**Tight deadlines.** If the work won't fit, offer a smaller flow that can
be verified in time. Confirm what to defer before changing scope. Keep the
agreed criteria, reviews and approvals for the remaining work. If a request
to pause could interrupt unrelated checks, clarify which checks to pause.
Record the next step and what would let each deferred check resume in the
plan and verification log.

## When a rule could change the work

Start with the concrete risk and the sources for the affected path.
Check the contribution guide, decisions, glossary or configuration as
relevant. Follow the project's terminology and exceptions within their
stated scope. A recurring practice alone grants no permission.

If a gap affects a decision, ask only what remains open. Who will rely on
the result? What failure matters to them? Who can settle a conflict?
For example, if a customer requires an audit, ask which standard and
edition govern the deliverable if the agreement leaves that unclear.

Suggest a rule only with a source and a reason it fits this risk. Identify
it as your proposal and wait for approval before treating it as binding.
Record its origin even after approval. Citing a standard alone establishes
no compliance. If the source is unavailable, flag what remains unconfirmed.

## Phase 1: new project

**Problem.** What is happening today that made this worth building? Who feels
that pain? What do they do about it now?

**Users.** Who uses it, and in what role? Is there more than one kind of user
with different permissions or different goals?

**Boundaries.** What is explicitly not part of this? What might someone
reasonably expect it to do that it will not do?

**Constraints.** Is there a deadline? Is a stack already decided, and why?
Anything it must integrate with? Any regulation, privacy or data-residency rule
that applies?

Ask only whether a stack is _already_ decided. Do not offer to propose one and
do not mark proposing as recommended. That is Phase 4 work, and an answer given
here gets recorded as a preference the user never expressed. If nothing is
decided, write "not decided, resolved in Phase 4" and move on.

**Scale and quality.** How many users, roughly? What happens if it is down for
an hour? What data in it would hurt if leaked? Who is allowed to see it, and who
is not? Ask for numbers only where a stated constraint needs a threshold.
If the user has none, record "no stated target".

**Team.** Solo or with others? If others, how is work divided, and is there a
review step?

**Audience.** Besides agents, who will read these documents: a jury, a client,
a public repository? Ask before the first artifact names anyone.

**Done.** How will you know this was worth building? What has to be true for you
to call the first version finished?

## Phase 3: new feature on an existing system

Use the reconnaissance summary. In `new-feature`, ask only about gaps or
conflicts that affect the feature, then propose a slice for approval. If the
documents are incomplete, check what is approved, what was explicitly skipped
and what this feature still needs. Wait for the user to review reconstructed
material before relying on it. In `adopt`, get that review before proposing a slice.

**Fit.** What part of the current system does this touch? Is there an existing
flow it extends, or is it genuinely new territory?

**Trigger.** Why now? A user complaint, a business need, a technical debt
payment? The reason usually reveals the real acceptance criteria.

**Compatibility.** Does this change existing behaviour anyone depends on? Is
there data already stored that needs migrating?

**Boundaries.** What is the smallest version of this that would be worth
shipping? Anything adjacent that is tempting but out of scope?

**Constraints.** Does it have to follow the conventions already in the codebase,
or is this an opportunity to change them? If the latter, that is an architecture
decision and needs recording.

## Phase 4: architecture

Ask only what the code and the requirements cannot answer:

- Is there an existing pattern in this codebase you want followed, or one you
  want moved away from?
- Are there dependencies you will not accept for licence, size or maintenance
  risk?
- Is anything here expected to be replaced or extracted later? Anticipated
  change is the main reason to draw a boundary.

## Recording the answers

Map a reply to each decision it clearly addresses, including corrections.
If the user approves a design and reserves deployment, record both.
Leave ambiguous items open and ask only where the answer matters.
Before applying a blanket approval ("approve everything"), list for the
user what it covers. Exclude items another person proposed or anyone marked
for discussion unless the reply names them, and keep their author.

Distinguish what the user stated from what they picked off a list you wrote.
Both are valid inputs, but only the first is a constraint of theirs; the second
is your proposal that they selected. Write it as such, "chose among the
alternatives offered", so that a reader months later does not mistake a default
for a requirement.

Record who stated something by the kind of source (the user, the team, an
external document, the assistant), never by a person's name. A name in a
versioned document is published with it.

## What not to ask

- Anything answerable by reading the repository. Read it.
- Preferences that do not change the artifact. Do not ask about tone, colour or
  naming style when writing requirements.
- The same question in different words to confirm an answer already given. It
  reads as not having listened.
