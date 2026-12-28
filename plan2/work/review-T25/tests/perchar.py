import subprocess,re,sys
base="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T25/tests/"
sys.path.insert(0,base+'c3/analyst-iv-diagnose')
from tests.blanks import BLANK_CHARACTERS
from pathlib import Path
copy=sys.argv[1]
for c in BLANK_CHARACTERS:
    p=Path(base+copy+"/analyst-iv-diagnose/src/analyst_iv_diagnose/figures.py")
    cur=p.read_text()
    old="    return ord(char) in _IGNORABLE or char == _BRAILLE_BLANK"
    assert cur.count(old)==1
    p.write_text(cur.replace(old,f"    if char == chr({ord(c)}):\n        return False\n"+old))
    try:
        r=subprocess.run([base+"rd.sh",copy,"tests/test_figures.py","tests/test_verify_figures.py","-q","--tb=no","-rf"],capture_output=True,text=True).stdout
    finally:
        p.write_text(cur)
    failed=re.findall(r"^FAILED (\S+)",r,re.M)
    fig=[f for f in failed if f.startswith('tests/test_figures.py')]
    grid=[f for f in failed if 'draws_as_nothing_is_read' in f]
    other=[f for f in failed if f not in fig and f not in grid]
    print(f"{copy} U+{ord(c):04X} test_figures={len(fig)} grid={len(grid)} other_verify_figures={len(other)}",flush=True)
