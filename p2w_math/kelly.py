"""
Kelly criterion sizing for Play 2 Win.

Defaults are aggressive by design:
  - Half-Kelly (0.5) as the default fraction.
  - 15% bankroll ceiling per single bet (raised from the old 5% soft limit).
  - Negative-EV bets still return $0 — pure math, not a risk control.
  - Callers can pass full Kelly (1.0) or any fraction they want.
"""
from __future__ import annotations

from dataclasses import dataclass


KELLY_FRACTION_DEFAULT = 0.5   # half Kelly — aggressive default
BANKROLL_CAP_PCT_DEFAULT = 15.0  # raised hard ceiling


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
    callers should clamp to >= 0 before scaling."""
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
    applied_kelly_frac: float       # max(0, full * kelly_fraction)
    capped_frac: float              # clamped to bankroll_cap_pct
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
    """Kelly stake sizing with aggressive defaults.

    Args:
        bankroll: current bankroll in dollars
        confidence: model probability of winning, 0..1
        american_odds: best book's offered American odds for this side
        kelly_fraction: fraction of full Kelly. Default 0.5 (half).
                        Pass 1.0 for full Kelly.
        bankroll_cap_pct: ceiling on stake as % of bankroll. Default 15.0.
                          Pass a higher number or 100 to effectively remove.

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
    applied_frac = max(0.0, full_frac) * kelly_fraction
    cap = bankroll_cap_pct / 100.0
    capped_frac = min(applied_frac, cap)
    stake = round(bankroll * capped_frac, 2)
    pct = round(capped_frac * 100.0, 3)
    implied = american_to_implied_prob(american_odds)
    edge_pct = (confidence - implied) * 100.0
    return StakeRecommendation(
        bankroll=bankroll,
        edge_pct=round(edge_pct, 3),
        confidence=confidence,
        american_odds=american_odds,
        full_kelly_frac=round(full_frac, 4),
        applied_kelly_frac=round(applied_frac, 4),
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
    print(f"{'case':<14} {'edge%':>7} {'kelly_full':>11} {'applied':>10} {'capped':>7} {'stake':>9}")
    for label, br, prob, odds in cases:
        rec = kelly_stake(br, prob, odds)
        print(f"{label:<14} {rec.edge_pct:>7.2f} {rec.full_kelly_frac:>11.4f} "
              f"{rec.applied_kelly_frac:>10.4f} {rec.capped_frac:>7.4f} "
              f"${rec.stake_dollars:>8.2f}")
