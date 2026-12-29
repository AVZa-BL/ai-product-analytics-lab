"""Patch the fenced file blocks of plan sections (python3 -I).

block_span(text, path)            -> (start, end, body) of the single '<!-- file: path -->' block
cut_block(section, path, old, new, count=1)   surgical replacement inside the body of that block (asserts count)
from_sandbox(section, path)       replace the whole block by what embed.py would write for the sandbox file now
"""
import os
import re
import sys
from pathlib import Path

P2 = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SANDBOX = P2 / "sandbox2"
PROJECT = "analyst-iv-diagnose"
BLOCK = re.compile(
    r"<!-- (?P<kind>file|patch|copy): (?P<path>[^ ]+?)(?: from (?P<src>[^ ]+?))? -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)",
    re.S,
)
sys.path.insert(0, str(P2 / "tools"))
os.environ.setdefault("PLAN_SANDBOX", str(SANDBOX))
os.environ.setdefault("PLAN_PROJECT", PROJECT)
import embed  # noqa: E402


def _path(rel):
    return rel if rel.startswith(PROJECT + "/") else f"{PROJECT}/{rel}"


def block_span(text, rel):
    path = _path(rel)
    found = [m for m in BLOCK.finditer(text) if m.group("kind") == "file" and m.group("path") == path]
    assert len(found) == 1, f"{path}: {len(found)} blocks"
    m = found[0]
    return m.start(), m.end(), (m.group("body") or "") + "\n"


def cut_block(section, rel, old, new="", count=1):
    p = Path(section)
    text = p.read_text(encoding="utf-8")
    start, end, body = block_span(text, rel)
    n = body.count(old)
    assert n == count, f"{section} {rel}: expected {count}, found {n}: {old[:80]!r}"
    new_body = body.replace(old, new)
    m = BLOCK.match(text, start)
    fence = m.group("fence")
    head = text[start:m.start("body")] if m.group("body") is not None else None
    assert head is not None
    new_text = text[: m.start("body")] + new_body.rstrip("\n") + text[m.end("body"):]
    p.write_text(new_text, encoding="utf-8")


def from_sandbox(section, rel):
    p = Path(section)
    text = p.read_text(encoding="utf-8")
    start, end, _ = block_span(text, rel)
    new_block = embed.do_file(_path(rel)) + "\n"
    p.write_text(text[:start] + new_block + text[end:], encoding="utf-8")


def replace_text(section, old, new, count=1):
    p = Path(section)
    text = p.read_text(encoding="utf-8")
    n = text.count(old)
    assert n == count, f"{section}: expected {count}, found {n}: {old[:80]!r}"
    p.write_text(text.replace(old, new), encoding="utf-8")


ORIG = P2 / "work" / "patches" / "fixd-F2" / "tests.orig"


def orig_text(rel):
    """The file as the sandbox held it before group F2 (tests only)."""
    assert rel.startswith("tests/"), rel
    return (ORIG / rel[len("tests/"):]).read_text(encoding="utf-8")


def swap_to_sandbox(section, rel):
    """Replace the block by the sandbox file now, asserting that the block was the sandbox file before F2 (so the
    block holds nothing of another era)."""
    text = Path(section).read_text(encoding="utf-8")
    _, _, body = block_span(text, rel)
    assert body == orig_text(rel), f"{section} {rel}: the block is not the file as it was before F2"
    from_sandbox(section, rel)


def add_block_after(section, anchor_rel, new_rel):
    """Insert the embed of a new file (from the sandbox) after the block of anchor_rel, separated by one blank line."""
    p = Path(section)
    text = p.read_text(encoding="utf-8")
    _, end, _ = block_span(text, anchor_rel)
    new_block = embed.do_file(_path(new_rel)) + "\n"
    p.write_text(text[:end] + "\n" + new_block + text[end:], encoding="utf-8")


def drop_block(section, rel):
    """Delete a whole file block; its preceding blank line goes with it (the text before is kept as it is)."""
    p = Path(section)
    text = p.read_text(encoding="utf-8")
    start, end, _ = block_span(text, rel)
    # blank line before the block, and the one after
    before = text[:start].rstrip("\n") + "\n\n"
    after = text[end:].lstrip("\n")
    p.write_text(before + after, encoding="utf-8")
