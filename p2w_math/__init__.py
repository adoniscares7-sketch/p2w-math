"""p2w-math — open-source sports-betting math from Play 2 Win AI.

Public API:
    devig:        4-method waterfall (Pinnacle / Circa / multiplicative / Shin)
    kelly:        American-odds-aware Kelly with hard caps
    scorer:       expected-value scorer (devig + best-book search + edge calc)
    line_shopper: real-time line-shopping engine (polls Odds API)

See README.md for the design philosophy + honesty guarantees.
"""
from . import devig, kelly, scorer
from .scorer import BookQuote, EvSnapshot, score_market

__version__ = "1.0.0"
__all__ = [
    "devig", "kelly", "scorer", "BookQuote", "EvSnapshot", "score_market",
]
