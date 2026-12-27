"""E4: what bounds the number of facts of a brief once MAX_FACTS is gone."""
import resource, time, sys
from analyst_iv_diagnose.readers.text import read_text
from analyst_iv_diagnose.ledger import build_ledger

for n in (100_000, 400_000):
    data = ("a\n\n" * n).encode()
    t = time.time()
    facts = read_text("brief.md", data)
    t1 = time.time() - t
    t = time.time()
    ledger = build_ledger(facts)
    t2 = time.time() - t
    t = time.time()
    size = len(ledger.render())
    t3 = time.time() - t
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print(f"{n:>8} paragraphs ({len(data)/1e6:.1f} MB): read {t1:.1f}s, ledger {t2:.1f}s, render {t3:.1f}s ({size:,} chars), peak RSS {rss:.0f} MB, facts {len(facts):,}")
