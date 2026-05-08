"""Expected-value scorer tests."""
import pytest

from p2w_math.scorer import BookQuote, score_market, PUBLISH_MIN_EDGE_PCT


def test_score_market_empty_returns_none():
    assert score_market("A", "B", []) is None


def test_score_market_pinnacle_anchor_picked():
    quotes = [
        BookQuote("Pinnacle",   -135, +118),
        BookQuote("FanDuel",    -125, +106),
        BookQuote("DraftKings", -130, +110),
    ]
    snap = score_market("Home", "Away", quotes)
    assert snap is not None
    assert snap.devig_method == "pinnacle_anchor"
    assert snap.devig_anchor_book == "Pinnacle"


def test_score_market_falls_back_to_circa():
    quotes = [
        BookQuote("Circa Sports", -135, +118),
        BookQuote("FanDuel",      -125, +106),
    ]
    snap = score_market("Home", "Away", quotes)
    assert snap is not None
    assert snap.devig_method == "circa_anchor"


def test_score_market_falls_back_to_multiplicative_median():
    quotes = [
        BookQuote("FanDuel",    -125, +106),
        BookQuote("DraftKings", -130, +110),
        BookQuote("BetMGM",     -128, +108),
    ]
    snap = score_market("Home", "Away", quotes)
    assert snap is not None
    assert snap.devig_method == "multiplicative_median"


def test_score_market_publishable_flag():
    # Construct a market where one side has clear +EV.
    quotes = [
        BookQuote("Pinnacle", -200, +160),  # fair home ~63%, away ~37%
        BookQuote("Outlier",  -180, +200),  # +200 on away pays 33% breakeven; fair 37% → +EV
    ]
    snap = score_market("Home", "Away", quotes)
    assert snap is not None
    assert snap.best_side == "away"
    assert snap.best_side_edge_pct > PUBLISH_MIN_EDGE_PCT
    assert snap.publishable is True


def test_score_market_returns_none_on_zero_odds():
    quotes = [BookQuote("Bad", 0, 0)]
    assert score_market("A", "B", quotes) is None


def test_score_market_with_single_book():
    quotes = [BookQuote("Pinnacle", -110, -110)]
    snap = score_market("A", "B", quotes)
    assert snap is not None
    assert snap.fair_home_prob == pytest.approx(0.5, abs=1e-3)
    assert snap.fair_away_prob == pytest.approx(0.5, abs=1e-3)
    assert snap.book_count == 1
