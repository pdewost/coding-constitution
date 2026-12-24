# The Governance role and operational sessions

Status: DESCRIPTIVE reference design (L4). It amends no article of the constitution; adapt it.

This file describes how one coordinating session (Governance) and many line-of-work sessions (operational roles) share a
workspace. The kit ships its machinery: the HANDOFF hook, `handoff_resolve.py` and its `role-status` command, and the tamper
check in `hook_support.py`. Its charter template is `governance/GOVERNANCE_CHARTER.example.md`.

## Why two kinds of session

No session drafts, validates and grants itself the same thing: that is the VERIFY-GATE principle of `spec/POLICY_CORE.md`
applied to people's time and shared resources. A session that writes a plan does not approve it; a session that wants a
review does not pick and pay for its own reviewer; a session that needs an exclusive resource does not grant it to itself.
One coordinating role, Governance, holds what is shared. Every other session does its own line of work.

## Operational roles

Each operational role owns one line of work (a project, a release, a publication). Its sessions form a chain: a closing
session writes `NEOCORTEX/HANDOFF_<role>_<date>_<time>Z.md`; the owner opens the next session and types `cold start`; the
HANDOFF hook runs `handoff_resolve.py`, which injects the open handoff; the new session follows that file's `## Cold start`
section and records its takeover. One session holds a role at a time. A role's work that touches what Governance holds goes
through Governance.

## Governance powers

Each power acts within a decision the owner recorded (a decision card, a recorded allowance); Governance originates none.
- **Land protected files.** Files the tamper check watches change only after the owner approves the diff; Governance lands
  the change alone, with the approval line in the same commit. Governed files the owner lists that no hash watches (root
  instructions, the handoff protocol) change only on the owner's decision card.
- **Allocate reviews and budget.** It picks the reviewer for each requested review, launches it and records its cost. Each
  allocation names the owner's authorising decision and the allowance it read.
- **Grant slots.** An exclusive grant on a shared stateful resource (a canonical database write, a long heavy run, a
  service restart): numbered, given as a GO line, closed by an END line with start and end times (forms in Channels).
- **Custody of review artefacts.** Only Governance removes review folders and their snapshots, and only after the owner's
  word: a dry run first, one operation per consent. Any other session asks Governance (an ASK line, answered by an ANSWER
  line; a message too where the harness has C-MSG), naming the exact paths.
- **Shared-file discipline.** Shared logs are appended to; a structured index (JSON) is rewritten only by a round-trip that
  keeps every entry. Governance rotates the shared files it owns; a session whose own file overflows asks Governance.
- **Verify successions.** When a role hands over, Governance checks the handoff file and its sha256 and the successor at
  source, records it, hands over any slot the outgoing holder held, and checks that the successor's title carries its own
  id. It launches no other role's successor; it proposes one to the owner only when the outgoing holder is gone. It retires
  its own predecessor once that session is idle and nothing it started is still open.
- **Propose archives.** It may propose closing idle sessions; it never closes one without the owner's words.
- **Budget and portfolio view.** It reads the budget at each start and answers "what next" from live sources.

## Limits

- Governance drafts rules; the owner rules.
- A relayed approval ("the owner said X", passed on by another session) is checked at its source before anyone acts on it.
  A relay is recorded as a RELAY line, a short paraphrase, never the message's content.
- Budget beyond the recorded allowances needs the owner.
- For Governance's own plans and charter, the owner picks the reviewer.
- Governance approves nothing in its own charter or its own work.
- After three REVISE (revise and resubmit) verdicts on one object, whichever role owns it, there is no fourth round without
  the owner's decision.

## Holders

The role is held by a dedicated session chained by handoff, by the owner by hand, or by a session acting for one named
action on the owner's recorded decision. An acting session records `ACTING for Governance: <action>, <decision ref>`. No
session appoints itself.

## Channels and capabilities

This section names each capability the dialog uses and the form the dialog takes
with it and without it. No rule here depends on a vendor.

| Capability | Used for | With it | Without it |
|---|---|---|---|
| C-LIST: list live sessions, archived included | The two-source rule (source 2); the successor's title check; listing the sub-sessions a closing holder started | Read the list, with its clock time | Source 2 is the owner's word, recorded as `source 2: owner <time>`; until it is recorded the role is SOURCE-2 PENDING. Sub-sessions: the closing holder lists them from its own record, or the owner names them |
| C-MSG: deliver a message to another session | START, GO, END, ASK, ANSWER and RELAY notices; the TAKEN OVER notice (only to the predecessor and to holders of an open item naming the role) | Write the record line, then send the message | Write the record line only; the receiver reads the live record at each turn start; the owner carries anything urgent by hand |
| C-ASK: put a question to the owner and get the answer in the session | Every "the owner rules", successor launches, archives | Ask; record the answer as an OWNER line | The owner answers wherever they work; the session that acts records the OWNER line before acting |
| C-SPAWN: start a session | Successor launch on the owner's word | The outgoing holder starts it. If it is refused, the owner uses the other column | The owner opens it and types `cold start`, by any path to the live workspace and its record (on the machine, or remotely if the setup allows; a repository copy must be up to date first). With no remote path, the owner must be at the machine and the role waits under Vacancy |
| C-NAME: set a session's title | The successor's title carries its id | Set it | The title lives in the TAKEN OVER line only |
| C-ARCHIVE: close another session | Retiring a predecessor; archives the owner asked for | Close it, then record an ARCHIVED line | The owner closes it; whoever records the decision writes the line |

