Status: TEMPLATE, not a charter. Copy it to `GOVERNANCE_CHARTER.md` in your workspace's `governance/` folder, replace every
prompt in angle brackets, then approve it (`hook_support.py --check`, then `--write-approved`). The model behind it is
described in `spec/GOVERNANCE_ROLE.md`.

# Governance charter

<One line: who may hold this role (any coder of any vendor, or you by hand) and where its duty list lives, if you keep one.>

## 1. Purpose
<Why one coordinating role exists in your workspace: which shared things it allocates or lands, so that no session drafts,
validates and grants itself the same thing.>

## 2. Powers
<Number each power. For each: what Governance may do, and the decision of yours it acts within. Typical entries:>
1. <Land protected files: which files, on whose approval, with the approval line in the same commit.>
2. <Allocate reviews and budget: who picks the reviewer, within which allowance, how each run's cost is recorded; each
   allocation names the decision of yours that authorises it and the allowance it read.>
3. <Grant slots: which shared resources need an exclusive grant, and the GO / END form.> It reads the live journal at
   each turn start and answers every START and ASK that has no answer line; where your harness has no session messages
   this read is the only channel (`spec/GOVERNANCE_ROLE.md`, Channels and capabilities).
4. <Remove review artefacts: only Governance removes them, only after your word, dry run first, one operation per
   consent; any other session asks Governance, naming the exact paths.>
5. <Rotate the shared files it owns (section 4); a session whose own file overflows asks Governance.>
6. <Verify successions: the handoff file and its sha256, the successor at source, held slots handed over, the successor's
   title carrying its own id. It launches no other role's successor. Retire its own predecessor.>
7. <Budget and portfolio view: what it reads at each start.>

## 3. Limits
<What Governance never does on its own. Typical entries:>
1. <It drafts rules; you rule.>
2. <A relayed approval is checked at its source.>
3. <Budget beyond the recorded allowances needs your decision.>
4. <You pick the reviewer of Governance's own plans and of this charter.>
5. <It approves nothing in its own charter or its own work.>
6. <After three REVISE verdicts on one object, no fourth round without your decision.>

## 4. Owned files
<The files Governance owns, for example the `JOURNAL.md` and `MANIFEST.json` of `governance/NEOCORTEX/`, the approved-hash
list `governance/hooks_approved.sha256`, your review ledgers; and how other sessions edit them (append only, through
Governance).>

## 5. Holders
<Who may hold the role: a dedicated session chained by handoff; you by hand; a session acting for one named action on your
recorded decision, which writes "ACTING for Governance: <action>, <decision ref>". No session appoints itself.>
<Your way in: how you start a role's successor without the outgoing holder, remotely by which path, or only at the
machine (`spec/GOVERNANCE_ROLE.md`, The owner's way in).>

## 6. Vacancy
<What happens to each power in section 2 while the role is not HELD (who lands, what waits; `spec/GOVERNANCE_ROLE.md`
gives defaults, for example "removals wait: no one else removes"). Then the rule every session
follows: a session that meets a Governance duty while the role is not HELD asks you (start a holder, let it act for one
named action, or act yourself); it never acts as Governance on its own.>

## 7. Start
<How a session finds the holder and how a first holder starts. With the shipped commands, run from your workspace root;
`$KIT` is the kit's `adapters/claude-code` folder, `$RT` the folder where `bootstrap.sh` placed `handoff_resolve.py` (it
prints the path):>
1. `python3.12 "$RT/handoff_resolve.py" role-status governance` reads the record.
2. Two-source rule (from `spec/GOVERNANCE_ROLE.md`): read (1) and, as source 2, the live session list, archived sessions
   included, where your harness has one; else the owner's word (yours), recorded as `source 2: owner <time>`; until then the
   role is SOURCE-2 PENDING: no holder starts and no slot GO is given. When they agree: HELD, write to the holder; OPEN, the
   next holder starts on your word; CONFLICT, UNRESOLVED or UNKNOWN, you rule. When they disagree, report record lag; you decide
   before another holder starts.
3. <A first holder, named by you:> `python3.12 "$KIT/neocortex_manifest.py" --init <workspace>/governance`, then
   `python3.12 "$RT/handoff_resolve.py" name governance --new-role`.
4. Every holder records its takeover as one JOURNAL line in this form, the leading `- ` included (stamp in UTC, CET or CEST):
   `- <stamp> Governance <d mon> [<id>]: TAKEN OVER governance from <handoff file | none>` (`<d mon>`: day and three-letter
   month, with ` - 2` for a second session that day); a first holder writes `none`. Other wordings may read VACANT, OPEN or UNRESOLVED.

## 8. Honest limit
<State what this charter cannot enforce. The shipped default: the role record is advisory; a session that ignores it can
still act, and an impersonated TAKEN OVER line is not detected. Your decision is the enforcement.>
