import sys, tempfile
from pathlib import Path
from analyst_iv.proposers import ProposerError, ReplayProposer
d = Path(tempfile.mkdtemp(dir=sys.argv[1]))
cases = {"missing file": None, "bad utf-8": b"\xff\xfe\x00", "bad json": b"{", "5000-digit number": b"1" * 5000, "100,000 nested brackets": b"[" * 100000,
         "object of non-lists": b'{"draft": 1}'}
for name, data in cases.items():
    p = d / (name.replace(" ", "_") + ".json")
    if data is not None: p.write_bytes(data)
    try: ReplayProposer.from_file(p); print(f"{name:26s} -> loaded")
    except ProposerError: print(f"{name:26s} -> ProposerError")
    except BaseException as e: print(f"{name:26s} -> RAW {type(e).__name__}")