**Record first.** The record line is the authoritative copy of a dialog act; a message is a notice of it. A message with no
line is UNRECORDED, not void: its sender writes the line in the same turn, and a receiver acts on it only once the line exists
or the owner confirms it.

**SOURCE-2 PENDING.** A two-source state, not a `role-status` output (the script's UNKNOWN keeps its own meaning: unreadable
evidence). While a role is SOURCE-2 PENDING, no one starts a holder for it and Governance gives no slot GO; reads and drafting
go on. It lifts when `source 2: owner <time>` is recorded. The owner's word holds for the session that recorded it until the
holder or the owner changes; a new session asks again.

**Waiting without messages.** A requester writes its START or ASK line and ends its turn; it resumes at its next turn start
by reading the record, or on the owner's word. Governance reads the live record at each turn start and answers every START
and ASK that has no answer line.

**The owner's way in.** A workspace keeps one way for the owner to start any role's successor without the outgoing holder:
remotely where the setup allows, otherwise at the machine. The charter names it.
1. Only the owner authorises a start, Governance's included: by starting it, or by a decision recorded as an OWNER line that
   the outgoing holder acts on. A relayed word, a timer or a peer acting unasked never does.
2. It is proven once a month by one start through that path, recorded as `OWNER <time>: way in proven, <path>`: a real
   succession, or a test session that reads the handoff (before the first one, the record) and takes nothing over. A change
   of the harness or of the remote access voids the proof. Without a valid one, the workspace counts as having no remote way
   in. Only this proof needs the line; the owner's other direct starts are not audited.
3. One session holds a role at a time: if the holder may be live, the two-source rule comes first. If the holder is gone
   and left no new handoff, the successor writes one itself, from the last handoff (if any) and the record, on the path
   `handoff_resolve.py name <role>` prints (`--new-role` for a first one), then takes over that new file, by its
   file name alone. Never take over the old one again: that reads CONFLICT or OPEN.
4. Where no hook answers `cold start`, the session runs `handoff_resolve.py resolve --root <workspace> --cwd <project>
   --role <role>` and follows what it prints.

**Governance as holder.** When Governance runs a slot itself, it writes START and END; no GO is needed, and the run is not
UNRECORDED for lacking one. Governance never writes END ACCEPTED for its own run (see Limits); acceptance is an OWNER line,
or the END stands unaccepted.

**Where the lines go.** START, ASK and their answers go in Governance's journal. Every session may append to that one file,
append-only, in the forms below only. Other acts go in the journal of the writer's own project.

**Forms.** `<stamp>` is `yyyy-mm-dd hh:mm:ss ZONE`, the zone named in the charter (UTC, CET or CEST); a line with no
zone, or with an unexpanded template, is invalid, and its writer appends a corrected line instead of rewriting it. Every
line starts with `- ` and carries the writer's `<title> [<id>]`. `<n>` is the slot number; `<ref>` is the stamp of the line answered.

