import sys, json
from pathlib import Path
sys.path.insert(0, "copy")
from tests import test_end_to_end as e
folder = Path(sys.argv[2]); folder.mkdir(parents=True, exist_ok=True)
rp = e.written(e.saved(sys.argv[1]), folder)
print(rp)
