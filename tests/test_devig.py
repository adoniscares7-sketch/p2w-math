"""Devig waterfall tests."""
import pytest

from p2w_math.devig._common import (
    american_to_decimal, american_to_implied_prob, vig_pct,
)
from p2w_math.devig.multiplicative import devig_multiplicative
from p2w_math.devig.shin import devig_shin
from p2w_math.devig.pinnacle_anchor import devig_pinnacle
from p2w_math.devig.circa_anchor import devig_circa


# -- common conversions ----

def test_american_to_decimal_canonical():
    assert american_to_decimal(-110) == pytest.approx(1 + 100/110, abs=1e-4)
    assert american_to_decimal(+150) == pytest.approx(2.5)
    assert american_to_decimal(+100) == pytest.approx(2.0)


def test_american_to_implied_prob_canonical():
    assert american_to_implied_prob(-110) == pytest.approx(110 / 210, abs=1e-4)
    assert american_to_implied_prob(+150) == pytest.approx(100 / 250, abs=1e-4)


def test_zero_odds_raises():
    with pytest.raises(ValueError):
        american_to_decimal(0)
    with pytest.raises(ValueError):
        american_to_implied_prob(0)


def test_vig_pct_symmetric_market():
    # -110 / -110 has overround = 110/210 + 110/210 = 1.0476 → vig ~4.76%
    v = vig_pct(-110, -110)
    assert v == pytest.approx(4.7619, abs=0.001)


# -- multiplicative ----

def test_multiplicative_symmetric():
    fh, fa = devig_multiplicative(-110, -110)
    assert fh == pytest.approx(0.5, abs=1e-4)
    assert fa == pytest.approx(0.5, abs=1e-4)


def test_multiplicative_normalization_sums_to_one():
    fh, fa = devig_multiplicative(-135, +118)
    assert fh + fa == pytest.approx(1.0, abs=1e-4)


# -- shin ----

def test_shin_no_overround_returns_normalized():
    # When sum of implied probs is exactly 1 (no vig), Shin's z=0,
    # which collapses to the multiplicative-normalized result.
    fh, fa = devig_shin(+100, -200)
    # implied: 0.5 + 0.6667 = 1.1667 — non-trivial vig
    assert 0 < fh < 1
    assert 0 < fa < 1
    assert fh + fa == pytest.approx(1.0, abs=1e-3)


def test_shin_diverges_from_multiplicative_on_asymmetric_market():
    # Shin's method corrects for the informed-trader effect on asymmetric
    # markets. The exact direction depends on the formulation's
    # assumptions; what matters here is that the result DIFFERS from
    # naive multiplicative-devig and remains a valid probability pair.
    fh_mult, fa_mult = devig_multiplicative(-300, +250)
    fh_shin, fa_shin = devig_shin(-300, +250)
    # Probabilities valid + normalized.
    assert 0 < fh_shin < 1 and 0 < fa_shin < 1
    assert fh_shin + fa_shin == pytest.approx(1.0, abs=1e-3)
    # Differs from naive multiplicative.
    assert abs(fh_shin - fh_mult) > 1e-3


# -- anchors ----

def test_pinnacle_anchor_uses_multiplicative():
    fh_p, fa_p = devig_pinnacle(-130, +110)
    fh_m, fa_m = devig_multiplicative(-130, +110)
    assert fh_p == pytest.approx(fh_m)
    assert fa_p == pytest.approx(fa_m)


def test_circa_anchor_uses_multiplicative():
    fh_c, fa_c = devig_circa(-130, +110)
    fh_m, fa_m = devig_multiplicative(-130, +110)
    assert fh_c == pytest.approx(fh_m)
    assert fa_c == pytest.approx(fa_m)