| Act | Writer | Record line |
|---|---|---|
| TAKEN OVER | new holder | `<stamp> <title> [<id>]: TAKEN OVER <role> from <handoff file or none>` (exact line: Start and role state) |
| TAKEN OVER notice | the receiver, if it records it | `<stamp> <title> [<id>]: TAKEN OVER received from <title> [<id>]: <role>` (`role-status` skips it; with C-MSG it may stay a message) |
| START | any session | `<stamp> <title> [<id>]: SLOT START <resource>: <what>, <expected minutes>` |
| GO | Governance | `<stamp> <title> [<id>]: SLOT <n> GO to <title>: <conditions>, answers <ref>` |
| AMENDED GO | Governance, before the run starts | `<stamp> <title> [<id>]: SLOT <n> GO AMENDED: <what changed>` |
| END | slot holder | `<stamp> <title> [<id>]: SLOT <n> END <GREEN or RED>: <start>-<end>, exit <code>, "<summary line>"` |
| END ACCEPTED | Governance, never for its own run | `<stamp> <title> [<id>]: SLOT <n> END ACCEPTED <GREEN or RED>: <what red means, if red>` |
| END REFUSED | Governance | `<stamp> <title> [<id>]: SLOT <n> END REFUSED: <what evidence is missing>` |
| ASK | any session | `<stamp> <title> [<id>]: ASK Governance: <action>, <exact paths>` |
| ANSWER | Governance | `<stamp> <title> [<id>]: ANSWER <ref>: <GO or DECLINED>, <decision ref>` (a slot START is answered by GO) |
| RELAY | any session | `<stamp> <title> [<id>]: RELAY from <source>, <time>: <short paraphrase>` (never the message's content) |
| OWNER | the session the owner answered | `<stamp> <title> [<id>]: OWNER <time>: <decision, short>` |
| ARCHIVED | the session that closed it, or the recorder | `<stamp> <title> [<id>]: ARCHIVED <title> [<id>]: <decision ref>` |
| ACTING | a session on the owner's card | `<stamp> <title> [<id>]: ACTING for Governance: <action>, <decision ref>` |

## Vacancy

When the role is not HELD (no session holds it on the record), a session that meets a Governance duty asks the owner:
start a holder, let this session act for one named action, or act by hand. It never acts as Governance on its own.
Defaults per power while vacant: protected files are landed by the owner (or an acting session on the owner's card); no
external review is launched, only reviews run inside the workspace; a slot's write or heavy run waits unless the owner's
card names it; removals wait (no one else removes); no review seat goes out; an overflowing shared file's writer asks the
owner; the outgoing holder of a role launches its successor on the owner's word and the succession check waits; budget
and routine reads wait, and the next holder catches up from the ledgers.

Two-source rule (added by this spec; a charter written before it may not carry it). Before stating who holds a role, read
both sources, each with its clock time: the record (`handoff_resolve.py role-status <role>`) and, as source 2, the harness's
live session list, archived sessions included, where the harness has one (C-LIST); else the owner's word, recorded as
`source 2: owner <time>`; until then the role is SOURCE-2 PENDING (see Channels).
When they agree: HELD, write to the holder (a record line; a message too where the harness has C-MSG); OPEN, the next
holder starts on the owner's word; CONFLICT, UNRESOLVED or UNKNOWN, the owner rules. The record lags: a holder that has
not yet written its TAKEN OVER line reads OPEN while it runs, and a role may read HELD by a session that is archived or
absent. When the two disagree, say so (record lag) and let the owner decide before anyone starts another holder; never
pick one source over the other.

## Start and role state

`handoff_resolve.py role-status <role>` reports one state, first match wins: UNKNOWN, CONFLICT, VACANT, HELD, UNRESOLVED,
CLOSED, OPEN. The script's comments define them.

Each holder records its takeover as one line of its project's JOURNAL, in the form the resolver reads:
`- <stamp> <title> [<id>]: TAKEN OVER <role> from <handoff file | none>`. Required: the leading `- `, a zone
among UTC, CET and CEST, and the title `<Role> <d mon>` (three-letter month), with ` - 2`, ` - 3` for later sessions of that
day: `- <stamp> Example 5 jan [a1b2]: TAKEN OVER example from none`. Other wordings may read VACANT, OPEN or UNRESOLVED
(a missing zone goes unnoticed):
- the handoff is its file name alone, with no path and no quotes or backticks;
- the session id has no space and at most 64 characters; a word such as `no` or `will` in it or in the role
  name may void the line.

Never write `TAKEN OVER <role> from none` in any other entry: even a retraction may be read as a takeover.

A first holder, named by the owner, in a workspace with no record yet (both scripts are plain Python 3, standard library
only, and run under any harness; they ship in the kit's `adapters/claude-code/`):
1. `neocortex_manifest.py --init <workspace>/governance` gives the folder its `NEOCORTEX/` state.
2. `handoff_resolve.py name <role> --new-role` prints the handoff path the role will use.
3. Write the takeover line with `from none`; `role-status <role>` then reads HELD.

## What enforces what

- The HANDOFF hook injects the open handoff on `cold start`; see the HANDOFF row of `spec/POLICY_CORE.md`.
- `role-status` reads the record; it decides nothing.
- The tamper check of `hook_support.py` watches `GOVERNANCE_CHARTER.md` and `GOVERNANCE_DUTIES.md` in the workspace's
  `governance/` folder once they exist and are approved (`hook_support.py --check`, then `--write-approved`). The duties
  list is optional.
- The independence principle is the VERIFY-GATE row of `spec/POLICY_CORE.md`. 

## Honest limit

The role record is advisory and human-backed. `role-status` can misread a journal sentence: two sessions under one title
read HELD, and so may a retraction. Check a state in doubt with the owner. No shared server hosts an exclusive lock, so a
session that ignores the record can still act, and an impersonated TAKEN OVER line is not detected. The owner's recorded decision is the
enforcement. The dialog's record-first rule and "read the record at each turn start" are requests to sessions; on a harness
without hooks nothing checks that a line was written or read; a START or ASK left without an answer is found by Governance's
turn-start read (charter, Powers) or by the owner.

## Glossary

- **owner**: the human who rules; the kit's messages call this person "the founder".
- **handoff**: the file a closing session writes for its successor.
- **cold start**: the prompt that opens a successor session on a role's handoff.
- **seat**: one external review run.
- **slot**: an exclusive grant on a shared resource.
- **decision card**: one question put to the owner, with a recommended option first.
- **record lag**: the gap between the record and the sessions actually running.
- **VERIFY-GATE**: the `spec/POLICY_CORE.md` principle that whoever produces a thing does not validate it.
- The dialog's terms (the C- capabilities, TAKEN OVER, GO, END, record line, notice, UNRECORDED, SOURCE-2 PENDING) are
  defined in Channels.

## Provenance

In use on a multi-project workspace before it was written down here.
