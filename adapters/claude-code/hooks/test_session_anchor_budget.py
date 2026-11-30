"""session_anchor.sh: output stays under the 9,500-byte anchor cap, binding state (STATUS, MANIFEST) first.

Defect (2026-11-29, PROJECT-A NOTE_fable_cold_start_diet_2026-11-29.md (private, not shipped)): the harness keeps only the first 10,000
characters of a hook's output; the anchor printed 24,015 B in PROJECT-A (70,910 B in governance/), skill table first,
so those sessions never saw their STATUS. Founder card 2026-11-30 "Small fix first". Run: python3.12 -m pytest <file>.
"""
import json
import os
import pathlib
import shutil
import subprocess

import pytest

HOOKS = pathlib.Path(__file__).resolve().parent
LIVE_ROOT = HOOKS.parents[2]   # published: the hooks ship under adapters/claude-code/hooks/
CAP = 9500
NOTE = "cut at the session-anchor cap (9500 B): read "


def _ws(tmp_path, big):
    ws = tmp_path / "ws"
    (ws / ".claude" / "hooks").mkdir(parents=True)
    shutil.copy2(HOOKS / "session_anchor.sh", ws / ".claude" / "hooks" / "session_anchor.sh")
    rd = ws / "governance" / "adapters" / "claude-code"
    rd.mkdir(parents=True)
    shutil.copy2(LIVE_ROOT / "adapters" / "claude-code" / "anchor_render.py", rd / "anchor_render.py")
    n = 400 if big else 3
    (ws / "_skills").mkdir()
    (ws / "_skills" / "SKILLS_INDEX.md").write_text(
        "# Skills Index\n" + "".join("| `skill_%03d` | 1.0 | library | active | 1 | a skill description |\n" % i
                                     for i in range(min(n, 38))))
    (ws / "governance" / "OPEN_WORK.md").write_text(
        "| Item | Owner | Status |\n|---|---|---|\n" + "".join("| item %03d — x | gov | OPEN since long ago |\n" % i
                                                              for i in range(n)))
    proj = ws / "Project X"
    nc = proj / "NEOCORTEX"
    nc.mkdir(parents=True)
    (nc / "STATUS.md").write_text("# STATUS X\nSTATUS-FIRST-LINE\n" + "".join("- status line %04d %s\n" % (i, "s" * 60)
                                                                              for i in range(n)))
    (nc / "MANIFEST.json").write_text(json.dumps({"files": [
        {"file": "NOTE_thing_%04d_2026-11-%02d.md" % (i, 1 + i % 28), "genre": "NOTE", "status": "ACTIVE"}
        for i in range(n)]}))
    (ws / "governance" / "NEOCORTEX").mkdir()
    shutil.copy2(nc / "STATUS.md", ws / "governance" / "NEOCORTEX" / "STATUS.md")
    shutil.copy2(nc / "MANIFEST.json", ws / "governance" / "NEOCORTEX" / "MANIFEST.json")
    return ws, proj


def _run(hook, cwd):
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "LANG")}
    r = subprocess.run(["bash", str(hook)], cwd=str(cwd), stdin=subprocess.DEVNULL, capture_output=True, env=env,
                       timeout=60)
    assert r.returncode == 0, r.stderr
    return r.stdout


@pytest.mark.parametrize("where", ["project", "governance", "root"])
def test_big_inputs_stay_under_the_cap_binding_first(tmp_path, where):
    ws, proj = _ws(tmp_path, big=True)
    cwd = {"project": proj, "governance": ws / "governance", "root": ws}[where]
    out = _run(ws / ".claude" / "hooks" / "session_anchor.sh", cwd)
    assert len(out) <= CAP, len(out)
    text = out.decode("utf-8")
    assert text.startswith("L0 RATIFIED"), text[:80]
    skills = text.find("--- Skill index")
    if where != "root":
        st, mf = text.find("--- NEOCORTEX/STATUS.md"), text.find("--- NEOCORTEX/MANIFEST.json")
        assert 0 < st < mf, (st, mf)
        assert "STATUS-FIRST-LINE" in text
        assert skills == -1 or mf < skills
        assert NOTE + str(cwd / "NEOCORTEX" / "STATUS.md") in text
        assert NOTE + str(cwd / "NEOCORTEX" / "MANIFEST.json") in text
    if where != "project":
        assert text.find("--- Open fleet work") >= 0


def test_small_inputs_are_printed_whole(tmp_path):
    ws, proj = _ws(tmp_path, big=False)
    text = _run(ws / ".claude" / "hooks" / "session_anchor.sh", proj).decode("utf-8")
    assert NOTE not in text and "ANCHOR BUDGET FAILED" not in text
    for needle in ("--- NEOCORTEX/STATUS.md", "--- NEOCORTEX/MANIFEST.json", "--- Skill index", "skill_002",
                   "status line 0002"):
        assert needle in text, needle
    assert text.find("--- NEOCORTEX/STATUS.md") < text.find("--- Skill index")


@pytest.mark.parametrize("rel", ["", "governance", "Project PROJECT-A"])
def test_live_workspace_output_is_under_the_cap(rel):
    cwd = LIVE_ROOT / rel
    if True:   # published: the repo is not an installed workspace; the author's tree runs these cases
        pytest.skip("not in this workspace")
    out = _run(HOOKS / "session_anchor.sh", cwd)
    assert len(out) <= CAP, (rel, len(out))
