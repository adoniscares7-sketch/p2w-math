"""Kelly criterion + bankroll cap tests."""
import pytest

from p2w_math.kelly import (
    american_to_decimal,
    american_to_implied_prob,
    full_kelly_fraction,
    kelly_stake,
    KELLY_FRACTION_DEFAULT,
    BANKROLL_CAP_PCT_DEFAULT,
)


def test_full_kelly_no_edge_is_negative():
    # Implied prob at -110 is ~0.524. p=0.5 means -EV → negative Kelly.
    f = full_kelly_fraction(prob=0.5, american_odds=-110)
    assert f < 0


def test_full_kelly_modest_edge():
    # p=0.55 at -110 (implied 0.524) → small +EV.
    f = full_kelly_fraction(prob=0.55, american_odds=-110)
    assert 0.0 < f < 0.10


def test_full_kelly_strong_edge():
    # p=0.7 at -110 → large +EV.
    f = full_kelly_fraction(prob=0.7, american_odds=-110)
    assert 0.30 < f < 0.50


def test_quarter_kelly_is_quarter_of_full():
    rec = kelly_stake(bankroll=1000, confidence=0.6, american_odds=-110,
                      kelly_fraction=0.25, bankroll_cap_pct=100)
    full = full_kelly_fraction(0.6, -110)
    assert rec.quarter_kelly_frac == pytest.approx(full * 0.25, abs=1e-4)


def test_5pct_cap_clamps_high_edge_pick():
    # A 75% confidence pick at -110 has full Kelly ~0.43, quarter ~0.107.
    # Cap at 5% should bring it down to 0.05.
    rec = kelly_stake(bankroll=1000, confidence=0.75, american_odds=-110)
    assert rec.quarter_kelly_frac > 0.05
    assert rec.capped_frac == pytest.approx(0.05, abs=1e-6)
    assert rec.stake_dollars == pytest.approx(50.0, abs=0.01)


def test_negative_ev_returns_zero_stake():
    rec = kelly_stake(bankroll=1000, confidence=0.45, american_odds=-110)
    assert rec.is_negative_ev
    assert rec.stake_dollars == 0.0
    assert rec.quarter_kelly_frac == 0.0


def test_zero_bankroll_raises():
    with pytest.raises(ValueError):
        kelly_stake(bankroll=0, confidence=0.6, american_odds=-110)


def test_invalid_kelly_fraction_raises():
    with pytest.raises(ValueError):
        kelly_stake(bankroll=1000, confidence=0.6, american_odds=-110,
                    kelly_fraction=0)


def test_plus_money_kelly():
    # +200 with 50% confidence → break-even (implied 33%, conf 50% → +17%
    # edge → modest Kelly).
    rec = kelly_stake(bankroll=1000, confidence=0.50, american_odds=+200)
    assert rec.full_kelly_frac > 0
    assert rec.stake_dollars > 0


def test_default_fraction_and_cap():
    assert KELLY_FRACTION_DEFAULT == 0.25
    assert BANKROLL_CAP_PCT_DEFAULT == 5.0
