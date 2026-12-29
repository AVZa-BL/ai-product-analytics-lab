"""COV-02: the contract (4.3 and 10) puts four more no-change rates beside the headline onset;
the sandbox prints none of them. Run with any python3 (reads text only)."""
import pathlib, re
B = pathlib.Path(__file__).resolve().parent.parent
contract = pathlib.Path(B.parent.parent / "base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md").read_text()
report = (B / "caseB/out/diagnosis.md").read_text()   # the case run with --no-model
src = "".join(p.read_text() for p in (B / "copy/src/analyst_iv_diagnose").rglob("*.py"))
m = re.search(r"\(not located [^)]*\)", contract)
print("contract 4.3 parenthetical:", m.group(0))
for figure in ("0.16%", "6.69%", "0.01%", "0.00%"):
    print(figure, "in contract:", figure in contract, "| in report:", figure in report, "| in src:", figure in src)
print("report prints the headline pair:", "38.7% and 62.1%" in report)
