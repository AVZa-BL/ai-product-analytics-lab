"""Throwaway: parse contract 8.4 rows into (class, words, rule, pass, fail) for cross-checking words.py."""
import re, sys, json
C = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
lines = open(C, encoding="utf-8").read().split("\n")
rows = []
for n in range(427, 445):  # 1-based lines 428..444 -> index 427..443
    ln = lines[n-1] if False else lines[n]
for i, ln in enumerate(lines, 1):
    if 428 <= i <= 444:
        cells = [c.strip() for c in ln.strip().strip("|").split(" | ")]
        rows.append((i, cells))
for i, c in rows:
    print(i, len(c), c[0][:40], "||", c[1][:80])
json.dump([{"line": i, "cells": c} for i, c in rows], open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
