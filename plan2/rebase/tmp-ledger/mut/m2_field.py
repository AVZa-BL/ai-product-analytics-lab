"""The evidence ledger: every fact a sentence may cite, with where it came from."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import asdict, dataclass
from typing import Literal

Trust = Literal["parsed", "computed", "read-from-image"]
_TRUSTS = ("parsed", "computed", "read-from-image")
Value = int | float | str | bool


@dataclass(frozen=True, kw_only=True)
class Entry:
    id: str
    key: str  # a stable machine name, e.g. "effect.variant_b.adjusted_p_value"
    label: str
    value: Value
    unit: str
    source: str
    trust: Trust
    run: str


class Ledger:
    def __init__(self) -> None:
        self._entries: list[Entry] = []

    def add(
        self, *, key: str, label: str, value: Value, source: str, trust: str, unit: str = ""
    ) -> Entry:
        if trust not in _TRUSTS:
            raise ValueError(f"trust must be one of {list(_TRUSTS)}, got {trust!r}")
        entry = Entry(
            id=f"E{len(self._entries) + 1}",
            key=key,
            label=label,
            value=value,
            unit=unit,
            source=source,
            trust=trust,  # type: ignore[arg-type]
        )
        self._entries.append(entry)
        return entry

    def get(self, entry_id: str) -> Entry | None:
        return next((e for e in self._entries if e.id == entry_id), None)

    def by_key(self, key: str) -> list[Entry]:
        return [e for e in self._entries if e.key == key]

    def rows(self) -> list[dict[str, object]]:
        return [asdict(e) for e in self._entries]

    def __iter__(self) -> Iterator[Entry]:
        return iter(self._entries)

    def __len__(self) -> int:
        return len(self._entries)
