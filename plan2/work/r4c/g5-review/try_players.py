import sys
from analyst_iv_diagnose.readers.table import read_table
from analyst_iv_diagnose.readers.players import read_players
data = open(sys.argv[1], 'rb').read()
try:
    print(read_players(read_table(sys.argv[1].split('/')[-1], data)))
except Exception as e:
    print(type(e).__name__, e)
