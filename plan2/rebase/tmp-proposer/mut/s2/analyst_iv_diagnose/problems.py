"""Stand-in for the problems module (owned by another note): only what the repair loop reads."""
from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class Problem:
    code: str
    where: str
    message: str
    repairable: bool = True

    def line(self) -> str:
        return " ".join(f"[{self.code}] {self.where}: {self.message}".split())
