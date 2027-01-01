"""Pins what the premise module reads of a rise, which the rest of the suite left unpinned: a
direction word of a rise agrees with a positive change."""

from __future__ import annotations

from tests.test_premise import quotes_of, read, way


def test_a_direction_word_that_rose_agrees_with_a_positive_change():
    premise = read(quotes_of(direction="rose 8% overall"), change="454.3")

    assert premise.direction_agrees == way("rose", "positive")
