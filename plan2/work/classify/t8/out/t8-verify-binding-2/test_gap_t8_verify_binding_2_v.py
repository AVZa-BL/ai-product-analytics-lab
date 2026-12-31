"""A gap of verify_binding.py that test_gap_t8_verify_binding_2.py leaves open: the share that the
words of a split are read against is the first one of the declared segment that is not withheld.
Same helpers and ledger as test_verify_binding.py."""

from __future__ import annotations

from tests.test_verify_binding import ANDROID, VARIANTS, lines, put, split

# Two columns, `platform` and `platform=Android`, can write one segment string and so give it two
# shares; the one of `platform` is withheld.
VARIANTS["Android has a second share"] = (
    put(split(ANDROID, "share_of_change", dim="platform=Android"), "5.0", 5.0, "percent"),
)


def test_the_share_that_the_words_are_read_against_is_the_first_that_is_not_withheld() -> None:
    withheld = split(ANDROID, "share_of_change")
    second = split(ANDROID, "share_of_change", dim="platform=Android")

    found = lines(
        "Android offsets part of the fall.",
        [withheld, second],
        variant="Android has a second share",
        kind="accounts",
        segment=ANDROID,
    )

    assert [line for line in found if line.startswith("D9 share sign")] != []
