#!/bin/bash
W=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixc-G6
python3 -I $W/mut.py src/analyst_iv_diagnose/decompose.py "                contribution_pp=change / base_total," "                contribution_pp=(net / len(parts) if dim == _CROSSED else change) / base_total," $W/m1b.out > $W/m1b.res 2>&1
python3 -I $W/mut.py src/analyst_iv_diagnose/decompose.py "            days[row.period] = days.get(row.period, Fraction(0)) + held" "            days[row.period] = days.get(row.period, Fraction(0)) + (held * 2 if key.startswith('country=') and row.period == date(2026, 10, 15) else held)" $W/m2.out > $W/m2.res 2>&1
echo done > $W/runmuts.done
