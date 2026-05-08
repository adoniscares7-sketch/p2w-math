"""
Phase 18A — Kelly criterion sizing.

V3 hard rules (NEVER violate):
  - Quarter Kelly only. Full Kelly busts during cold streaks (variance + drift).
  - HARD CAP: 5% of bankroll per single bet. Never higher, regardless of edge.
  - American odds in, dollar stake out.
  - Negative-EV bets return $0. We never recommend a bet that loses money in
    expectation.
"""
from __future__ import annotations

from dataclasses import dataclass


KELLY_FRACTION_DEFAULT = 0.25  # quarter Kelly
BANKROLL_CAP_PCT_DEFAULT = 5.0  # 5% hard cap per bet


def american_to_decimal(american_odds: int | float) -> float:
    """+150 -> 2.50,   -120 -> 1.833"""
    o = float(american_odds)
    if o == 0:
        raise ValueError("american odds cannot be 0")
    if o >= 100:
        return 1.0 + (o / 100.0)
    return 1.0 + (100.0 / abs(o))


def american_to_implied_prob(american_odds: int | float) -> float:
    """+150 -> 0.40,  -120 -> 0.5454. With vig included."""
    o = float(american_odds)
    if o == 0:
        raise ValueError("american odds cannot be 0")
    if o > 0:
        return 100.0 / (o + 100.0)
    return abs(o) / (abs(o) + 100.0)


def full_kelly_fraction(prob: float, american_odds: int | float) -> float:
    """Returns the FULL Kelly fraction of bankroll [0..1]. Negative if -EV;
    callers should clamp to >= 0 before quarter-Kelly scaling."""
    if not 0.0 < prob < 1.0:
        raise ValueError(f"prob out of range: {prob}")
    decimal = american_to_decimal(american_odds)
    b = decimal - 1.0  # net decimal payout per $1 staked
    if b <= 0:
        return 0.0
    q = 1.0 - prob
    return (b * prob - q) / b


@dataclass
class StakeRecommendation:
    bankroll: float
    edge_pct: float
    confidence: float
    american_odds: int | float
    full_kelly_frac: float          # raw, can be negative
    quarter_kelly_frac: float       # max(0, full * 0.25)
    capped_frac: float              # clamped to BANKROLL_CAP_PCT
    stake_dollars: float
    pct_of_bankroll: float
    is_negative_ev: bool


def kelly_stake(
    bankroll: float,
    confidence: float,
    american_odds: int | float,
    *,
    kelly_fraction: float = KELLY_FRACTION_DEFAULT,
    bankroll_cap_pct: float = BANKROLL_CAP_PCT_DEFAULT,
) -> StakeRecommendation:
    """Quarter-Kelly stake sizing with a 5% bankroll cap.

    Args:
        bankroll: current bankroll in dollars
        confidence: model probability of winning, 0..1
        american_odds: best book's offered American odds for this side
        kelly_fraction: how much of full Kelly to apply. Default 0.25.
        bankroll_cap_pct: hard cap on stake as pct of bankroll. Default 5.0.

    Returns:
        StakeRecommendation. If the bet is -EV, stake_dollars == 0.
    """
    if bankroll <= 0:
        raise ValueError("bankroll must be positive")
    if not 0.0 < kelly_fraction <= 1.0:
        raise ValueError("kelly_fraction must be in (0, 1]")
    if not 0.0 < bankroll_cap_pct <= 100.0:
        raise ValueError("bankroll_cap_pct must be in (0, 100]")
    full_frac = full_kelly_fraction(confidence, american_odds)
    is_neg_ev = full_frac <= 0
    quarter_frac = max(0.0, full_frac) * kelly_fraction
    cap = bankroll_cap_pct / 100.0
    capped_frac = min(quarter_frac, cap)
    stake = round(bankroll * capped_frac, 2)
    pct = round(capped_frac * 100.0, 3)
    decimal = american_to_decimal(american_odds)
    implied = american_to_implied_prob(american_odds)
    edge_pct = (confidence - implied) * 100.0
    return StakeRecommendation(
        bankroll=bankroll,
        edge_pct=round(edge_pct, 3),
        confidence=confidence,
        american_odds=american_odds,
        full_kelly_frac=round(full_frac, 4),
        quarter_kelly_frac=round(quarter_frac, 4),
        capped_frac=round(capped_frac, 4),
        stake_dollars=stake,
        pct_of_bankroll=pct,
        is_negative_ev=is_neg_ev,
    )


if __name__ == "__main__":
    # Smoke test cases
    cases = [
        ("strong edge", 1000, 0.62, -110),
        ("modest edge", 1000, 0.55, -110),
        ("no edge",     1000, 0.50, -110),
        ("negative",    1000, 0.45, -110),
        ("plus money",  1000, 0.55, +120),
    ]
    print(f"{'case':<14} {'edge%':>7} {'kelly_full':>11} {'1/4_kelly':>10} {'capped':>7} {'stake':>9}")
    for label, br, prob, odds in cases:
        rec = kelly_stake(br, prob, odds)
        print(f"{label:<14} {rec.edge_pct:>7.2f} {rec.full_kelly_frac:>11.4f} "
              f"{rec.quarter_kelly_frac:>10.4f} {rec.capped_frac:>7.4f} "
              f"${rec.stake_dollars:>8.2f}")
