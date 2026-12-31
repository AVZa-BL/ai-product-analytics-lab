"""Gaps of the premise module that the mutation run found: a direction word against a positive
change, and the two sentences of the model's instructions that tell it what it returns."""

import pytest

from analyst_iv_diagnose.premise import premise_request
from tests.test_premise import BRIEF, METRIC, quotes_of, read, way


def test_a_direction_word_that_rose_agrees_with_a_positive_change():
    """`rose` against a positive change reads `yes`: the sign `positive` is keyed to the up words."""
    premise = read(quotes_of(direction="rose 8% overall"), change="454.3")

    assert premise.direction_agrees == way("rose", "positive")


@pytest.mark.parametrize(
    "fragment",
    [
        pytest.param("You return quotations from it and never judgements", id="never-a-judgement"),
        pytest.param("Return one JSON object with exactly these five fields.", id="one-object"),
    ],
)
def test_the_instructions_tell_the_model_it_returns_quotations_in_one_object(fragment):
    """The model is told that it quotes and never judges, and to return one object of five fields."""
    assert fragment in premise_request(BRIEF, metric=METRIC).system
