"""
Real-time line shopping engine.

Polls The Odds API for one or more sports, runs every game's 2-way market
through the devig waterfall, and returns the games ranked by edge.

You bring your own API key. Get one at https://the-odds-api.com (free tier
gives ~500 calls/month — plenty for 1-2 polls/hour during a season).
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .scorer import BookQuote, EvSnapshot, score_market


ODDS_API_BASE = "https://api.the-odds-api.com/v4"


def quotes_from_oddsapi_game(game: dict[str, Any], market_key: str = "h2h") -> list[BookQuote]:
    """Convert one Odds API v4 game payload to a list of BookQuote.

    Strict team-name matching: we ONLY assign home_odds when the outcome
    name matches game['home_team'], and only assign away_odds when it
    matches game['away_team']. Drops any extras (draws, unknowns) instead
    of silently overwriting.
    """
    out: list[BookQuote] = []
    bookmakers = game.get("bookmakers") or []
    home_team = game.get("home_team")
    away_team = game.get("away_team")
    if not home_team or not away_team:
        return []
    for bk in bookmakers:
        for m in bk.get("markets") or []:
            if (m.get("key") or "") != market_key:
                continue
            outcomes = m.get("outcomes") or []
            home_odds = away_odds = None
            for o in outcomes:
                price = o.get("price")
                if price is None or int(price) == 0:
                    continue
                if o.get("name") == home_team:
                    home_odds = int(price)
                elif o.get("name") == away_team:
                    away_odds = int(price)
            if home_odds is None or away_odds is None:
                continue
            out.append(BookQuote(
                book=bk.get("title") or bk.get("key") or "unknown",
                home_odds=home_odds,
                away_odds=away_odds,
            ))
    return out


@dataclass
class GameScore:
    sport_key: str
    game_id: str
    commence_time: str | None
    home_team: str
    away_team: str
    snapshot: dict[str, Any]   # EvSnapshot.to_dict()


def fetch_and_score(
    api_key: str,
    sport_key: str = "basketball_nba",
    *,
    timeout_sec: float = 12.0,
) -> list[GameScore]:
    """Fetch one sport's odds and score every market.

    Args:
        api_key: your Odds API key (get one at https://the-odds-api.com).
        sport_key: 'basketball_nba', 'americanfootball_nfl', 'baseball_mlb', etc.

    Returns:
        List of GameScore, sorted by best_side_edge_pct desc.

    Honesty: returns [] on API error. Never fabricates.
    """
    if not api_key:
        raise ValueError("api_key is required")
    url = (
        f"{ODDS_API_BASE}/sports/{sport_key}/odds"
        f"?apiKey={api_key}&regions=us&markets=h2h&oddsFormat=american"
    )
    try:
        req = Request(url, headers={"User-Agent": "p2w-math/1.0"})
        with urlopen(req, timeout=timeout_sec) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except (URLError, HTTPError, TimeoutError, json.JSONDecodeError):
        return []
    finally:
        api_key = ""  # local-scope clear

    out: list[GameScore] = []
    for game in payload:
        home = game.get("home_team")
        away = game.get("away_team")
        if not home or not away:
            continue
        quotes = quotes_from_oddsapi_game(game)
        if not quotes:
            continue
        snap = score_market(home, away, quotes)
        if snap is None:
            continue
        out.append(GameScore(
            sport_key=sport_key,
            game_id=str(game.get("id") or ""),
            commence_time=game.get("commence_time"),
            home_team=home,
            away_team=away,
            snapshot=snap.to_dict(),
        ))
    out.sort(key=lambda g: g.snapshot["best_side_edge_pct"], reverse=True)
    return out


def main() -> int:
    """CLI: `python -m p2w_math.line_shopper [sport_key]`. Reads API key from
    ODDS_API_KEY env var."""
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("sport_key", nargs="?", default="basketball_nba")
    ap.add_argument("--api-key-env", default="ODDS_API_KEY")
    args = ap.parse_args()
    api_key = os.environ.get(args.api_key_env)
    if not api_key:
        print(f"set {args.api_key_env} env var (get a key at https://the-odds-api.com)")
        return 2
    games = fetch_and_score(api_key, sport_key=args.sport_key)
    if not games:
        print(f"No games scored for {args.sport_key}.")
        return 0
    print(f"{'GAME':<48} {'BEST PICK':<28} {'BOOK':<14} {'PRICE':>7} {'EDGE':>7}")
    print("-" * 110)
    for g in games:
        s = g.snapshot
        edge_str = f"{s['best_side_edge_pct']:+.2f}%"
        price = s['best_side_american']
        price_str = f"+{price}" if price > 0 else str(price)
        matchup = f"{g.away_team} @ {g.home_team}"
        print(f"{matchup[:48]:<48} {s['best_side_team'][:28]:<28} "
              f"{s['best_side_book'][:14]:<14} {price_str:>7} {edge_str:>7}")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
