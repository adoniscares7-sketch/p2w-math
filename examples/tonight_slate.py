"""Tonight's full NBA slate: poll Odds API + rank by edge.

Usage:
    export ODDS_API_KEY="<your-key-from-the-odds-api.com>"
    python examples/tonight_slate.py
"""
import os
import sys

from p2w_math.line_shopper import fetch_and_score
from p2w_math.kelly import kelly_stake


def main() -> int:
    api_key = os.environ.get("ODDS_API_KEY")
    if not api_key:
        print("Set ODDS_API_KEY env var. Get one at https://the-odds-api.com")
        return 2
    games = fetch_and_score(api_key, sport_key="basketball_nba")
    if not games:
        print("No games today, or Odds API returned empty.")
        return 0

    print(f"\n{len(games)} NBA games tonight, ranked by best edge:\n")
    print(f"{'GAME':<48} {'PICK':<24} {'BOOK':<14} {'PRICE':>7} {'EDGE':>8} {'STAKE':>10}")
    print("-" * 122)
    for g in games:
        s = g.snapshot
        edge = s["best_side_edge_pct"]
        price = s["best_side_american"]
        price_str = f"+{price}" if price > 0 else str(price)
        # Quarter-Kelly stake on a $1000 bankroll, capped at 5%.
        conf = s["fair_home_prob"] if s["best_side"] == "home" else s["fair_away_prob"]
        rec = kelly_stake(bankroll=1000, confidence=conf, american_odds=price)
        stake_str = f"${rec.stake_dollars:.2f}"
        matchup = f"{g.away_team} @ {g.home_team}"
        marker = "✓" if s["publishable"] else " "
        print(f"{marker} {matchup[:46]:<46} {s['best_side_team'][:24]:<24} "
              f"{s['best_side_book'][:14]:<14} {price_str:>7} {edge:+7.2f}% {stake_str:>10}")
    print("\n✓ = passes the 2% bronze edge floor (publishable)\n")
    print("21+ ONLY • Entertainment + educational use only • Not investment advice")
    print("1-800-GAMBLER • Restricted in: NY, MA, IL, NV, WA")
    return 0


if __name__ == "__main__":
    sys.exit(main())
