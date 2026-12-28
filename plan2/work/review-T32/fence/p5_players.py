"""P5: the players reader and the changelog reader on hostile bytes; messages and what they print."""
import io, sys
from analyst_iv_diagnose.readers.table import read_table
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.readers.changelog import read_changelog
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.cli import _say

def players(text, label):
    try:
        act, seen = read_players(read_table("players.csv", text.encode("utf-8", "surrogateescape") if isinstance(text, str) else text))
        print(f"[{label}] OK days={ {str(k): sorted(v) for k, v in act.items()} } first_seen={ {k: str(v) for k, v in seen.items()} }")
    except InputError as e:
        print(f"[{label}] InputError: {str(e)[:300]!r} problems={len(e.problems)}")

hdr = "player_id,date,first_seen\n"
players(hdr + ",2026-11-23,2026-11-01\n", "empty id")
players(hdr + "P1,2026-11-23,2026-12-30\n", "first_seen after the day (and after as_of)")
players(hdr + "P1,2026-11-23,2026-11-01\nP1 ,2026-11-23,2026-11-01\n", "id with trailing space repeated on the day")
players(hdr + "P1,2026-11-23,2026-11-01\np1,2026-11-23,2026-11-01\n", "case differs")
players(hdr + "P1,2026-11-23,2026-11-01\nP1,2026-11-23,2026-11-01\n", "same id twice same day")
players(hdr + "P1,2026-11-23,2026-11-01\nP1,2026-11-24,2026-11-02\n", "two first_seen")
players(hdr + "P1,2026-11-23T10:00,2026-11-01\n", "datetime")
players(hdr + "P1,2026-W48,2026-11-01\n", "iso week")
players(hdr + "P1,11/23/2026,2026-11-01\n", "us date")
players(hdr + "P1,2026-02-30,2026-11-01\n", "impossible date")
players(hdr + "P1,2026-11-23,2026-11-01\r\n", "crlf")
players("\ufeff" + hdr + "P1,2026-11-23,2026-11-01\n", "BOM")
players(hdr + "P1\x00,2026-11-23,2026-11-01\n", "NUL")
players(b"player_id,date,first_seen\nP\xed\xa0\x80,2026-11-23,2026-11-01\n", "encoded lone surrogate")
players(hdr + "\"P1\n=cmd|' /C calc'!A0\",2026-11-23,2026-11-01\n", "formula+newline id")
players(hdr + "P" * 100000 + ",2026-11-23,2026-11-01\n", "long id")
players(hdr + "P" * 200000 + ",2026-11-23,2026-11-01\n", "too long id")
players(hdr + "".join(f"P{i},2026-11-{23+(i%3)},2026-11-01\n" for i in range(3)) + "x,notadate,2026-11-01\n"*30, "30 bad rows")
