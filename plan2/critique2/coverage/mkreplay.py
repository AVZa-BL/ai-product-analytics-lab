import json, sys, pathlib
from tests import test_end_to_end as e
out = pathlib.Path("out/clean"); 
import shutil
shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
p = e.written(e.saved("clean"), pathlib.Path("out"))
print(p)
