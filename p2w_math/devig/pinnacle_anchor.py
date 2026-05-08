"""
Pinnacle anchor devig (PRIMARY method per V3 spec).

Pinnacle is the sharpest book in the world — they price closer to true
probability than any retail US book. Their margins are also razor-thin
(~2-3% on NBA MLs vs 4.5%+ at FanDuel/DraftKings). So if we can see
Pinnacle's line, we devig Pinnacle's two-way market and treat the result
as the fair probability.

Method: take Pinnacle home/away odds, devig multiplicatively (Pinnacle's
vig is so symmetric and small that multiplicative is ~optimal here per
sports-betting research — see Buchdahl 2015, Strumbelj 2014).

Output: (fair_home_prob, fair_away_prob) — the consensus "true" probabilities.
"""
from __future__ import annotations

from .multiplicative import devig_multiplicative


def devig_pinnacle(home_odds: int | float, away_odds: int | float) -> tuple[float, float]:
    """Pinnacle is sharp + thin-margin enough that multiplicative devig
    recovers fair probability with very small error (<0.5pp empirically).
    Per V3 spec, Pinnacle is the PRIMARY devig anchor."""
    return devig_multiplicative(home_odds, away_odds)
