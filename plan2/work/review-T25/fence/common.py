"""Shared helpers of the fence lens probes (not part of the project)."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

from analyst_iv.proposers import Proposer, ProposerError, Request, Response

HERE = Path(__file__).parent
CASE = HERE / "case"


def copy_case(name: str) -> Path:
    """A fresh copy of the generated case files (header, brief, breakdown, changelog)."""
    dest = HERE / "work" / name
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for file in ("header.md", "brief.md", "breakdown.csv", "changelog.csv"):
        shutil.copy(CASE / file, dest / file)
    return dest


_OPEN = re.compile(r'<<<DATA name=("(?:[^"\\]|\\.)*") sha256=([0-9a-f]{64})>>>\n')


def strip_fences(text: str) -> tuple[str, list[tuple[str, str]]]:
    """Remove every block whose closing marker carries the digest of its opening marker and of
    its text. Returns the rest and the (name, body) of each block found."""
    blocks: list[tuple[str, str]] = []
    out: list[str] = []
    pos = 0
    while True:
        found = _OPEN.search(text, pos)
        if found is None:
            out.append(text[pos:])
            break
        digest = found.group(2)
        closing = f"\n<<<END DATA sha256={digest}>>>"
        end = text.find(closing, found.end())
        if end == -1:
            out.append(text[pos : found.end()])  # an opening with no closing: keep it as outside
            pos = found.end()
            continue
        body = text[found.end() : end]
        if hashlib.sha256(body.encode("utf-8")).hexdigest() != digest:
            out.append(text[pos : found.end()])
            pos = found.end()
            continue
        out.append(text[pos : found.start()])
        blocks.append((json.loads(found.group(1)), body))
        pos = end + len(closing)
    return "".join(out), blocks


class Recorder:
    """A proposer that records every request and answers from a function of (request, n)."""

    def __init__(self, answer) -> None:
        self.answer = answer
        self.requests: list[Request] = []

    def propose(self, request: Request) -> Response:
        self.requests.append(request)
        n = sum(1 for r in self.requests if r.stage == request.stage)
        return Response(text=self.answer(request, n), model="probe")


def outside_text(request: Request) -> str:
    """Every character of the request that is not inside a verified fence: the system prompt, the
    text blocks with their fences removed, and the schema as JSON."""
    parts = [request.system]
    for block in request.content:
        assert block["type"] == "text"
        rest, _ = strip_fences(block["text"])
        parts.append(rest)
    parts.append("SCHEMA:" + json.dumps(request.schema, ensure_ascii=False))
    return "\n".join(parts)


sys.dont_write_bytecode = True
