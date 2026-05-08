# The devig waterfall

Sportsbooks add a margin (vig / juice / overround) to every market. To
compute expected value against fair probability, you have to remove
that margin first. This document explains exactly how `p2w_math.scorer`
does it.

## What is vig?

Take a typical NBA moneyline at -110 / -110 (Heat home, Lakers away).

- Implied probability of home winning at -110: 110 / (110 + 100) = **52.38%**
- Implied probability of away winning at -110: same = **52.38%**
- Sum: **104.76%**

The 4.76% above 100% is the vig. The book pockets it on average.

For a fair-probability calculation, we need to renormalize so the two
sides sum to 100%. The naive approach (multiplicative / proportional)
divides each by the sum:

- Fair home: 0.5238 / 1.0476 = **0.5000**
- Fair away: 0.5238 / 1.0476 = **0.5000**

For a symmetric market this is correct. For an ASYMMETRIC market like
-300 / +250, multiplicative gives a slightly biased answer because the
book typically extracts more vig from the favorite side.

## The four methods

We try methods in priority order, falling through only if the prior
one raises:

### 1. Pinnacle anchor (PRIMARY)

Pinnacle is the sharpest sportsbook in the world. They:
- Operate on razor-thin margins (~2-3% on NBA MLs vs 4-5% at retail US books)
- Adjust lines instantly to follow sharp action
- Distribute vig roughly symmetrically

So: if Pinnacle is in our quote set, we use ONLY Pinnacle's two-way
market and multiplicative-devig it. The thin symmetric margin means
multiplicative is essentially exact. Pinnacle's price IS the consensus
fair price, modulo a sub-1pp correction.

### 2. Circa anchor (BACKUP)

Circa Sports (Las Vegas) is the second-sharpest book, used when
Pinnacle isn't in the Odds API response (it's whitelisted in some
endpoints but not always present in v4 NBA payloads). Same algorithm:
multiplicative devig of Circa's two-way market.

### 3. Multiplicative-median (BACKUP 2)

Fall through when neither sharp anchor is available. Take the median
ML across all books quoted, then multiplicative-devig the median pair.
Median is more robust to outlier books than mean — if FanDuel is at
-130 and the others are at -125, the median pulls the right way.

### 4. Shin's method (LAST RESORT)

Shin (1992) introduced an informed-trader model: a fraction `z` of
bettors are insiders with perfect information. The book sets odds to
break even against this mix. Solving for `z` and recovering fair
probabilities is the Shin devig.

Shin matters when the vig is highly asymmetric (e.g., the book is
charging more on the favorite side because they expect more action
there). For symmetric markets, Shin collapses back to multiplicative.

We use Shin as the last fallback because:
- It assumes informed-trader fraction is constant across books, which
  isn't strictly true
- The closed-form 2-way solution is numerically tricky near z=0
- For the markets where it matters (heavy favorites), the disagreement
  vs multiplicative is usually < 2 percentage points

## Why a waterfall instead of one method?

Because no single method is best across all situations:

| Situation | Best method | Why |
|---|---|---|
| Pinnacle quoted | Pinnacle anchor | Sharpest book; thin symmetric vig |
| Circa quoted, Pinnacle absent | Circa anchor | Sharp + accessible from US |
| Many books, no anchors | Multiplicative-median | Robust to outliers |
| Asymmetric heavy-favorite market | Shin | Corrects informed-trader bias |

The waterfall codifies "use the best method available." If we ever lose
Pinnacle access (Odds API tier change), we don't lose accuracy — we just
fall through.

## Code

```python
from p2w_math.scorer import BookQuote, score_market

quotes = [
    BookQuote("Pinnacle",   -135, +118),
    BookQuote("FanDuel",    -125, +106),
    BookQuote("DraftKings", -130, +110),
]
snap = score_market("Home Team", "Away Team", quotes)

print(snap.devig_method)        # "pinnacle_anchor"
print(snap.devig_anchor_book)   # "Pinnacle"
print(snap.fair_home_prob)      # 0.555 — Pinnacle's no-vig fair price
print(snap.fair_away_prob)      # 0.445
```

## Honesty guarantee

`score_market()` returns `None` if `_devig_waterfall()` raises (which
happens when there are zero books quoted). It NEVER returns a synthetic
fair probability. There's no "default" devig output — if we can't do
the math from real input, we fail closed.

This is the same code path that runs in our production picks pipeline.
When we publicly say "edge of +X% on side Y," X comes from this exact
function called on the exact quote set you'd see in the Odds API.

## Further reading

- Shin, H. S. (1992). "Prices of state contingent claims with insider
  traders, and the favourite-longshot bias."
- Strumbelj, E. (2014). "On determining probability forecasts from
  betting odds." International Journal of Forecasting.
- Buchdahl, J. (2015). *Squares & Sharps, Suckers & Sharks.* (Practical
  introduction to devig methods for sports bettors.)
