import sys
path = sys.argv[1] + "/src/analyst_iv_diagnose/figures.py"
s = open(path).read()

def sub(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)

sub(
    "# Adapted here: _EXEMPT, _PARTS, _SPELLED, spelled_quantities (its docstring only).\n# New here: _COUNTED.\n",
    "# Adapted here: _EXEMPT, _PARTS, _SPELLED, spelled_quantities (its docstring only), scan_dates.\n"
    "# New here: _COUNTED, _DOTTED.\n",
)
sub(
    'versions, "7-day" and ISO dates, which `scan_dates` reads. Returned:',
    'versions, "7-day", ISO dates and dates written with dots (23.11.2026), which `scan_dates`\n'
    "reads. Returned:",
)
sub(
    "_STAMPS = re.compile(_DATE)\n",
    "_STAMPS = re.compile(_DATE)\n"
    "# A date written with dots, day first (23.11.2026): a day and a month that exist and four digits of\n"
    "# year. `scan` drops it with the dotted chains that are versions, and `scan_dates` reads it like an\n"
    "# ISO date. A chain with a two-digit year (01.01.25) and every other (3.4.1, 0.1.0) stays a version.\n"
    "_DOTTED = re.compile(\n"
    r'    r"(?<![\w.])(?P<day>0?[1-9]|[12][0-9]|3[01])\.(?P<month>0?[1-9]|1[0-2])\."' "\n"
    r'    r"(?P<year>[0-9]{4})(?!\.?[0-9])"' "\n"
    ")\n",
)
sub(
    '''def scan_dates(text: str) -> tuple[Stamp, ...]:
    """Return the ISO dates and instants of a text, which `scan` leaves out of its figures: V2
    holds a date that a sentence states to the entries it cites."""
    return tuple(_stamp(match) for match in _STAMPS.finditer(_plain(text)))
''',
    '''def scan_dates(text: str) -> tuple[Stamp, ...]:
    """Return the ISO dates and instants of a text and its dates written with dots, day first
    (30.11.2026), in the order of the text; `scan` leaves them out of its figures. V2 holds a date
    that a sentence states to the entries it cites. A day that does not exist (31.02.2026) is only
    the text it is written as."""
    plain = _plain(text)
    found = [(match.start(), _stamp(match)) for match in _STAMPS.finditer(plain)]
    for match in _DOTTED.finditer(plain):
        try:
            day = date(int(match["year"]), int(match["month"]), int(match["day"])).isoformat()
        except ValueError:
            day = match.group()
        found.append((match.start(), Stamp(text=match.group(), day=day, moment=None)))
    return tuple(stamp for _, stamp in sorted(found, key=lambda item: item[0]))
''',
)
open(path, "w").write(s)
print("figures.py edited")
