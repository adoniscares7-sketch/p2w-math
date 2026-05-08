"""
Common odds math primitives shared across devig methods.

Devig = remove the bookmaker's vig (margin) from posted odds to recover the
"fair" implied probability. Different methods make different assumptions about
how the book distributes its vig.
"""
from __future__ import annotations


def american_to_decimal(american_odds: int | float) -> float:
    o = float(american_odds)
    if o == 0:
        raise ValueError("american odds cannot be 0")
    if o >= 100:
        return 1.0 + (o / 100.0)
    return 1.0 + (100.0 / abs(o))


def decimal_to_american(decimal_odds: float) -> int:
    if decimal_odds <= 1.0:
        raise ValueError(f"decimal odds must be >1.0, got {decimal_odds}")
    if decimal_odds >= 2.0:
        return int(round((decimal_odds - 1.0) * 100))
    return int(round(-100.0 / (decimal_odds - 1.0)))


def american_to_implied_prob(american_odds: int | float) -> float:
    o = float(american_odds)
    if o == 0:
        raise ValueError("american odds cannot be 0")
    if o > 0:
        return 100.0 / (o + 100.0)
    return abs(o) / (abs(o) + 100.0)


def two_way_implied_probs(home_odds: int | float, away_odds: int | float) -> tuple[float, float]:
    return (
        american_to_implied_prob(home_odds),
        american_to_implied_prob(away_odds),
    )


def vig_pct(home_odds: int | float, away_odds: int | float) -> float:
    """Total overround as a percentage. ~4.5% for a -110/-110 NBA market."""
    p_home, p_away = two_way_implied_probs(home_odds, away_odds)
    return (p_home + p_away - 1.0) * 100.0
