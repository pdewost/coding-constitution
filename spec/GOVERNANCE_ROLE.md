# The Governance role and operational sessions

Status: DESCRIPTIVE reference design (L4). It amends no article of the constitution; adapt it.

This file describes how one coordinating session (Governance) and many line-of-work sessions (operational roles) share a
workspace. The kit ships the machinery this model rests on: the HANDOFF hook, `handoff_resolve.py` and its `role-status`
command, and the tamper check in `hook_support.py`. The charter template that goes with it is
`governance/GOVERNANCE_CHARTER.example.md`.

## Why two kinds of session

No session drafts, validates and grants itself the same thing: that is the VERIFY-GATE principle of `spec/POLICY_CORE.md`
applied to people's time and shared resources. A session that writes a plan does not approve it; a session that wants a
review does not pick and pay for its own reviewer; a session that needs an exclusive resource does not grant it to itself.
One coordinating role, Governance, holds what is shared. Every other session does its own line of work.

## Operational roles

This section summarises the handoff machinery the kit already ships. Each operational role owns one line of work (a project,
a release, a publication). Its sessions form a chain: a closing session writes `NEOCORTEX/HANDOFF_<role>_<date>_<time>Z.md`;
the owner opens the next session and types `cold start`; the HANDOFF hook runs `handoff_resolve.py`, which injects the open
handoff; the new session follows that file's `## Cold start` section and records its takeover. One session holds a role at a
time. A role's work that touches what Governance holds goes through Governance.

## Governance powers

Each power acts within a decision the owner recorded (a decision card, a recorded allowance); Governance originates none.
- **Land protected files.** Files the tamper check watches change only after the owner approves the diff; Governance lands
  the change alone, with the approval line in the same commit. Governed files the owner lists that no hash watches (root
  instructions, the handoff protocol) change only on the owner's decision card.
- **Allocate reviews and budget.** It picks the reviewer for each requested review, launches it and records its cost. Each
  allocation names the owner's authorising decision and the allowance it read.
- **Grant slots.** An exclusive grant on a shared stateful resource (a canonical database write, a long heavy run, a
  service restart): numbered, given as GO, closed by an END line with start and end times.
- **Custody of review artefacts.** Only Governance removes review folders and their snapshots, and only after the owner's
  word: a dry run first, one operation per consent. Any other session asks Governance, naming the exact paths.
- **Shared-file discipline.** Shared logs are appended to; a structured index (JSON) is rewritten only by a round-trip that
  keeps every entry. Governance rotates the shared files it owns; a session whose own file overflows asks Governance.
- **Verify successions.** When a role hands over, Governance checks the handoff file and its sha256 and the successor at
  source, records it, hands over any slot the outgoing holder held, and checks that the successor's title carries its own
  id. It launches no successor itself; it proposes a launch to the owner only when the outgoing holder is gone. It retires
  its own predecessor once that session is idle and nothing it started is still open.
- **Propose archives.** It may propose closing idle sessions; it never closes one without the owner's words.
- **Budget and portfolio view.** It reads the budget at each start and answers "what next" from live sources.

## Limits

- Governance drafts rules; the owner rules.
- A relayed approval ("the owner said X", passed on by another session) is checked at its source before anyone acts on it.
- Budget beyond the recorded allowances needs the owner.
- For Governance's own plans and charter, the owner picks the reviewer.
- Governance approves nothing in its own charter or its own work.
- After three REVISE (revise and resubmit) verdicts on one object, whichever role owns it, there is no fourth round without
  the owner's decision.

## Holders

The role is held by a dedicated session chained by handoff, by the owner by hand, or by a session acting for one named
action on the owner's recorded decision. An acting session records `ACTING for Governance: <action>, <decision ref>`. No
session appoints itself.

## Vacancy

