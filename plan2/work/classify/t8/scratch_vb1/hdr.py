import sys, os
sys.path.insert(0, os.getcwd())
from tests.case_data import file_set
fs = file_set("B")
print(fs["header"].read_text())
