"""cut(path, old, new=''): replace old by new in the file, exactly once (assert), python3 -I safe."""
import sys
from pathlib import Path


def cut(path, old, new="", count=1):
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    n = text.count(old)
    assert n == count, f"{path}: expected {count} occurrence(s), found {n}: {old[:70]!r}"
    p.write_text(text.replace(old, new), encoding="utf-8")