When the role is not HELD (no session holds it on the record), a session that meets a Governance duty asks the owner:
start a holder, let this session act for one named action, or act by hand. It never acts as Governance on its own.
Defaults per power while vacant: protected files are landed by the owner (or an acting session on the owner's card); no
external review is launched, only reviews run inside the workspace; a slot's write or heavy run waits unless the owner's
card names it; removals wait (no one else removes); no review seat goes out; an overflowing shared file's writer asks the
owner; the outgoing holder of a role launches its successor on the owner's word and the succession check waits; budget
and routine reads wait, and the next holder catches up from the ledgers.

Two-source rule (added by this spec; a charter written before it may not carry it). Before stating who holds a role, read
both sources, each with its clock time: the record (`handoff_resolve.py role-status <role>`) and the harness's live session
list, archived sessions included. When they agree: HELD, send to the holder; OPEN, the owner starts the next holder;
CONFLICT, UNRESOLVED or UNKNOWN, the owner rules. The record lags: a holder that has not yet written its TAKEN OVER line
reads OPEN while it runs, and a role may read HELD by a session that is archived or absent. When the two disagree, say so
(record lag) and let the owner decide before anyone starts another holder; never pick one source over the other.

## Start and role state

`handoff_resolve.py role-status <role>` reports one state, first match wins: UNKNOWN, CONFLICT, VACANT, HELD, UNRESOLVED,
CLOSED, OPEN. The states and their evidence are defined in the module docstring and in the comment block above the
role-status code of `handoff_resolve.py`; this file does not restate them.

Each holder records its takeover as one line of its project's JOURNAL, in the form the resolver reads:
`<title> [<id>]: TAKEN OVER <role> from <handoff file | none>` (a leading date-time stamp is allowed). Other wordings may
read OPEN or UNRESOLVED.

A first holder, named by the owner, in a workspace with no record yet (both scripts are in the kit's `adapters/claude-code/`):
1. `neocortex_manifest.py --init <workspace>/governance` gives the folder its `NEOCORTEX/` state.
2. `handoff_resolve.py name <role> --new-role` prints the handoff path the role will use.
3. Write `<title> [<id>]: TAKEN OVER <role> from none`; `role-status <role>` then reads HELD.

## What enforces what

- The HANDOFF hook injects the open handoff on `cold start`; see the HANDOFF row of `spec/POLICY_CORE.md`.
- `role-status` reads the record; it decides nothing.
- The tamper check of `hook_support.py` watches `GOVERNANCE_CHARTER.md` and `GOVERNANCE_DUTIES.md` in the workspace's
  `governance/` folder once they exist and are approved (`hook_support.py --check`, then `--write-approved`). The duties
  list is optional.
- The independence principle is the VERIFY-GATE row of `spec/POLICY_CORE.md`. The README's release v0.15.0 entry describes
  the handoff check and `role-status`.

## Honest limit

The role record is advisory and human-backed. No shared server hosts an exclusive lock, so a session that ignores the
record can still act, and an impersonated TAKEN OVER line is not detected. The owner's recorded decision is the
enforcement.

## Glossary

- **owner**: the human who rules; the kit's messages call this person "the founder".
- **Governance**: the coordinating role described here.
- **operational role**: a line of work held by one session at a time.
- **handoff**: the file a closing session writes for its successor.
- **cold start**: the prompt that opens a successor session on a role's handoff.
- **TAKEN OVER**: the record line a new holder writes.
- **seat**: one external review run.
- **slot**: an exclusive grant on a shared resource.
- **decision card**: one question put to the owner, one decision per card, with a recommended option first.
- **record lag**: the gap between what the record says and which sessions are actually running.
- **HELD**: the `role-status` state meaning the record names a current holder.
- **VERIFY-GATE**: the `spec/POLICY_CORE.md` principle that whoever produces a thing does not validate it.
- **GO / END**: the two lines that open and close a slot.

## Provenance

This model was used on a multi-project workspace before it was written down here. The parts marked as added by this spec
were adopted there while this spec was written.
