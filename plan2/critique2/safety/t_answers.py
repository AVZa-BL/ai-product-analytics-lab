import json, io, contextlib
from harness import *
d = case_copy("ans")
def go(mapping, draft0, label, roles=("header","brief","breakdown")):
    draft = [x for x in draft0 for _ in range(3)] if draft0 else draft0
    mapping = [x for x in mapping for _ in range(3)] if mapping else mapping
    rp = d/"replay.json"
    rp.write_text(json.dumps({"mapping":mapping,"draft":draft}), encoding="utf-8")
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err):
            st = main(["diagnose",*[x for r in roles for x in (f"--{r}", str(d/ROLEFILES[r]))],"--replay",str(rp),"--out",str(d/"out"),"--force"])
    except BaseException as ex:
        print(f"{label:22} EXC {type(ex).__name__}: {str(ex)[:150]}"); return
    last = err.getvalue().strip().splitlines()[-1].replace(str(d),"<d>")
    print(f"{label:22} status {st} len={len(last)} {last[:200]}")
ok_map = [{"size_quote":"","direction_quote":"","segment_quote":"","cause_quote":"","other_metric_quote":""}]
deep = "["*100000 + "]"*100000
go(ok_map, [deep], "deep array draft")
go(ok_map, ['{"sentences": '+deep+'}'], "deep array in sentences")
go(ok_map, ['{"sentences": [], "x": '+"9"*6000+'}'], "6000-digit int")
go(ok_map, ['{"sentences": [NaN]}'], "NaN")
go(ok_map, ['{"sentences": []}'], "empty sentences")
go(ok_map, ['{"sentences": [], "sentences": []}'], "dup keys")
go(ok_map, ['null'], "null")
go(ok_map, ['"a"*10'], "garbage")
go([deep], [], "deep mapping")
go(ok_map, [{"sentences":[{"section":"what_moved","text":"x"*5_000_000,"cites":["E1"]*100000}]}], "huge text/cites")
go(ok_map, [ {"sentences":[{"section":"what_moved","text":"Hi","cites":["E1"*1000]}]} ], "long cite id")
go(ok_map, [ "\ud800" ], "lone surrogate answer")
go(ok_map, [{"sentences":[{"section":"what_moved","text":"Hi","cites":["E1"]}],"EVIL_KEY_"+"K"*50000: 1}], "huge unknown key")
go(ok_map, [{"sentences":[{"section":"S"*100000,"text":"Hi","cites":["E1"]}]}], "huge section value")
