# Architecture

```
+------------------------------------------------------+
|  Your code                                           |
|    quotes = [BookQuote(...), BookQuote(...), ...]    |
|    snap = score_market(home, away, quotes)           |
|    rec  = kelly_stake(bankroll, conf, american_odds) |
+----------------+-------------------------------------+
                 |
                 v
+------------------------------------------------------+
|  p2w_math.scorer                                     |
|    - score_market()                                  |
|    - _devig_waterfall()                              |
|    - _edge_pct()                                     |
+----------------+-------------------------------------+
                 |
       +---------+---------+----------+
       v         v         v          v
+----------+ +-------+ +-----------+ +-----+
|pinnacle  | |circa  | |multiplica-| |shin |
|_anchor   | |_anchor| |tive       | |     |
+----------+ +-------+ +-----------+ +-----+
       \         |         /          /
        \        |        /          /
         v       v       v          v
+------------------------------------------+
|  p2w_math.devig._common                  |
|    - american_to_decimal                 |
|    - american_to_implied_prob            |
|    - two_way_implied_probs               |
|    - vig_pct                             |
+------------------------------------------+

+------------------------------------------+
|  p2w_math.kelly                          |
|    - kelly_stake()                       |
|    - full_kelly_fraction()               |
|    - american_to_decimal (re-exported)   |
+------------------------------------------+

+------------------------------------------+
|  p2w_math.line_shopper                   |
|    - fetch_and_score()                   |
|    - quotes_from_oddsapi_game()          |
|    - main() (CLI: p2w-line-shopper)      |
|       calls into Odds API, runs every    |
|       game through scorer.score_market   |
+------------------------------------------+
```

## Layering

The library is strictly layered:

1. **`devig._common`** — pure odds-conversion math. Zero dependencies.
2. **`devig.{multiplicative,shin,pinnacle_anchor,circa_anchor}`** — each
   devig method as a single pure function. Depend only on `_common`.
3. **`scorer`** — orchestrator. Depends on all four devig methods.
4. **`kelly`** — independent. Depends only on `_common` (re-imported).
5. **`line_shopper`** — only module that does I/O (calls Odds API).
   Depends on `scorer`.

This means you can use any subset:
- Just `kelly_stake()` for sizing if you compute fair probs elsewhere
- Just `score_market()` for fair-prob math if you have your own quote source
- Just `devig_pinnacle()` if you only ever use Pinnacle prices
- The whole `line_shopper.fetch_and_score()` if you want a turnkey CLI

## What this library is NOT

- Not a backtester. We don't store historical odds; you can't
  retroactively "what if" against past games.
- Not a model. The kyleskom NBA XGBoost model lives in a different
  repo (https://github.com/kyleskom/NBA-Machine-Learning-Sports-Betting).
  This library takes its `confidence` as input from whatever model you use.
- Not a results tracker. If you want CLV / win-rate computation, build
  it on top of this — the math you need is here, but the persistence is
  on you.

The closed Play 2 Win AI codebase has all three (backtester, model
integration, results tracker). We open-source the math because the
math is the part that should be auditable. The product is the picks +
the operational discipline of running them.

## Dependencies

Zero hard dependencies for the core math. The library uses only the
Python standard library — `urllib`, `json`, `dataclasses`, `statistics`,
`re`. Anyone can read every line of the dependency surface.

`pytest` is the only dev dependency, and only for running the test
suite.

## Versioning

Semver. `1.x.y` covers the public API documented in `__init__.py`:
- `BookQuote`, `EvSnapshot`, `score_market`
- `kelly_stake`, `full_kelly_fraction`
- `devig.devig_*` functions

Internal helpers (anything starting with `_`) can change without a
major version bump.

`2.0` will land if/when we adopt a different signature for any of the
above (e.g., adding 3-way market support might require a different
`score_market` shape).
