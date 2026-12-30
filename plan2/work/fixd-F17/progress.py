def progress(total: int, width: int = 72) -> str:
    """The dot lines that pytest -q prints for `total` passing tests (80 columns)."""
    lines, done = [], 0
    while done < total:
        n = min(width, total - done)
        done += n
        pct = 100 if done == total else done * 100 // total
        lines.append("." * n + " " * (width - n) + f" [{pct:3d}%]")
    return "\n".join(lines)
