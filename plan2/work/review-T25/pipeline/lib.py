"""Probe helpers for the pipeline lens: sentences of my own, replays with ids, the command run as a
real subprocess (python -m analyst_iv_diagnose) on the case files copied to ./case."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose"
HERE = Path(__file__).parent
sys.path.insert(0, PROJECT)

from tests.rules_harness import id_of  # noqa: E402
from tests.test_end_to_end import case_run  # noqa: E402

PY = f"{PROJECT}/.venv/bin/python"
NONE_EXPECT = dict.fromkeys(
    ("metric", "segment", "relation", "within_days", "share_percent", "duration_weeks"), "none"
)
M = 'metric="Daily active players"|win="W1"'


def loc(family, **kw):
    """Location string as the ledger writes it."""
    parts = [family] + [f'{k}="{v}"' for k, v in kw.items()]
    return "|".join(parts)


MOV = lambda stat, seg="all": f'movement|{M}|seg="{seg}"|stat="{stat}"'  # noqa: E731
SPLIT = lambda dim, seg, stat: f'split|{M}|dim="{dim}"|seg="{seg}"|stat="{stat}"'  # noqa: E731
RANGE = lambda stat, win="W1": f'range|metric="Daily active players"|win="{win}"|seg="all"|stat="{stat}"'  # noqa: E731


def sent(section, text, cites, *, kind="describes", segment="all", windows="W1", action="none",
         check="none", metric="Daily active players", **more):
    return {
        "section": section, "text": text, "cites": list(cites), "kind": kind, "metric": metric,
        "windows": windows, "segment": segment, "event": "none", "age": "none",
        "cause_kind": "none", "predicts": "none", "check": check, "expect": dict(NONE_EXPECT),
        "action": action, **more,
    }


MOVED = lambda: sent("what_moved", "Daily active players fell 7.99% from 5,688.7 to 5,234.4.",  # noqa: E731
                     [MOV("change_pct"), MOV("base"), MOV("current")])
IOS = lambda: sent("where", "iOS fell 12.07%.", [SPLIT("platform", "platform=iOS", "own_change_pct")],  # noqa: E731
                   segment="platform=iOS")
IOS_WRONG = lambda: sent("where", "iOS fell 12.70%.", [SPLIT("platform", "platform=iOS", "own_change_pct")],  # noqa: E731
                         segment="platform=iOS")
US = lambda: sent("where", "iOS fell 11.54% in the US.", [SPLIT("(crossed)", "platform=iOS;country=US", "own_change_pct")],  # noqa: E731
                  segment="platform=iOS;country=US")
CONCL = lambda: sent("conclusions", "Daily active players changed by -7.99% week over week.",  # noqa: E731
                     [MOV("change_pct")])
CAUSAL = lambda: sent("where", "The new tutorial made players leave iOS.",  # noqa: E731
                      [SPLIT("platform", "platform=iOS", "own_change_pct")], segment="platform=iOS")


def with_ids(answer, brief=True):
    ledger = case_run(brief).ledger
    return {"sentences": [{**s, "cites": [id_of(ledger, c) for c in s["cites"]]} for s in answer["sentences"]]}


def write_replay(name, *, mapping=None, drafts=(), brief=True):
    """drafts: list of either {"sentences": [...]} (cites as locations) or raw strings (as is)."""
    data = {}
    if mapping is not None:
        data["mapping"] = list(mapping)
    data["draft"] = [d if isinstance(d, str) else with_ids(d, brief) for d in drafts]
    path = HERE / "replays" / f"{name}.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


GOOD_MAPPING = {
    "size_quote": "fell 8% week over week", "direction_quote": "fell 8% week over week",
    "segment_quote": "iOS looks worst", "cause_quote": "the new tutorial that shipped in iOS 3.4 caused it",
    "other_metric_quote": "D1 retention also looks down",
}


def command(out, *more, replay=None, brief=True, roles=("header", "breakdown")):
    case = HERE / "case"
    flags = []
    for role in roles + (("brief",) if brief else ()):
        flags += [f"--{role}", str(case / f"{role}.{'csv' if role == 'breakdown' else 'md'}")]
    if replay is not None:
        flags += ["--replay", str(replay)]
    return ["diagnose", *flags, "--out", str(out), *more]


def run(name, argv, env_extra=None):
    """Run the real command as a subprocess; returns (code, stderr lines, out dir)."""
    env = {k: v for k, v in os.environ.items() if k not in ("ANTHROPIC_API_KEY",)}
    env.update(env_extra or {})
    done = subprocess.run([PY, "-m", "analyst_iv_diagnose", *argv], capture_output=True, text=True, env=env, cwd=str(HERE))
    return done.returncode, done.stdout, done.stderr.splitlines()


def fresh(name):
    out = HERE / "runs" / name
    if out.exists():
        shutil.rmtree(out)
    return out


def outputs(out):
    out = Path(out)
    if not out.exists():
        return None, None
    md = (out / "diagnosis.md").read_text(encoding="utf-8") if (out / "diagnosis.md").exists() else None
    js = json.loads((out / "diagnosis.json").read_text(encoding="utf-8")) if (out / "diagnosis.json").exists() else None
    return md, js


def section(md, heading):
    lines = md.splitlines()
    if heading not in lines:
        return []
    start = lines.index(heading) + 1
    stop = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    return [l for l in lines[start:stop] if l]
