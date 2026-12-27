import sys, json
from pathlib import Path
which = sys.argv[1]; fix = Path(sys.argv[2])
out = {}
for f in sorted(fix.glob("*.docx")):
    data = f.read_bytes()
    try:
        if which == "heavy":
            from analyst_iv.readers.docx import read_docx
            r = read_docx(f.name, data)
            out[f.name] = {"facts": [(x.location, x.text, x.trust) for x in r.facts], "pictures": r.pictures}
        else:
            sys.path.insert(0, sys.argv[3])
            from light_docx import read_word
            r = read_word(f.name, data)
            out[f.name] = {"facts": [(x.location, x.text, "parsed") for x in r.pieces], "pictures": r.pictures}
    except Exception as e:
        out[f.name] = {"error": f"{type(e).__name__}: {e}"}
print(json.dumps(out, indent=1, ensure_ascii=False))
