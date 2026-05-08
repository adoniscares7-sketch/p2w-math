"""Single-game example: score one market across 4 books."""
from p2w_math.scorer import BookQuote, score_market
from p2w_math.kelly import kelly_stake


# Tonight's hypothetical Lakers @ OKC market.
quotes = [
    BookQuote("Pinnacle",   -135, +118),
    BookQuote("FanDuel",    -125, +106),
    BookQuote("DraftKings", -130, +110),
    BookQuote("BetRivers",  -128, +650),  # outlier
]

snap = score_market("Oklahoma City Thunder", "Los Angeles Lakers", quotes)
if snap is None:
    print("No quotes.")
    raise SystemExit(0)

print(f"Devig method:    {snap.devig_method}")
print(f"Anchor book:     {snap.devig_anchor_book or '(median)'}")
print(f"Fair home prob:  {snap.fair_home_prob:.3f}")
print(f"Fair away prob:  {snap.fair_away_prob:.3f}")
print()
print(f"Best home book:  {snap.best_home_book} @ "
      f"{'+' if snap.best_home_american > 0 else ''}{snap.best_home_american}")
print(f"  edge:          {snap.best_home_edge_pct:+.3f}%")
print(f"Best away book:  {snap.best_away_book} @ "
      f"{'+' if snap.best_away_american > 0 else ''}{snap.best_away_american}")
print(f"  edge:          {snap.best_away_edge_pct:+.3f}%")
print()
if snap.publishable:
    side = snap.best_side_team
    book = snap.best_side_book
    price = snap.best_side_american
    edge = snap.best_side_edge_pct
    print(f"PUBLISHABLE — {side} at {book} ({'+' if price > 0 else ''}{price}) "
          f"= {edge:+.2f}% edge")
    # Size the bet via quarter-Kelly with 5% cap.
    if snap.best_side == "home":
        confidence = snap.fair_home_prob
    else:
        confidence = snap.fair_away_prob
    rec = kelly_stake(bankroll=1000, confidence=confidence, american_odds=price)
    print(f"Suggested stake on $1000 bankroll: ${rec.stake_dollars:.2f} "
          f"({rec.pct_of_bankroll:.2f}% of bankroll)")
else:
    print(f"NOT PUBLISHABLE — best edge {snap.best_side_edge_pct:+.2f}% "
          f"is below 2% bronze floor.")
