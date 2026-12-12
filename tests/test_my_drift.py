import math

import pytest

from lab.drift import psi


def test_identical_distributions_have_zero_psi():
    rates = {"giao_tre": 1, "khac": 0}
    assert psi(rates, rates) == 0


def test_missing_categories_on_both_sides_use_epsilon():
    before = {"giao_tre": 0.5, "khac": 0.5}
    after = {"giao_tre": 0.5, "hang_hong": 0.5}
    assert psi(before, after, eps=0.01) == pytest.approx(2 * 0.49 * math.log(50))
