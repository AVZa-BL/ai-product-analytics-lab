#!/bin/bash
W=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixc-G6
python3 -I $W/mut.py src/analyst_iv_diagnose/decompose.py "                share_current=b / current_total," "                share_current=(a / base_total if dim == _CROSSED else b / current_total)," $W/m3.out > $W/m3.res 2>&1
echo done > $W/runmuts2.done
