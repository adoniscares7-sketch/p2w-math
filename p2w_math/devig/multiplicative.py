"""
Multiplicative devig (a.k.a. proportional / power method, exponent=1).

Assumption: vig is distributed proportionally to each side's implied
probability. For a 2-way market, simply normalize by the sum of implieds.

Pros: simplest, fast.
Cons: assumes symmetric vig distribution. NBA spreads/MLs at -110/-110 are
fine; lopsided lines (e.g. -350/+280) tend to be biased — heavy favorites
get over-credited.
"""
from __future__ import annotations

from ._common import two_way_implied_probs


def devig_multiplicative(home_odds: int | float, away_odds: int | float) -> tuple[float, float]:
    p_h, p_a = two_way_implied_probs(home_odds, away_odds)
    s = p_h + p_a
    if s <= 0:
        raise ValueError(f"implied prob sum non-positive: {s}")
    return p_h / s, p_a / s
