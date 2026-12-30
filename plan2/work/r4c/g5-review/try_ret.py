import sys
from analyst_iv_diagnose.readers.table import read_table
from analyst_iv_diagnose.readers import retention
data = open(sys.argv[1], 'rb').read()
t = read_table(sys.argv[1].split('/')[-1], data)
try:
    print(retention.read_retention(t, None))
except Exception as e:
    print(type(e).__name__, e)
