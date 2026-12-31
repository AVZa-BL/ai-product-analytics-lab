import dataclasses, inspect, json, sys
sys.path.insert(0, ".")
from analyst_iv_diagnose import draft
from tests.test_draft import CLOSED, NO_EXPECT, answer
rep = draft.parse_report(answer(), CLOSED)
s = rep.sentences[0]
out = {}
for name, obj in [("Sentence", s), ("Expect", draft.Expect(**NO_EXPECT)), ("DraftReport", rep),
                  ("Dropped", draft.Dropped(sentence=s, problems=())), ("ClosedSets", CLOSED),
                  ("SectionRule", draft.SECTION_RULES["premise"])]:
    r = {}
    r["repr"] = repr(obj)
    r["eq"] = obj == dataclasses.replace(obj)
    r["asdict"] = json.dumps(dataclasses.asdict(obj), sort_keys=True, default=str)
    r["fields_kw_only"] = [f.kw_only for f in dataclasses.fields(obj)][:1]
    try: hash(obj); r["hash"] = "ok"
    except TypeError as e: r["hash"] = "TypeError"
    try: setattr(obj, dataclasses.fields(obj)[0].name, getattr(obj, dataclasses.fields(obj)[0].name)); r["set"] = "ok"
    except Exception as e: r["set"] = type(e).__name__
    vals = [getattr(obj, f.name) for f in dataclasses.fields(obj)]
    try: type(obj)(*vals); r["positional"] = "ok"
    except TypeError: r["positional"] = "TypeError"
    r["match_args"] = list(getattr(type(obj), "__match_args__", ()))[:2]
    out[name] = r
print("DIFF", json.dumps(out, sort_keys=True, default=str))
