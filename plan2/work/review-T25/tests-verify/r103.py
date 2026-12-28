import json, re, subprocess, copy
from pathlib import Path
B = Path(__file__).parent
rep = B / "m1/analyst-iv-diagnose/tests/replays"
FORMAT = "tests/test_end_to_end.py::test_a_replay_file_is_in_the_format_of_main_and_cites_locations_not_ids"
def run(label, files):
    out = subprocess.run([str(B/"rv.sh"), "m1", "tests/test_end_to_end.py", "tests/test_verify.py", "tests/test_tamper.py", "tests/test_cli.py",
                          "-q", "--tb=no", "-rf", "--deselect", FORMAT + "[clean]", "--deselect", FORMAT + "[blockers]"], capture_output=True, text=True).stdout
    print(label, "->", out.strip().splitlines()[-1])
    for f in re.findall(r"^FAILED (\S+)", out, re.M)[:6]: print("   ", f)
for name in ("clean", "blockers"):
    p = rep / f"{name}.json"; orig = p.read_text(); d = json.loads(orig)
    try:
        # extra key
        d2 = copy.deepcopy(d); d2["origin"] = ["x"]; p.write_text(json.dumps(d2)); run(f"{name}: extra key origin", None)
        # cite E12
        d2 = copy.deepcopy(d); d2["draft"][0]["sentences"][0]["cites"][0] = "E12"; p.write_text(json.dumps(d2)); run(f"{name}: first cite -> E12", None)
        # last draft answer last sentence cite
        d2 = copy.deepcopy(d); d2["draft"][-1]["sentences"][-1]["cites"][0] = "E7"; p.write_text(json.dumps(d2)); run(f"{name}: last answer last cite -> E7", None)
        # mapping not a list
        d2 = copy.deepcopy(d); d2["mapping"] = "x"; p.write_text(json.dumps(d2)); run(f"{name}: mapping a string", None)
        d2 = copy.deepcopy(d); d2["draft"] = {"a": 1}; p.write_text(json.dumps(d2)); run(f"{name}: draft a dict", None)
    finally:
        p.write_text(orig)
