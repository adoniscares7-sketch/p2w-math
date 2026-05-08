"""
Expected-value scorer with the devig waterfall.

Public API:
    BookQuote:    one bookmaker's American odds for a 2-way market
    EvSnapshot:   computed result with fair probs + best-book + edge
    score_market: orchestrator (devig + best-book search + edge calc)

Design:
    - Fail-CLOSED: returns None when no books are quoted. Never fabricates.
    - Pure functions: no I/O, no global state. Easy to test.
    - American-odds throughout. Convert to decimal/implied as needed.

Honesty guarantee:
    If score_market() returns an EvSnapshot, every field on it was computed
    from the input quotes via documented math. There is no path that
    returns synthetic values.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from statistics import median
from typing import Any

from .devig._common import (
    american_to_decimal,
    american_to_implied_prob,
    decimal_to_american,
    two_way_implied_probs,
    vig_pct,
)
from .devig.pinnacle_anchor import devig_pinnacle
from .devig.circa_anchor import devig_circa
from .devig.multiplicative import devig_multiplicative
from .devig.shin import devig_shin


PINNACLE_KEYS = {"pinnacle", "pinnaclesports", "pinnacle sports"}
CIRCA_KEYS = {"circa", "circasports", "circa sports"}

# Publish floor: a market must have edge > this percentage on at least
# one side to be worth shopping. This is the same threshold our internal
# pick-tier classifier uses (BRONZE floor).
PUBLISH_MIN_EDGE_PCT = 2.0


@dataclass
class BookQuote:
    book: str
    home_odds: int
    away_odds: int


@dataclass
class EvSnapshot:
    fair_home_prob: float
    fair_away_prob: float
    devig_method: str
    devig_anchor_book: str | None
    best_home_book: str
    best_home_american: int
    best_home_edge_pct: float
    best_away_book: str
    best_away_american: int
    best_away_edge_pct: float
    best_side: str            # 'home' or 'away'
    best_side_team: str
    best_side_edge_pct: float
    best_side_book: str
    best_side_american: int
    book_count: int
    publishable: bool         # edge > PUBLISH_MIN_EDGE_PCT
    raw_books: list[dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _devig_waterfall(quotes: list[BookQuote]) -> tuple[float, float, str, str | None]:
    """Apply the 4-method waterfall, falling through to the next method
    ONLY if the current one raises. Returns (fair_home, fair_away, method,
    anchor_book_name). Never fabricates."""
    if not quotes:
        raise RuntimeError("devig waterfall: no books available")

    pinn = next((q for q in quotes if q.book.lower() in PINNACLE_KEYS), None)
    if pinn is not None:
        try:
            fh, fa = devig_pinnacle(pinn.home_odds, pinn.away_odds)
            return fh, fa, "pinnacle_anchor", pinn.book
        except Exception:
            pass

    circa = next((q for q in quotes if q.book.lower() in CIRCA_KEYS), None)
    if circa is not None:
        try:
            fh, fa = devig_circa(circa.home_odds, circa.away_odds)
            return fh, fa, "circa_anchor", circa.book
        except Exception:
            pass

    med_home = median(q.home_odds for q in quotes)
    med_away = median(q.away_odds for q in quotes)

    try:
        fh, fa = devig_multiplicative(med_home, med_away)
        return fh, fa, "multiplicative_median", None
    except Exception:
        pass

    fh, fa = devig_shin(med_home, med_away)
    return fh, fa, "shin", None


def _edge_pct(fair_prob: float, american_odds: int | float) -> float:
    """Edge = (decimal × p_fair) − 1, expressed as percent. Positive means
    the offered odds pay MORE than the fair probability says they should
    — i.e., +EV for the bettor."""
    decimal = american_to_decimal(american_odds)
    return (decimal * fair_prob - 1.0) * 100.0


def score_market(
    home_team: str,
    away_team: str,
    quotes: list[BookQuote],
) -> EvSnapshot | None:
    """Run the full devig + edge analysis for a single 2-way moneyline market.

    Returns None if no quotes are available, or if any odds-math operation
    raises. NEVER returns a synthetic EvSnapshot — failing closed is
    intentional.
    """
    if not quotes:
        return None
    try:
        fair_home, fair_away, method, anchor = _devig_waterfall(quotes)
    except Exception:
        return None

    best_home = max(quotes, key=lambda q: q.home_odds)
    best_away = max(quotes, key=lambda q: q.away_odds)
    try:
        eh = _edge_pct(fair_home, best_home.home_odds)
        ea = _edge_pct(fair_away, best_away.away_odds)
    except Exception:
        return None

    if eh >= ea:
        side = "home"; side_team = home_team; side_edge = eh
        side_book = best_home.book; side_amer = best_home.home_odds
    else:
        side = "away"; side_team = away_team; side_edge = ea
        side_book = best_away.book; side_amer = best_away.away_odds

    return EvSnapshot(
        fair_home_prob=round(fair_home, 4),
        fair_away_prob=round(fair_away, 4),
        devig_method=method,
        devig_anchor_book=anchor,
        best_home_book=best_home.book,
        best_home_american=int(best_home.home_odds),
        best_home_edge_pct=round(eh, 3),
        best_away_book=best_away.book,
        best_away_american=int(best_away.away_odds),
        best_away_edge_pct=round(ea, 3),
        best_side=side,
        best_side_team=side_team,
        best_side_edge_pct=round(side_edge, 3),
        best_side_book=side_book,
        best_side_american=int(side_amer),
        book_count=len(quotes),
        publishable=side_edge > PUBLISH_MIN_EDGE_PCT,
        raw_books=[asdict(q) for q in quotes],
    )


__all__ = [
    "BookQuote", "EvSnapshot", "score_market",
    "PUBLISH_MIN_EDGE_PCT",
    "american_to_decimal", "american_to_implied_prob",
    "decimal_to_american", "vig_pct",
]
