import sys, os, json; sys.dont_write_bytecode=True
sys.path.insert(0, os.path.dirname(__file__))
from h import case, cli
d = case("r3")
def go(label, content, name="replay.json"):
    p = d/name
    if isinstance(content, bytes): p.write_bytes(content)
    else: p.write_text(content, encoding="utf-8")
    code,out,err = cli("diagnose","--header",d/"header.md","--brief",d/"brief.md","--breakdown",d/"breakdown.csv","--replay",p,"--out",d/("out_"+label))
    print(f"{label:28} exit {code}  {err.strip().splitlines()[-1][:170] if err.strip() else ''}")
go("nested-brackets", "["*200000)
go("5000-digit-int", '{"mapping": [' + "1"*5000 + ']}')
go("nested-object-in-item", '{"draft": [' + '{"a":'*3000 + "1" + "}"*3000 + ']}')
go("not-json", "not json")
go("object-of-non-lists", '{"mapping": 3}')
go("non-utf8", b"\xff\xfe\x00")
go("valid-but-empty", '{"mapping": [], "draft": []}')
