# Kelly criterion + the 5% cap

The Kelly criterion gives the optimal bet size for a known edge. We use
it — but with two non-negotiable safety wraps: **quarter Kelly** and a
**5% bankroll hard cap**.

## What is Kelly?

For a bet at decimal odds `D` with true win probability `p`, Kelly says
bet a fraction of bankroll equal to:

```
f = (D × p − 1) / (D − 1)
```

For -110 odds (D = 1.909) at 60% confidence:

```
f = (1.909 × 0.6 − 1) / (1.909 − 1) = 0.145
```

So 14.5% of bankroll. This maximizes long-run logarithmic growth — but
the path to that growth is brutal.

## Why full Kelly is dangerous

Full Kelly's drawdowns are mathematically lethal:

| Bankroll loss | Full-Kelly probability of hitting (over a long edge bettor's career) |
|---|---|
| 50% drawdown | 50% (one in two) |
| 75% drawdown | 25% |
| 90% drawdown | 10% |

A +EV sports bettor running full Kelly will, at SOME point in their
career, lose half their bankroll. That's the math, not the variance.
The reason: variance over many bets dominates the expected log-growth
in the short term.

Even worse: most bettors **overestimate their edge**. If you think your
edge is 5% but it's actually 3%, full-Kelly bets 67% larger than
optimal and the drawdown distribution gets even worse.

## Why we use quarter Kelly

Quarter Kelly = full Kelly × 0.25. Trade-off:

- ~75% of long-run growth (still strong)
- Drawdown distribution shifts dramatically toward survivable: 50% loss
  drops from "50% of careers" to "5% of careers"
- Robust to edge mis-estimation (if you're wrong by 2x, quarter Kelly
  is roughly half-Kelly, still on the safe side)

## Why we ALSO cap at 5%

Even quarter Kelly can run hot. A high-edge pick (+15% edge at -110)
sizes at 0.36 × 0.25 = 9% bankroll. Two of those in a row both lose
and you're down 17%.

The 5% cap is a hard ceiling. NO single bet exceeds 5% of bankroll,
regardless of how strong the calculated edge is.

This costs us a little long-run EV on the rare super-strong picks. We
think that's worth it for the survivable-drawdown profile.

## Implementation

```python
from p2w_math.kelly import kelly_stake

rec = kelly_stake(
    bankroll=1000,
    confidence=0.78,
    american_odds=-110,
)

print(rec.full_kelly_frac)       # 0.5111 (raw)
print(rec.quarter_kelly_frac)    # 0.1278 (× 0.25)
print(rec.capped_frac)           # 0.0500 (clamped to 5%)
print(rec.stake_dollars)         # 50.00
print(rec.is_negative_ev)        # False
```

## Negative-EV protection

If the math says the bet is -EV (full_kelly_fraction < 0), we ALWAYS
return $0 stake. The library never recommends a losing bet.

```python
rec = kelly_stake(bankroll=1000, confidence=0.45, american_odds=-110)
assert rec.stake_dollars == 0.0
assert rec.is_negative_ev is True
```

## Tuning the defaults

The two parameters are tunable per call:

```python
rec = kelly_stake(
    bankroll=1000,
    confidence=0.7,
    american_odds=-110,
    kelly_fraction=0.5,        # half-Kelly instead of quarter
    bankroll_cap_pct=10.0,     # 10% cap instead of 5%
)
```

We recommend NOT going higher than `kelly_fraction=0.25` and NOT going
higher than `bankroll_cap_pct=5.0`. If you have a stomach for variance
that big, you don't need this library.

## Why "bankroll" specifically

A common mistake is to size as % of NET WORTH or % of CHECKING ACCOUNT.
Kelly assumes:
1. The amount you're managing is sequestered (sports-betting only)
2. You can afford to lose all of it
3. Wins compound back into the same account

If you're betting from your rent money, all of these break and the
Kelly math doesn't apply. Set a bankroll you can lose without touching
necessities.

---

## References

- Kelly, J. L. (1956). "A new interpretation of information rate."
  *Bell System Technical Journal.*
- Thorp, E. O. (1962). *Beat the Dealer.* (Original applied-Kelly text;
  the math is identical for sports bets.)
- "Why Kelly Criterion is Often Wrong" (Vince, R. — counterpoint that
  argues for fractional Kelly via leverage-space analysis).
