"""Check a review writer's output file against the rules of assembly/data/review.schema.txt and the document lint.

usage:  python3 -I work/review/check_out.py findings OUT.json IN1.json [IN2.json ...]
        python3 -I work/review/check_out.py lenses OUT.json
Prints one line per problem and "check_out: N problem(s)"; exit 0 when there are none.
"""
import json
import re
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(P2 / "assembly"))
sys.dont_write_bytecode = True
import common  # noqa: E402

FIRST_PERSON = re.compile(r"(?-i:(?<![\w/.\-])I(?![\w/.\-]))|\b(?:my|mine|myself|me)\b", re.I)
MACHINE = re.compile(r"\bsandbox\d*\b|\bscratch(?:pad)?\b(?<!from scratch)|\bworkspace\b|\bcontainer\b"
                     r"|\b(?:cloud|chat|planning|this) session\b", re.I)
LEFTOVER = re.compile(
    r"sandbox|scratch|\bthe lead\b|\blead's\b|\bthe writer\b|\bthe writer's\b|\bwriters work\b|\bmy own\b|\bby me\b|\bI ran\b|as instructed|\bchat\b|"
    r"session-title|oracle|ground/|\bwf[-_]|\bheavy\b|executor|\bfixer\b|CONTRACT\.md|subagent|private (?:copy|copies|snapshot|replica)|/tmp|plan2|claude-0",
    re.I)
PLACEHOLDER = re.compile(r"\bTODO\b|\bTBD\b|\bFIXME\b|\bXXX\b", re.I)
STALE = re.compile(r"copy-drift|copy drift|test_copy_drift|<!-- copy:|@@COPY|ProposerResponse|ReplayCall|python-docx|lxml|Feedback\(|usage_tokens")
SEVERITIES = {"blocker", "major", "minor", "nit"}

problems: list[str] = []


def bad(where: str, what: str) -> None:
    problems.append(f"{where}: {what}")


def text_rules(where: str, text: str) -> None:
    if not isinstance(text, str) or not text.strip():
        bad(where, "empty or not text")
        return
    for _, d in common.typed_numbers(text):
        bad(where, f"typed number {d!r} (write it in words, or between backticks if it is a value of the plan; finding ids go in backticks): {text[:70]!r}")
    for rx, label in ((FIRST_PERSON, "first person"), (MACHINE, "machine wording"), (LEFTOVER, "build-process wording"),
                      (PLACEHOLDER, "placeholder"), (STALE, "stale term")):
        m = rx.search(text)
        if m:
            bad(where, f"{label} {m.group(0)!r}: {text[:70]!r}")
    if "{{" in text or "}}" in text:
        bad(where, "a template mark")
    if "\n" in text:
        bad(where, "a line break (one paragraph)")
    if "|" in text:
        bad(where, "a vertical bar (it breaks table cells)")


def main(argv: list[str]) -> int:
    mode, out_path = argv[1], argv[2]
    data = json.load(open(out_path, encoding="utf-8"))
    task_ids = {t["id"] for t in json.load(open(P2 / "final.json", encoding="utf-8"))["tasks"]}
    if mode == "findings":
        ins = []
        for p in argv[3:]:
            ins += json.load(open(p, encoding="utf-8"))
        want = {r["id"] for r in ins}
        if not isinstance(data, list):
            bad("file", "must be a JSON list")
            data = []
        got = [x.get("id") for x in data]
        if sorted(got) != sorted(want):
            bad("ids", f"missing {sorted(want - set(got))}, extra {sorted(set(got) - want)}, repeated {sorted({i for i in got if got.count(i) > 1})}")
        for x in data:
            fid = x.get("id", "?")
            if set(x) != {"id", "area", "claim", "note", "tasks"}:
                bad(fid, f"keys must be id, area, claim, note, tasks; got {sorted(x)}")
                continue
            text_rules(f"{fid} area", x["area"])
            text_rules(f"{fid} claim", x["claim"])
            text_rules(f"{fid} note", x["note"])
            if isinstance(x["area"], str) and len(x["area"].split()) > 4:
                bad(fid, "area is one to four words")
            if isinstance(x["claim"], str) and len(x["claim"]) > 420:
                bad(fid, f"claim is {len(x['claim'])} characters; at most 420")
            if isinstance(x["note"], str) and len(x["note"]) > 620:
                bad(fid, f"note is {len(x['note'])} characters; at most 620")
            if not isinstance(x["tasks"], list) or not all(t in task_ids for t in x["tasks"]):
                bad(fid, f"tasks must be a list of task ids of the plan (T00..T38): {x['tasks']}")
    elif mode == "lenses":
        if not isinstance(data, dict) or set(data) != {"summary", "lenses"}:
            bad("file", "must be an object with summary and lenses")
        else:
            text_rules("summary", data["summary"])
            if len(data["summary"]) > 1500:
                bad("summary", "at most 1500 characters")
            if len(data["lenses"]) != 19:
                bad("lenses", f"expected 19 lenses, got {len(data['lenses'])}")
            for x in data["lenses"]:
                if set(x) != {"key", "name", "checked", "not_checked"}:
                    bad("lens", f"keys must be key, name, checked, not_checked; got {sorted(x)}")
                    continue
                for k in ("name", "checked", "not_checked"):
                    text_rules(f"lens {x['key']} {k}", x[k])
                if len(x["name"]) > 90 or len(x["checked"]) > 520 or len(x["not_checked"]) > 520:
                    bad(f"lens {x['key']}", "name at most 90, checked and not_checked at most 520 characters")
    print(*problems, sep="\n")
    print(f"check_out: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
