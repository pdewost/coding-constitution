# Coding Constitution — an Enforcement Regime for AI Coding Agents

> Governance for agentic coding that you **run**, not just write down.
> A ratified constitution, a harness-neutral enforcement layer, and the
> adversarial-review harness used to harden them — extracted clean-room from a
> real multi-project workspace.

![License](https://img.shields.io/badge/license-MIT%20%2B%20CC--BY--4.0-blue)
![Constitution](https://img.shields.io/badge/constitution-v1.0%20ratified-success)
![Harness](https://img.shields.io/badge/adapter-Claude%20Code-informational)
![Status](https://img.shields.io/badge/enforcement-self--tested-success)
![Reviewed](https://img.shields.io/badge/reviewed%20%26%20amended-2026--10--27-success)

---

## Reviews

The constitution carries its own amendment doctrine (Art. 11): a **frontier-model generation
change** convenes a review, which asks of every article only *"does this still bind correctly
under current conditions?"*

| Date | Scope | Outcome |
|---|---|---|
| [2026-08-25](reviews/REVIEW_2026-08-25.md) | All 14 articles + Preamble + Amendment I | **BIND-AS-IS. Zero amendments.** 188/190 lines, unchanged |
| [2026-10-27](reviews/REVIEW_2026-10-27_constitution_amendment.md) | All 18 clauses, one ruling each | **Four changes ratified** (Art. 6 consented deletion, Sorting Rule wording, dated asides removed, vendor-neutral "instruction file"); two external reviews by a model of another lineage before the author applied them by hand. 190/190 lines |

The 2026-08-25 record is worth reading for the failure modes more than the verdict: an article
that went missing from a ratification, a rule that bound a budget written to ignore it, tests that
passed whether or not the fix was present, and a status indicator that showed green *because*
things were bad. Every gap the review found was one layer below the constitution — which is the
Sorting Rule working, not a gap in it.

**Enforcement-layer reviews.** The hooks that enforce the constitution are reviewed on their own, by
models from other labs than the author's, with every finding reproduced as a failing test before its fix.

| Date | Scope | Outcome |
|---|---|---|
| [2026-10-07](reviews/REVIEW_2026-10-07_hooks_batch2.md) | Claude Code adapter, hooks batch 2 (v0.7 to v0.12) | 7 external rounds; every finding reproduced as a failing test before its fix |

**Extraction integrity.** This repository is a clean-room extraction, not a mirror.
[`redaction_map.yaml`](redaction_map.yaml) declares every intentional difference from the private
source, and [`publish_scan.py`](publish_scan.py) enforces the pre-publish secrets gate as code —
after a measurement found 6 of 8 published files had silently drifted from their originals. The gate reads your
private terms from an untracked `.publish_scan_terms`; without that file it refuses to pass, unless
`PUBLISH_SCAN_NO_PRIVATE_TERMS=1` says you have none. Options: `--root <repo>` scans another git repository, without
this repository's built-in exceptions or its public identity class (a file there named `publish_scan.py` gets no
self-exemption either); `--terms <file>` reads the private terms from a file kept outside the scanned tree (missing or
unreadable: exit 2); `--generic` adds shape patterns (MAC address, private IPv4/IPv6 address, UUID, HomeKit setup code,
serial-like token; documentation ranges never count); `--exceptions <file>` reads reviewed exceptions, one
`<path><TAB><pattern class><TAB><exact line | sha256:hex>` per line, each clearing that one class on that one line, and
an entry that clears nothing fails the run; `--counts-only` prints per-pattern and per-file counts and never the matched
text. Exit 2 means the run could not start (an empty, missing or malformed `--root`, `--terms` or `--exceptions`, or an
unknown pattern class). Its tests: `python3.12 -m pytest tests`.

---

## The problem

AI coding agents are capable and confident — and that's the hazard. A `CLAUDE.md`
full of good intentions changes nothing the moment the model is mid-task and
under pressure. Rules that live only in prose get skimmed, then ignored.

**The thesis: a rule you can't enforce is a rule you don't have.**
Every governing decision is pushed down to the cheapest medium that can *make it
true* — a hook, a permission, a test, a skill — and only what genuinely can't be
mechanized is left as prose.

> **The Sorting Rule** (as amended 2026-10-27). L0 holds durable obligations, with
> the bounds they state, and authority boundaries; their procedures, checks and
> tunable criteria belong in lower layers. Prose is the medium of last resort.

---

## What it actually enforces

The policies are defined once in `spec/POLICY_CORE.md` (harness-neutral) and translated by a thin
per-harness adapter. That file is the count, not this README: at v0.13 it has 13 rows, of which one
is retired (ASK-SESSION-RECORD, whose hook still ships and still asks before any read of a
`governance/session_record/` folder the kit no longer creates) and one has no hook in this kit
(CONTEXT-GUARD, below). The Claude Code adapter ships the rest, each with fire/no-fire cases in its self-test (Self-test, below, says what
those cases cover):

| Policy | Fires on | Effect |
|---|---|---|
| **ANCHOR** | session start / resume / compaction | injects cold-start context: Constitution pointer, the project's state manifest + status, a bounded skill index |
| **GUARDRAIL** | every user prompt | a ≤4-line, task-aware reminder: planning → budgets + "PLAN before code" + *propose an adversarial review*; destructive → dry-run/apply gates; else → one rotated principle (rotation defeats habituation) |
| **HANDOFF** | a prompt of exactly `cold start` | resumes a line of work from its predecessor's handoff file (`NEOCORTEX/HANDOFF_<role>_<date>_<time>Z.md`) with nothing pasted: one open role → its cold-start section; several → the list to choose from; none → why; never a guess (`handoff_resolve.py`) |
| **COMPILE-GATE** | after each file edit | syntax-checks the edited file (`py_compile` / `bash -n` / `zsh -n` / `node --check` for `.js`, `.mjs`, `.cjs` when Node is installed / `osacompile`) and **blocks** with the error fed straight back; no TypeScript check (see *TypeScript & JavaScript*, below) |
| **CLOSEOUT-GATE** | agent tries to end the turn | **blocks once** if code was edited but no verification ran, or the journal blew its size bound — sees an edit made through the harness's own file-editing tools OR a Bash command that writes/overwrites a tracked file (heredoc, `sed -i`, `tee`, `cp`/`mv`/`rsync`, `dd of=`); a write form neither of those catches is invisible to it; a verification counts only if it is a recognised test run (`verifier_recognizer.py`: piped, backgrounded, echoed or `|| true` runs do not count); it also blocks, once per turn, when it cannot read the whole transcript (a record that does not parse or is still being written, a record over 64 MiB, a file over 1 GiB, or more than 128 MiB of kept tool-call text) — "TRANSCRIPT READ INCOMPLETE" — and says to continue in a new session |
| **VERIFY-GATE** | a code-edited turn completes | checks for an **independently-anchored** verdict — a reviewer that could not see the author's intent (subagent / stateless API / CI / human); **advisory** by default, blocking once a project opts in with a `.verify/armed` file; a change-set-bound receipt (schema v3: it records `verdict_ref`, `attestation_sha256`, and the `package_sha256` and `package_ref` of the review package it covers) that the CLI spends once under a locked ledger; the hooks check it without spending, so inside its window it satisfies every Stop over the same unchanged change-set until it is spent once — by the CLI included: the CLI's receipt mode serves armed roots only and spends into the ledger the Stop gate reads, and the next Stop refuses it (a corrupt ledger invalidates every receipt). R-1: a receipt is issued only on an anchored, clean PASS; R-2: validation re-derives the decision from the hashed verdict and attestation bytes, reading every file without following links; R-3: one ledger per project root, found by one rule shared by the CLI and the hooks, and an armed state that cannot be read blocks; R-4: no anchor from environment variables. Receipt-v3: the reviewer reads a read-only snapshot of the change-set (a review package, fingerprinted when it is built), its verdict repeats that fingerprint, and a receipt is issued and accepted only while the package covers the change-set and every file, live and in the snapshot, still has its packaged bytes; one verdict earns one receipt per project ledger. Its limit: on a local box a determined agent can still forge the whole evidence set (attestation, verdict, receipt), and single use is per project root: moving the ledger aside reopens every spent nonce. R-1 to R-4 close the accidental paths named above; they do not raise the cryptographic floor. A receipt proves the reviewer was handed a snapshot whose files cover the change-set with matching bytes, and one verdict earns one receipt per project ledger once the CLI spends it; it does not prove the reviewer read every file of the snapshot. Validation reads the changed files one after another, so an edit made during validation can pass. The Stop hook sees edits as the transcript spells them: a write under a scratch or temp exemption (an alias or a `..` escape into the project included), a `cd` inside a command other than a plain `&&` chain, an unexpanded variable, a file written by an interpreter (inline code or a script), or a link changed before the turn ends can escape the armed check. The hooks' import guard does not authenticate modules already in sys.modules; it refuses only an unverified module cached under a scripts-file name whose file lies in the scripts folder. The CLIs have no import guard. (`_skills/verify_gate`, which `bootstrap.sh` places in your workspace) |
| **DENY-ARCHIVE** | before tool run | denies `rm`/`mv`/`find -delete`/`xargs` etc. that would delete or move an archive *out*; paths resolved physically (symlinks, `..`, `cd`, `git -C`) |
| **DENY-CONTACT-DELETE** | before tool run | denies irreversible `delete person` AppleScript (born from a real data-loss incident) |
| **DENY-WINDOW** | before tool run | denies heavy extraction/vectorization during machine-specific forbidden windows |
| **PUSH-AUDIT** | after `git push` | prints a 6-check repo-hygiene checklist to run (the scripted audit it also names is not shipped) |
| **SKILL-INDEX-REGEN** | after an edit under `_skills/` | regenerates the skill index; if the regeneration fails, marks the index **STALE** at its top instead of leaving it silently out of date |

**CONTEXT-GUARD** (advisory at 70% of the context window, deny new edits at 80%) is defined in the spec
but has **no hook in this kit**: no hook payload carries context usage, so it needs a harness-specific
bridge that writes the observed fill to disk. The author's workspace has one for a single desktop
harness; it is not shipped.

Two more ship in the Claude Code adapter only (added 2026-10; not yet in `spec/POLICY_CORE.md`):

| Policy | Fires on | Effect |
|---|---|---|
| **LOOP-BOUND** | before a test or verification run | after 3 fix-and-retry cycles on the same failure, or 6 failing runs in a turn with no pass, **asks** before the next run (Art. 14 made mechanical); a question, not a refusal |
| **APPROVED LIST** | session start, and every stop | helper hooks run only as the bytes listed in `governance/hooks_approved.sha256`; any other change to the hooks, the settings, `governance/routing_policy.yaml` or `governance/machine_config.yaml` is reported as tampering until re-approved |

A denial isn't advice — it's a decision the harness obeys. For example, when the
agent tries `osascript -e 'delete person 1'`, the hook returns:

```json
{ "hookSpecificOutput": { "hookEventName": "PreToolUse",
  "permissionDecision": "deny",
  "permissionDecisionReason": "DENY-CONTACT-DELETE (Art. 4 …): forbidden …" } }
```

> **Honest scope.** The deny-hooks are **defence-in-depth, not a sandbox.** They
> match command text and stop the common and accidental cases; a determined shell
> (variables, `eval`, `mv -t`, base64) can still evade them. The real protection
> for irreversible actions is that *the human performs them manually.* This is
> stated in the code, not hidden.
>
> **Three known limits in this release** (the kit is wired exactly as its author's own workspace): the DENY guard is
> registered for `Bash` and the osascript tool only, so the file-editing tools (Edit, Write, MultiEdit, NotebookEdit) never
> reach it; the constitution and `ANTIGRAVITY-2025.md` are protected from them by the settings' static `deny` rules instead.
> And a guard that cannot even start (no usable Python) is, like any failing hook, non-blocking. A fail-closed launcher and
> the editing-tool routing exist in the author's tree and are being hardened; they are not part of this release.
> Last, the guard reads command text, so interpreter code that reaches a protected file only at run time (a computed name, a
> glob, a script file it writes and runs) is not seen; in this release neither are two literal forms, `python -c` with
> `open(…,'w')` on a named file and `perl -e 'unlink glob …'`.
>
> **No git hook, no CI.** Where the specs mention a `pre-commit` gate, that is the author's own git hook; this kit ships
> none. A check becomes un-bypassable only where you run it yourself at a shared remote (a server-side hook or CI).

---

## Upgrading an earlier install

`bootstrap.sh` refuses to run over an existing `.claude/settings.json` (it never overwrites your
settings), so an existing install is upgraded by hand, from a fresh clone of this repository:

    W=/path/to/your/workspace
    cp adapters/claude-code/hooks/*.py adapters/claude-code/hooks/*.sh "$W/.claude/hooks/"
    chmod +x "$W"/.claude/hooks/*.sh; for f in "$W"/.claude/hooks/*.py; do case "${f##*/}" in test_*) ;; *) chmod +x "$f";; esac; done
    mkdir -p "$W/governance/adapters/claude-code" "$W/governance/scripts" "$W/_skills"
    cp adapters/claude-code/handoff_resolve.py adapters/claude-code/anchor_render.py "$W/governance/adapters/claude-code/"
    cp governance/scripts/lint_dispatch_class.py governance/scripts/continuity_sweep.py governance/scripts/closeout_lint.py \
       "$W/governance/scripts/"
    cp _skills/build_index.py "$W/_skills/"
    cp -R _skills/verify_gate "$W/_skills"
    cp PAICodeConstitution-2026.md "$W/"     # the constitution the session anchor points to
    # now merge any new hook entry of adapters/claude-code/settings.canonical.json into "$W/.claude/settings.json" by hand
    python3.12 adapters/claude-code/install_adapters.py --root "$W" --apply     # re-arm child projects
    (cd "$W" && python3.12 .claude/hooks/hook_support.py --write-approved)     # LAST: approves what you just installed

Why each step matters:

1. **Three hooks never ran** before 2026-10-09: the kit shipped `verify_advisory.py`, `session_record_gate.py`
   and `skill_index_regen.py` without the executable bit. Every non-test hook must be executable.
2. **v0.13: what the hooks load from your workspace.** `prompt_guardrail.sh` runs `handoff_resolve.py` on a
   `cold start` prompt and `session_anchor.sh` runs `anchor_render.py`, both from `governance/adapters/claude-code/`;
   VERIFY-GATE imports `_skills/verify_gate/`; COMPILE-GATE runs `governance/scripts/lint_dispatch_class.py`.
   Without them a cold start prints "RESOLVER FAILED", the anchor falls back to its unrendered form, no
   verification receipt can validate, and the task-class lint stays disabled. The closeout gate and
   `skill_index_regen.py` run `_skills/build_index.py`, `governance/scripts/continuity_sweep.py` and
   `closeout_lint.py`; `bootstrap.sh` places these on a fresh install but never replaces an existing copy, so an
   upgrade copies them here, or the hooks keep running the old ones.
3. **The approved list, last.** After ANY deliberate change to `.claude/hooks/`, `.claude/settings*.json`,
   `governance/routing_policy.yaml` or `governance/machine_config.yaml`, re-approve. Approve after the merge, not
   before: a change made after the approval is reported as tampering, and the stop gate then cannot recognise your
   test runs (a turn that edited code is blocked once at its end, "no verification ran", until you re-approve).

---

## TypeScript & JavaScript

The Claude Code adapter's language coverage is **uneven by design, not by omission** — read
this before assuming either "fully supported" or "Python-only":

| Policy | `.ts` / `.js` coverage |
|---|---|
| **CLOSEOUT-GATE** | Full. `.ts`/`.js` are recognized code files: an edit to one — through the harness's own editing tools, or a Bash write (heredoc/`sed -i`/`tee`/`cp`/`mv`/`rsync`/`dd of=`) — starts the same "was this verified?" window a `.py` edit does, and `npm test` is a recognized verification command that clears it, same as `pytest`. |
| **COMPILE-GATE** | Partial. `.js` / `.mjs` / `.cjs`: `node --check` at edit time when Node is on the PATH (otherwise the check is skipped and the hook says so). `.ts`: none; a broken `.ts` file is not caught at edit time. TypeScript checking (`tsc --noEmit`, or your own linter) is not wired in — add it yourself if you want an equivalent to COMPILE-GATE's immediate feedback. |
| **DENY-\*** | Language-agnostic — these match Bash command text, not file type, so they apply the same regardless of what you're editing. |

None of this is a stack requirement: the kit was built and hardened against a Python-and-Bash
project, and a TypeScript monorepo gets CLOSEOUT-GATE's full duty-tracking with zero
configuration, plus COMPILE-GATE's `node --check` on plain JavaScript, but no per-edit TypeScript
check. If that gap matters to you, it's a small, self-contained addition to
`postedit_compile_gate.py` — the same `elif ...endswith(...)` pattern its existing branches use.

---

## Governing more than one project (a "fleet")

The adopt sequence below scales from **one project to many without changing shape** — there
is no separate "fleet mode" to opt into, and no requirement that your workspace root itself be
a project:

- **A single project.** Run `bootstrap.sh` pointed at that project's own root; its hooks are
  live directly there. Then still run `install_adapters.py --root <project> --apply`: discovery
  includes the root itself when it holds `NEOCORTEX/`, and `verify_fires.py` needs the
  `INSTALLED.json` that `--apply` writes. Since v0.13.2 that run leaves the root's own `.claude/settings.json` as it
  is; if an earlier version rewrote it with absolute paths, the installer prints a notice with the steps to restore it.
  One known limit: `cold start` at a lone project's root
  does not yet find that project's handoff (the resolver looks for a `governance/` project there).
- **Several projects sharing one policy.** Run `bootstrap.sh` once at a root that *contains*
  your project directories as children (the root need not be a project itself — this repo's
  own origin workspace isn't one). `install_adapters.py --root <that-root> --apply` then finds
  every child directory carrying its own state dir (`NEOCORTEX/`; the older `BRAIN/` layout is
  not discovered) and arms each with a generated `settings.json` pointing at the **one** canonical hook
  copy `bootstrap.sh` installed (the root's own settings, from `settings.canonical.json`, reach it
  through `$CLAUDE_PROJECT_DIR`; each armed child's generated settings name it by absolute path)
  — so fixing or extending a hook once (this repo's own CLOSEOUT-
  GATE widening was tested exactly this way) updates every armed project the next time
  each reads its settings, with nothing to keep in sync by hand.
- **Checking the whole set.** `install_adapters.py --root <root> --check` reports drift (an
  armed project whose generated settings no longer match the canonical source) and `--apply` is
  idempotent, so re-running it after a hook change is the normal way to propagate it. `verify_fires.py
  --root <root>` then reports PROVEN/PENDING per project. Live proof: SessionStart only (the session-start heartbeat); the
  other wired events are covered by `test_hooks.sh`, synthetically. This is where the origin workspace's own
  76-day gap (below) was ultimately visible, once the missing project was actually in scope.

The dividing line is simply: does your root need a project-discovery step, or is the root
itself the only project? Nothing else about the hooks, permissions, or policies changes.

## Two kinds of session

A workspace with several lines of work can run one coordinating session, **Governance**, beside its operational sessions
(one per line of work, chained by handoff). No session drafts, validates and grants itself the same thing: Governance lands
protected files on the owner's approval, allocates reviews and budget, and grants exclusive slots on shared resources; it
drafts rules and the owner rules. The model is described in `spec/GOVERNANCE_ROLE.md` (a descriptive reference design, L4)
and comes with a charter template, `governance/GOVERNANCE_CHARTER.example.md`. To adopt it:

1. give `governance/` its state: `neocortex_manifest.py --init <workspace>/governance` (step 3 of `bootstrap.sh`'s next steps);
2. copy the template to `governance/GOVERNANCE_CHARTER.md` in your workspace and fill it in;
3. run `hook_support.py --check`, then `hook_support.py --write-approved` (it re-approves every governed file): the tamper
   check then watches the charter. A duties list, `GOVERNANCE_DUTIES.md`, is optional.

Two-source rule (added by this spec): before saying who holds a role, read both `handoff_resolve.py role-status <role>` and
the harness's live session list; when they disagree, that is record lag, and the owner decides before another holder starts.

---

## The five layers

| Layer | Holds | Medium |
|---|---|---|
| **L0 — Constitution** | `PAICodeConstitution-2026.md`: principles only | prose, ≤190 lines |
| **L1 — Enforcement** | hooks, permissions, tests, CI | machine-executed; per-harness adapters in `adapters/` |
| **L2 — Procedures** | the `_skills/` registry | skills, loaded on demand |
| **L3 — Project state** | a `NEOCORTEX/` per project | per `spec/NEOCORTEX_SPEC.md` |
| **L4 — Reference data** | routing policy, machine facts, specs (incl. the Governance role, `spec/GOVERNANCE_ROLE.md`) | data files + specs |

L3 (**NEOCORTEX**) keeps every project *cold-startable*: a bounded `MANIFEST.json`
+ `STATUS.md` + `JOURNAL.md` that a fresh agent session reads to know where it is,
with size bounds the validator enforces — so context never silently rots.

---

## See it work (60 seconds)

**Prerequisite: Python 3.12** on the PATH as `python3.12`: the commands below name it, and COMPILE-GATE looks for
`python3.12` by name (without it the `.py` syntax check is disabled and one self-test case fails). The install tools
alone run on 3.10 or later. The adversarial-review scripts also need PyYAML (`pip install pyyaml`).
The unit suite runs with `python3.12 -m pytest adapters/claude-code _skills`; it needs pytest and PyYAML, and optionally
zsh, node and osacompile for the tests that call them. The scanner's tests run with `python3.12 -m pytest tests` (git only).
Three hook tests build their fixtures under `~/Library/Caches/hooks_batch2_tests` (a macOS-style path, used on any system), on purpose: the close-out gate exempts
temp folders, so a fixture there would test nothing. Set `OUTCOME_TEST_BASE` to another folder outside your temp folder to
move them.

```bash
git clone https://github.com/pdewost/coding-constitution
cd coding-constitution

# The hooks run from a workspace, so seed a throwaway one first (this is the step whose
# absence made this quickstart fail on a fresh clone until 2026-08-25):
./adapters/claude-code/bootstrap.sh /tmp/cc-demo

# The guard reads its forbidden time windows from governance/machine_config.yaml and ASKS when it
# cannot read them (safe by default), so give the demo the example config (its placeholder window
# means "no window"; the self-test reads the same file). Then re-approve: a new machine_config.yaml
# is reported as tampering until it is approved.
cp machine_config.example.yaml /tmp/cc-demo/governance/machine_config.yaml
(cd /tmp/cc-demo && python3.12 .claude/hooks/hook_support.py --write-approved)

# Run the enforcement self-test — 54 fire/no-fire cases over the real hooks:
bash adapters/claude-code/test_hooks.sh --root /tmp/cc-demo

# Read the centerpiece (14 articles + 1 amendment, ≤190 lines):
less PAICodeConstitution-2026.md

# ...and the Declaration of AIndependence — the why: vendor / model / coder independence:
less DECLARATION.md
```

A hook that can't prove it fires is presumed dead (Art. 12). Self-test: the `test_hooks.sh` matrix covers ANCHOR,
GUARDRAIL, COMPILE-GATE, CLOSEOUT-GATE, DENY-* and PUSH-AUDIT and, since v0.14.0, the four hooks that had no case:
VERIFY-GATE's advisory path (`verify_advisory.py`; its library is tested by `_skills/verify_gate/tests`), SKILL-INDEX-REGEN,
the session-record tripwire, and HANDOFF's `cold start` path (its resolver is tested by `test_handoff_resolve.py`). Those
four run as a copy of the real hook in a throwaway root; stubs replace only what lies beyond the hook (`build_index.py`,
`handoff_resolve.py`, `receipt.py`).
`adapters/claude-code/verify_fires.py` reports which projects have had a hook fire live.
Live proof: SessionStart only; the other events are tested synthetically by `test_hooks.sh`.

---

## Adopt it

**Prerequisite: Python 3.12** (see *See it work*). `bootstrap.sh` itself accepts 3.10 or later for the install tools, refuses anything older before it installs anything, honours `PYTHON=/path/to/python3`, and prints every next command with the interpreter it checked; the hooks also run under macOS's bundled 3.9, but COMPILE-GATE's `.py` check needs `python3.12` by name.

```bash
# 1. Install the canonical hook set + settings into YOUR workspace root. NOTE: the tools do
#    NOT remember this path — pass --root (or export GOVERNANCE_WORKSPACE) to every command
#    below. Without it they search upward from their own location and may act on another tree.
#    (The kit deliberately keeps ONE canonical copy; every armed project points at it
#     by absolute path, so no project's hooks can drift from the source.)
./adapters/claude-code/bootstrap.sh /path/to/your/workspace

# 2. Fill in the two config templates, in YOUR workspace (no machine-specific values ship here),
#    then re-approve: a new routing_policy.yaml or machine_config.yaml is reported as tampering until approved.
mkdir -p /path/to/your/workspace/governance
cp routing_policy.example.yaml /path/to/your/workspace/governance/routing_policy.yaml
cp machine_config.example.yaml /path/to/your/workspace/governance/machine_config.yaml
(cd /path/to/your/workspace && python3.12 .claude/hooks/hook_support.py --write-approved)

# 3. Prove the hooks fire AND stay silent — 54 fire/no-fire cases (run after step 2: without
#    machine_config.yaml the guard asks on every heavy job)
bash adapters/claude-code/test_hooks.sh --root /path/to/your/workspace

# 4. Give each project its L3 state FIRST, then validate it: step 5 discovers projects by their
#    NEOCORTEX/, so a project without one is not armed.
#    --init originates a NEOCORTEX/ for a project that has none (the usual case);
#    --regenerate only rebuilds files[] inside one that already exists.
#    If the project's repo has a remote, keep its state and generated files out of it (several hold your absolute path):
printf '\n%s\n' NEOCORTEX/ .claude/settings.json >> /path/to/project/.gitignore
#    If that project is also the workspace root (the single-project layout), these too:
printf '%s\n' governance/adapters/INSTALLED.json 'governance/*.log' governance/machine_config.yaml governance/.h4c_seen.json >> /path/to/project/.gitignore
python3.12 adapters/claude-code/neocortex_manifest.py --init       /path/to/project
python3.12 adapters/claude-code/neocortex_manifest.py --check      /path/to/project
git -C /path/to/project check-ignore NEOCORTEX .claude/settings.json   # must print both; a missing name is already tracked: git rm -r --cached it and commit
#    (single-project layout: run check-ignore on the four governance/ names as well; for the log, name governance/hook_heartbeat.log)

# 5. Arm every migrated project — dry-run first; enforcement follows migration
#    (re-run these three after you add a project in step 4)
python3.12 adapters/claude-code/install_adapters.py --root /path/to/your/workspace          # preview
python3.12 adapters/claude-code/install_adapters.py --root /path/to/your/workspace --apply
python3.12 adapters/claude-code/install_adapters.py --root /path/to/your/workspace --check  # drift check

# 6. THE STEP PEOPLE SKIP: has the session-start hook actually fired here, or is it merely installed?
python3.12 adapters/claude-code/verify_fires.py --root /path/to/your/workspace
```

**Step 6 is not a formality.** A project can sit armed for months without a hook ever
running, and "installed" reads exactly like "working" until you look. In the workspace this
was extracted from, the *governance* directory itself was excluded from adapter discovery by
a one-line filter — so the enforcement layer had never once run on the project that defines
it, for 76 days (author-reported, as is the count below). The gap was visible the moment someone ran step 5's `--check` and read the
project list: `verify_fires.py` couldn't have shown it (it only reports on projects already
present in the discovery list `--apply` wrote — a project the list never named is invisible to
it, not merely PENDING). What `verify_fires.py` gave, once the missing entry was found and
fixed, was the follow-up number worth knowing: **PROVEN** (the SessionStart hook demonstrably fired from this
path) vs. **PENDING** (armed, never fired). Live proof: SessionStart only; the other events are covered by
`test_hooks.sh`. In this case 0 of 146 Stop-hook advisory lines, counted from the workspace's own telemetry log on
2026-07-29, came from the governance project, because it had never been armed at all. Until a project says PROVEN for SessionStart, its enforcement is a
plan, not a control — and until it's in step 5's own discovery list, `verify_fires.py` can't even tell you
that much.

Full procedure: `adapters/claude-code/README.md` (policy → mechanism map) and
`spec/NEOCORTEX_SPEC.md §5` (migration).

---

## Adversarial review is built in — and was used on this repo

The regime doesn't trust its own authors. `_skills/adversarial_review/` is a
generic red-team harness with swappable lens-packs (plan / code / project /
visual / ux): a **drafter** model proposes, a **different reviewer** model tries
to refute, findings are merged and the caller blocks on the verdict.

```bash
# needs PyYAML: pip install pyyaml
python3.12 _skills/adversarial_review/scripts/assemble_review.py \
  --pack plan --artifact NEOCORTEX/PLAN_feature_2026-07-01.md \
  --tier skeptic --drafter <model-a> --reviewer <model-b>
```

This was not theoretical for this release:

- The three core documents were adversarially reviewed before ratification —
  the round caught **10+ HIGH findings** (author-reported: no record of that round ships in `reviews/`), several invisible
  to the drafter.
- The L1 installer and hooks were red-teamed and **structurally hardened against
  the symlink / intermediate-component / TOCTOU / FIFO-hang / hardlink-clobber
  classes** before this repo was prepared. The file I/O walks each path
  component with `O_NOFOLLOW` from a trusted anchor and refuses non-regular /
  hardlinked targets — verified with reproducing exploit harnesses.

---

## Harness support

The policy is harness-neutral; an adapter is a *dumb translator* into a harness's
native mechanism. Adding a harness means writing an adapter, never rewriting a policy.

- **Claude Code** — ships complete: hooks, installer, validator, fire-verifier, self-test.
- **Google Antigravity** — `adapters/antigravity/AGENTS.md.template` entry-point template.
- **Anything else** — implement the policies in `spec/POLICY_CORE.md` in your harness; PRs welcome.

---

## Repository layout

```
PAICodeConstitution-2026.md     # L0 — the centerpiece; read this first
DECLARATION.md                  # the why: vendor / model / coder independence
ANTIGRAVITY.md                  # superseded stub; the 2025 text (ANTIGRAVITY-2025.md, named by L0) is not shipped
spec/
  POLICY_CORE.md                # L1 — the enforcement policies (harness-neutral)
  NEOCORTEX_SPEC.md             # L3 — the cold-startable project-state model
  GOVERNANCE_ROLE.md            # L4 — the Governance / operational-session model (descriptive)
  SHIP_ONE_PAGE.md              # L4 — how a project ships, on one page (descriptive)
adapters/
  claude-code/                  # L1 adapter: hooks/ + installer + validator + self-test
                                #   + handoff_resolve.py (cold start) + anchor_render.py (session anchor)
  antigravity/                  # AGENTS.md template for the Google Antigravity harness
governance/scripts/             # continuity sweep, closeout lint, task-class lint
governance/GOVERNANCE_CHARTER.example.md   # L4 — charter template for the Governance role
routing_policy.example.yaml     # L4 — task-class structure + hard rules (bind your models)
machine_config.example.yaml     # L4 — machine-specific facts template (fill in your values)
_skills/
  UNIVERSAL_SKILL_SPEC.md       # L2 — skill lifecycle + cross-project contracts
  adversarial_review/           # L2 — the red-team harness (lenses + scripts)
  verify_gate/                  # L2 — independent-verification receipts (VERIFY-GATE)
reviews/                        # scrubbed review records
redaction_map.yaml              # every intentional difference from the private source
publish_scan.py                 # the pre-publish secrets gate, as code
tests/                          # tests of publish_scan.py's options
LICENSE                         # MIT (code) + CC BY 4.0 (docs)
```

---

## The Constitution at a glance

14 articles + one amendment, ≤190 lines of prose (exactly 190 since the 2026-10-27 amendment, so the
next change that adds a line must remove one or amend the budget, per Art. 11):

| | | | |
|---|---|---|---|
| 1 Evidence Before Done | 2 Surgical Integrity | 3 Honest Disambiguation | 4 Escalation by Irreversibility |
| 5 Code / Data / State Separation | 6 Continuity Duty | 7 Skill Mandate | 8 Delegation |
| 9 Routing (task classes, not models) | 10 Honest Reporting | 11 Amendment Doctrine | 12 Audit Reality |
| 13 Prepare Before Acting | 14 Diagnostic Discipline | **Amendment I — Inviolability of Serving Artifacts** | |

---

## Status & maturity

- **Release v0.13** (2026-10-27): the amended constitution, the cold-start handoff, and the documentation fixes listed in
  the 2026-10-27 review record.
- **Release v0.13.1** (2026-11-08): fixes three claims an outside reader made about v0.13: the receipt ledger is locked, atomic and
  fails closed; `verify_fires.py` says what it proves; a missing judge fails loud and names its remedy. It also fixes the
  reader's smaller documentation and test findings. Outcomes that change for a receipt check (`validate_receipt`, same
  signature, still read-only): a corrupt ledger, a missing or malformed nonce, and a timestamp more than 300 s ahead are
  now invalid, where v0.13 accepted them. So are a non-finite timestamp and a hard-linked ledger; the CLI also refuses a
  symlinked ledger folder, a lock wait past 30 s and a lock file replaced while held; and a FIFO or device in a
  change-set hashes as `<non-regular>` (a socket as `<missing>`) instead of hanging the hash (verify_gate 0.3.1).
  Hook changes: the CLOSEOUT gate counts only removed or changed timeout lines, not added ones; the GOVERNOR MODIFIED
  notice prints in full once per session, then as one short line (state in a new file, `governance/.h4c_seen.json`);
  the session anchor's open-work digest shows at most 15 rows and skips struck-through ones.
- **Release v0.13.2** (2026-11-08): the installer no longer rewrites the settings file of a root that is also a project, so the tamper
  check stays quiet after a normal install and the folder can be moved: re-run `--apply` after any move (it re-points child settings and the `INSTALLED.json` paths). A root an earlier version already rewrote keeps
  working where it is and gets a notice with the manual restore steps; the installer does not change it.
- **Release v0.13.3** (2026-11-09): follow-ups from the v0.13.2 reviews, no behaviour change to the hooks: the skill spec says
  which index checks are not yet built, more private record names are marked as not shipped, a placeholder is gone from the
  scanner's database pattern, and the README explains where three hook tests build their fixtures.
- **Release v0.14.0** (2026-11-12): receipt v2 (verify_gate 0.4.0). A receipt now records `verdict_ref` and
  `attestation_sha256`, is issued only on an anchored, clean PASS, and is checked by re-deriving the decision from the
  hashed verdict and attestation; `CI=1` no longer anchors; one ledger per project root, and the CLI's receipt mode serves
  armed roots only (no `--ledger`). A v1 receipt is now invalid: re-issue it under v2. The VERIFY-GATE row states what a
  v2 receipt still does not prove. The CLOSEOUT gate reads the whole transcript and blocks with TRANSCRIPT READ
  INCOMPLETE when it cannot. The self-test grows from 37 to 54 fire/no-fire cases (the four hooks that had none), and
  `neocortex_manifest.py --init` writes the five STATUS sections the spec requires.
- **Release v0.14.1** (2026-11-13): the publish scanner gains five options: `--generic` adds shape patterns (MAC address,
  private IP address, UUID, HomeKit setup code, serial-like token; documentation ranges never count), `--root` scans
  another git repository without this one's built-in exceptions, `--terms` reads the private terms from a named file
  (missing or unreadable: exit 2), `--exceptions` reads reviewed entries that each clear one pattern class on one line (an
  entry that clears nothing fails the run), and `--counts-only` prints counts, never the matched text. Its tests are in
  `tests/`. No hook or verify_gate change.
- **Release v0.15.0** (2026-11-26): receipt v3 (verify_gate 0.5.0). A receipt now proves what was reviewed: the reviewer gets a
  read-only snapshot of the change-set (`review_package.py`), its verdict (schema v2) repeats the package's fingerprint, the
  orchestrator's attestation (v2) stamps it, and a receipt (v3) is issued and accepted only while the package covers the
  change-set and every file, live and in the snapshot, still has its packaged bytes. One verdict earns one receipt per project
  ledger (the ledger now records spent verdicts; a v0.14 list-shaped ledger is read and rewritten at its first v3 spend). Agents
  get two steps, `produce_review.py prepare` (builds the package and prints the reviewer brief) and `finish` (attests, evaluates,
  issues). Invalid from now on: v1 and v2 receipts (re-issue under v3); for issuance, v1 verdicts and v1 attestations;
  `verify_gate.py --write-receipt` needs `--package`. These are reported as refusals (exit 6, no receipt) rather than crashes: a
  spent verdict, a malformed ledger, an empty change-set, an unsafe or unwritable output folder, a link planted in it. The
  VERIFY-GATE row states what a v3 receipt still does not prove. Reviewed in four rounds (Gemini 4 Argon on the plan and the
  code; Gemini 4 Carbon and an internal Haiku seat on the fixes); 235 library tests, 25 of 25 mutants killed.
  Hook changes: the CLOSEOUT gate follows a plain `cd <dir> && …` before a relative write, so a test run written that way
  is no longer missed; the tamper check also covers `governance/GOVERNANCE_CHARTER.md` and `governance/GOVERNANCE_DUTIES.md`
  when a workspace has them. Handoff check (`handoff_resolve.py check`): every State-at-close bullet carries the time it was
  read; a new `role-status` command says whether a role is held; OK is refused while a top-level `NEOCORTEX/*.md` has no
  MANIFEST row.
- **Release v0.15.1** (2026-11-30): the ANCHOR hook's output stays under 9,500 bytes. Claude Code keeps only the first
  10,000 characters of a hook's output; in a large workspace the anchor printed the skill index first and ran past that
  limit, so the session never saw its project's STATUS. `session_anchor.sh` now prints the header lines, then STATUS, the
  MANIFEST, the open fleet work and the skill index, in that order, under one byte budget; a section that does not fit is
  cut at a line boundary and ends with one line naming the file to read. New test:
  `adapters/claude-code/hooks/test_session_anchor_budget.py`. No verify_gate change.
- **Release v0.16.0** (2026-12-02): the Governance role is documented. New `spec/GOVERNANCE_ROLE.md` describes one
  coordinating session beside the operational ones (powers, limits, holders, vacancy, start, honest limit), with a new
  two-source rule: who holds a role is read from both `role-status` and the live session list. New
  `governance/GOVERNANCE_CHARTER.example.md` is a charter template; `bootstrap.sh` names it in its next steps. The
  resolver now reads the charter's takeover line, `<title> [<id>]: TAKEN OVER <role> from <handoff | none>`, with or without
  a leading date-time stamp (before, a title such as "Example 2 dec - 5" was read as the writer "5"; 4 new tests in
  `test_handoff_resolve.py`). Its not-HELD message now points at the template and the spec instead of a file the kit did
  not ship, and three private record names, cited at seven places in shipped scripts, are marked "(private, not shipped)".
  Decision citations and real session ids left in the resolver fix's comments and test fixtures are removed. No change in hook or
  verify_gate behaviour.
- **Release v0.16.1** (2026-12-03): private references in shipped files. Every private record name a shipped file cites
  is now marked "(private, not shipped)" (55 more places), and a decision is cited as "founder ruling" with its date where
  one was given: card titles, a session title, a log time, review ids and option letters are gone, including from the L0
  write-guard's deny messages (the test that reads one follows it). Real session ids left in resolver test fixtures are
  replaced by synthetic ones; test fixtures otherwise keep their names, titles and times as test data. Rules R50-R52 in
  `redaction_map.yaml`. No change in hook or verify_gate behaviour.
- **Release v0.17.0** (2026-12-08): the Governance dialog without a vendor. `spec/GOVERNANCE_ROLE.md` gains a section,
  "Channels and capabilities": six harness capabilities (list sessions, message a session, ask the owner, start, name and
  close a session), what the dialog does without each, and one record form per dialog act (slot START, GO, END, ASK and
  its ANSWER, RELAY, OWNER, ARCHIVED and others). The journal line is the authoritative copy of an act; a message with no
  line is unrecorded until its line is written. Without a live session list, the two-source rule's second source is the
  owner's word, and the role is SOURCE-2 PENDING until it is recorded. The charter template follows, and Governance reads
  the journal at each turn start. Documented, not enforced: nothing checks that a line was written. One hook change: the
  tamper check of `hook_support.py` also watches the workspace root's `CLAUDE.md`, so a workspace that has one sees it
  reported once ("NOT IN the approved list") until `hook_support.py --write-approved` is run. No change in verify_gate behaviour.
- **Release v0.18.0** (2026-12-24): the owner's way in, and stricter handoff checks. `spec/GOVERNANCE_ROLE.md` asks each
  workspace to keep one way for the owner to start any role's successor without the outgoing holder, remotely where the
  setup allows it and otherwise at the machine; the charter names it, one start a month proves it, and a change of the
  harness or of the remote access voids the proof. When a holder is gone without a new handoff, the successor writes a
  recovery handoff and takes over that one. Documented, not enforced. The takeover line is now given in full: the leading
  `- ` and a title made of the role and the day are needed for `role-status` to read it. `handoff_resolve.py check` refuses
  two more things among the top-level Open items of an ACTIVE handoff: an item with one of the words owed, owes, owing, card
  or ruling and no `Checked HH:MM` on its line (stamps from 2026-12-09 03:00 UTC; any time after the word `Checked` on that
  line passes, so name the source too), and, for the Governance role, an item of the superseded handoff with no
  `P<n> CARRIED|DONE|DROPPED` line (stamps from 2026-12-11 07:00 UTC; DROPPED needs a reason). A third check, that a handoff
  names your budget script, ships switched off (`BUDGET_ROLES`, `BUDGET_SCRIPT`). When a handoff's Cold start section fits
  whole and the file has a State at close section, the resolver gives the line to read the file from; otherwise it asks for the
  whole file. Known limits: `role-status` reads journal sentences, so a takeover line that gives a path or quotes instead of
  the bare file name, or a session id with a space, reads OPEN, and two sessions under one title read HELD; the role file
  says what to write and to check a state in doubt with the owner. For extraction commands, the command guard reads its
  forbidden windows in the zone of a top-level `window_timezone` key in `machine_config.yaml`; without that key it uses the
  machine's clock, as before, and a zone it does not know makes it ask. Rule R53 in `redaction_map.yaml` (3 places); R51 now
  covers 11 places, R51d 10.
- **Release v0.19.0** (2026-12-29): how to ship, on one page. New `spec/SHIP_ONE_PAGE.md`, for any project that people use:
  four steps (build, test and install on staging, look, go live), seven rules, and what may go on while the owner is away.
  Descriptive, not enforced: no hook reads it. No change in hook, script or verify_gate behaviour.
- **Release v0.20.0** (2026-12-29): promises are handed over, and two hooks wait less. `handoff_resolve.py check` refuses an
  ACTIVE handoff without a `## Told to the founder, not yet done` section: one `- HH:MM "<what was said>" -> <what is left>`
  line per promise to the owner that is not kept yet, or `- none` (handoffs stamped `2026-12-26_1300Z` or later). **Your next
  handoff, for any role, is refused until it has that section**; the message says what to add. The check reads the form of the
  list and cannot tell whether a promise is missing from it. After a `cd` into a folder the command guard cannot read, usually
  a shell variable (`cd "$X" && git reset --hard`), a git command that rewrites files is now refused instead of asked about:
  send it again with the full path. No shipped test covers this refusal. Known limit, not new: with `git -C "$X"` the guard
  takes the variable for a folder name and can let the command through, although the message names that form too. The
  CLOSEOUT-GATE no longer asks for the same `BLOCKED:` report at every stop: one complete report stands, in later turns too,
  until code is edited again or a verification fails. R51 in `redaction_map.yaml` now covers 15 places. No change in
  verify_gate behaviour or in the constitution text.
- **Release v0.20.1** (2026-12-30): one sentence added to step 1 of `spec/SHIP_ONE_PAGE.md`: search the tests for every list and
  count on a screen you change. Twice in one day a release went red because a change had made such a list or count wrong.
  No change in hook, script or verify_gate behaviour.
- **Constitution** — v1.0, ratified 2026-06-10 after line-by-line + adversarial review; the Independence Preamble was added
  2026-06-20 and four changes were ratified 2026-10-27 (see Reviews). **NEOCORTEX_SPEC** and **UNIVERSAL_SKILL_SPEC** state
  their own versions and ratification dates in their headers.
- **Claude Code adapter** — in daily use; self-tested; hooks adversarially hardened.
- **Config files are *examples*** — they ship with placeholders and zero machine-specific values; you supply yours.
- This is a working extraction of a personal regime, shared as a reference design. Expect to adapt it, not drop it in untouched.
- Some specs, comments and examples cite documents, scripts and skills of the author's private workspace (for example
  `PROTOCOL_publish_regime.md` (private, not shipped), `query_interaction_log.py`, `cold_start_ledger.py`, `monthly_audit.py`, and the skills
  `local_llm`, `sprint_closeout`, `github_commit_audit`, `visual_audit`, `calendar_bridge`, `applescript_bridge`). They are
  named for provenance; they are not shipped. The one import of such a skill, the default model call in
  `_skills/verify_gate/scripts/judges.py`, raises an error that says to pass your own `call_fn` instead. The producer
  CLI's default backend (`produce_review.py --backend stateless_llm`) therefore ends at exit 4 (`judge_unreachable`) with a
  reason naming `call_fn`.

---

## Lineage

`PAICodeConstitution-2026.md` supersedes the 2025 `ANTIGRAVITY.md`. Only a superseded stub is kept here; the 2025
prose itself (`ANTIGRAVITY-2025.md`, which L0's header names) stays in the author's private archive.

---

## Contributing

Issues and PRs welcome — especially **new harness adapters** and **adversarial
review lens-packs**. Changes to L0 prose follow the Constitution's own Amendment
Doctrine (Art. 11): a dedicated review, and the 190-line budget must hold.

## License

Code under **MIT**, documentation under **CC BY 4.0**. `LICENSE` is the authority on which file falls under which;
this README does not restate the list.
