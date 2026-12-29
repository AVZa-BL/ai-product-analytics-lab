import sys, os
sys.path.insert(0, os.path.abspath("tests"))
sys.path.insert(0, "tests")
import case_data
fs = case_data.file_set("C")
for k,v in fs.items(): print(k, v)
