# p2w-math

Open-source sports-betting math used in production by [Play 2 Win AI](https://play2win.ai).
Devig waterfall · expected-value scorer · quarter-Kelly bankroll sizing · live line shopper.

> **Why open-source?** The picks are the product. The math is the proof.
> You can read every line of how we compute closing-line value, devig
> markets, classify pick tiers, and size bets. If we publish a number,
> you can audit how we got it.

---

## Modules

| Module | What it does |
|---|---|
| `p2w_math.devig` | Four-method devig waterfall: Pinnacle anchor → Circa anchor → multiplicative-median → Shin's method. Returns no-vig fair probabilities for any 2-way moneyline market. |
| `p2w_math.kelly` | American-odds-aware Kelly criterion with hard caps. Quarter-Kelly default + 5% bankroll ceiling. Negative-EV bets always return $0. |
| `p2w_math.scorer` | Expected-value scorer that orchestrates devig, finds the best book per side, and computes edge-at-best-book. Fail-CLOSED (returns None) when no books are quoted — it never fabricates an edge. |
| `p2w_math.line_shopper` | Real-time line-shopping engine that polls the Odds API, devigs every market, and ranks games by edge. The same logic that powers our Elite-tier subscriber dashboard. |

The companion code that runs the actual picks pipeline (kyleskom XGBoost
integration, content factory, publishing rails, auto-pause guardrail) is
NOT in this repo — that's the proprietary product. **What's open is the
math we'd want any sharp bettor to be able to verify themselves.**

---

## Quick start

```bash
pip install -e .

python -c "
from p2w_math.devig import devig_pinnacle, devig_shin, devig_multiplicative
from p2w_math.scorer import score_market, BookQuote

# Tonight's Lakers @ OKC market across 4 books:
quotes = [
    BookQuote('Pinnacle',   -135, +118),
    BookQuote('FanDuel',    -125, +106),
    BookQuote('DraftKings', -130, +110),
    BookQuote('BetRivers',  -128, +650),  # outlier!
]
snap = score_market('Oklahoma City Thunder', 'Los Angeles Lakers', quotes)
print(f'Fair home prob: {snap.fair_home_prob:.3f}')
print(f'Best edge: {snap.best_side_edge_pct:+.2f}% on '
      f'{snap.best_side_team} at {snap.best_side_book} ({snap.best_side_american:+d})')
"
```

---

## The devig waterfall

NBA moneylines have ~4–5% vig (a.k.a. juice / overround). To compute
expected value against fair probability, you must remove that vig
first. We use four methods in priority order:

1. **Pinnacle anchor** (PRIMARY) — Pinnacle is the sharpest book in the
   world; their margin is razor-thin and symmetric. We multiplicative-devig
   their two-way market and treat the result as fair.
2. **Circa anchor** (BACKUP) — Circa Sports (Las Vegas) is the
   second-sharpest book, used when Pinnacle isn't quoted.
3. **Multiplicative-median** — fall through when neither sharp anchor is
   available. Take the median ML across all books, then multiplicative-devig.
4. **Shin's method** — last resort. Shin's informed-trader model
   (Shin 1992) handles asymmetric vig that biases against heavy favorites.

The waterfall fails closed if ALL four methods raise. We never fabricate
a fair probability.

See [docs/devig_waterfall.md](docs/devig_waterfall.md) for the math.

---

## Quarter-Kelly with a 5% cap

The Kelly criterion gives the long-run optimal bet size for a known edge.
But full Kelly's drawdowns are brutal — even a +EV bettor expects to lose
50%+ of bankroll at some point.

We default to **quarter-Kelly** (× 0.25) AND cap any single bet at 5% of
bankroll. The cap kicks in for high-edge picks; without it a calibrated
70%+ confidence pick would size at 15-25% of bankroll and one bad
variance run wipes you out.

```python
from p2w_math.kelly import kelly_stake

rec = kelly_stake(bankroll=1000, confidence=0.78, american_odds=-110)
print(f'Stake: ${rec.stake_dollars:.2f} ({rec.pct_of_bankroll:.2f}% of bankroll)')
print(f'Edge: {rec.edge_pct:+.2f}%, full Kelly would size {rec.full_kelly_frac:.4f}')
print(f'Capped: {rec.full_kelly_frac > rec.capped_frac}')
```

---

## Honesty guarantees

Every public number this library produces comes from explicit math you
can re-derive. Specifically:

- `score_market()` returns None when no books are quoted. It never
  fabricates a fair probability.
- `kelly_stake()` returns $0 on negative-EV bets. It never recommends a
  losing bet.
- `devig_*()` raises on invalid inputs (zero odds, sum-of-implied = 0).
  No silent fallback.
- The "best book per side" is the book offering the longest American
  odds for that outcome — you can verify by hand.

This is the same code that runs in our production picks subscription.
If we ever say "edge of +X%" on a public surface, this is how we got X.

---

## NOT in this repo

- The kyleskom XGBoost model integration (proprietary, but kyleskom's
  upstream is at https://github.com/kyleskom/NBA-Machine-Learning-Sports-Betting)
- Our pick-publishing rails (Discord, Telegram, Whop)
- Our compliance + honesty walls (also proprietary, but the principles
  are documented in our [tech blog](https://play2win.ai/blog))
- Subscriber data, results history, win-rate computation

These live in the closed Play 2 Win AI codebase. **The math is the
proof; the picks are the product.**

---

## License

MIT. Build whatever you want with this. Attribution appreciated but not
required.

---

## Compliance notice

This library is provided for entertainment and educational use only.
Sports betting involves real-money risk. We are not licensed financial
advisors. Past results don't guarantee future outcomes. **21+ ONLY.**
**Gamble responsibly. 1-800-GAMBLER.** Sports betting is restricted in:
NY, MA, IL, NV, WA. Check local laws before any wagering activity.
