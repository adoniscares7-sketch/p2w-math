"""
Circa anchor devig (BACKUP to Pinnacle per V3 spec).

Circa Sports (Las Vegas) is the second-sharpest book in the US market and
the US legal alternative to Pinnacle. Their NBA market is sharp + the
margin is around 3-4%, narrower than retail US books.

Used when Pinnacle isn't quoted by the Odds API (it's whitelisted in some
of their endpoints but not always present in the v4 NBA payload).

Method: same as Pinnacle anchor — multiplicative devig is appropriate for
sharp 2-way books with low vig. Reserve Shin for asymmetric retail lines.
"""
from __future__ import annotations

from .multiplicative import devig_multiplicative


def devig_circa(home_odds: int | float, away_odds: int | float) -> tuple[float, float]:
    return devig_multiplicative(home_odds, away_odds)
