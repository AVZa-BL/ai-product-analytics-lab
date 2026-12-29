"""Probe helper for the fence lens."""
import json, re, shutil, sys, tempfile
from pathlib import Path
from analyst_iv.proposers import ProposerError, Response
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare, run_diagnosis
from analyst_iv_diagnose.report import render_markdown

BASE = Path(__file__).parent / "base"

def setup(retention=None, header=None, changelog=None, brief=None, which="retention.csv", raw=None, extra_files=None):
    d = Path(tempfile.mkdtemp(prefix="p_", dir=str(Path(__file__).parent)))
    for n in ("header.md", "brief.md", "breakdown.csv", "changelog.csv", "retention.csv", "retention6w.csv"):
        shutil.copy(BASE / n, d / n)
    def put(name, val):
        if val is None: return
        if isinstance(val, bytes): (d / name).write_bytes(val)
        else: (d / name).write_text(val, encoding="utf-8")
    put("retention.csv", retention)
    put("header.md", header)
    put("changelog.csv", changelog)
    put("brief.md", brief)
    return d

def paths(d, retention_name="retention.csv", with_breakdown=True, with_brief=False, with_changelog=True):
    p = {"header": d / "header.md", "retention": d / retention_name}
    if with_breakdown: p["breakdown"] = d / "breakdown.csv"
    if with_changelog: p["changelog"] = d / "changelog.csv"
    if with_brief: p["brief"] = d / "brief.md"
    return p

def req(p, no_model=True):
    return DiagnoseRequest(paths=p, current=None, base=None, no_model=no_model, max_repairs=2)

class Recorder:
    def __init__(self, answers=None):
        self.requests = []
        self.answers = list(answers or [])
    def propose(self, request):
        self.requests.append(request)
        if self.answers:
            a = self.answers.pop(0)
            return Response(text=a if isinstance(a, str) else json.dumps(a), model="rec")
        raise ProposerError("recorder: no more answers")

FENCE_OPEN = re.compile(r"<<<DATA name=(\"(?:[^\"\\]|\\.)*\") sha256=([0-9a-f]{64})>>>")
def unfenced(text):
    """Return the text of a prompt block with every well-formed fence block removed."""
    out = []; pos = 0
    for m in FENCE_OPEN.finditer(text):
        digest = m.group(2)
        end = f"\n<<<END DATA sha256={digest}>>>"
        i = text.find(end, m.end())
        if i < 0: continue
        out.append(text[pos:m.start()]); pos = i + len(end)
    out.append(text[pos:])
    return "".join(out)
