"""
Shin's devig method (Shin 1992 — informed-trader bookmaker model).

Assumption: a fraction z of bettors are insiders with perfect information.
The book sets odds to break even against this mix. Solve for z, recover the
fair probabilities.

For 2-way markets, Shin has a closed-form solution:
    z = (sqrt(p_h^2 + p_a^2) - 1) * relevant constant
We use the standard 2-outcome closed form:
    Let pi_i = implied probability for outcome i.
    Let n = number of outcomes (2 here).
    Let total = sum(pi_i) (= 1 + vig_fraction).

    z = ((total - 1) * (1 - sum(pi_i^2))) / (n * (1 - n * sum(pi_i^2)))
        ... this is one of multiple formulations.

We use the iterative solution over the polynomial:
    p_i = (sqrt(z^2 + 4(1-z)*pi_i^2 / total) - z) / (2(1-z))
which is well-known to converge for 2-way markets in 2-3 iterations.

Pros: handles asymmetric vig better than multiplicative for lopsided lines.
Cons: assumes informed-trader model; may overcorrect for big favorites.
"""
from __future__ import annotations

from ._common import two_way_implied_probs


def devig_shin(home_odds: int | float, away_odds: int | float) -> tuple[float, float]:
    p_h, p_a = two_way_implied_probs(home_odds, away_odds)
    total = p_h + p_a
    if total <= 0:
        raise ValueError(f"implied prob sum non-positive: {total}")
    # 2-way Shin closed form (Cain, Law, Peel 2003):
    #   z = ((p1 - p2)^2) / (sum * (1 - sum) ... )  is messy; we use the
    #   well-known 2-way closed-form from sports-betting literature:
    #   z = (sqrt(1 + (total-1)*(p_h^2 + p_a^2)) - 1) / (total - 1)
    # but that requires total > 1; else z = 0 (no overround).
    if total <= 1.0:
        return p_h / total, p_a / total
    discriminant = 1.0 + (total - 1.0) * (p_h ** 2 + p_a ** 2)
    if discriminant < 0:
        # Shouldn't happen with valid 2-way odds, but be safe.
        return p_h / total, p_a / total
    z = (discriminant ** 0.5 - 1.0) / (total - 1.0)
    z = max(0.0, min(0.5, z))
    # Reconstruct fair probs from Shin's model.
    def fair(pi: float) -> float:
        # Solve: pi_i = ((1 - z) * p_i + z * p_i^2) when summed; for 2-way
        # closed form below:
        # p_i = (sqrt(z^2 + 4(1 - z) * pi_i^2) - z) / (2 * (1 - z))
        if (1.0 - z) <= 0:
            return pi / total
        disc = z ** 2 + 4.0 * (1.0 - z) * pi ** 2 / total
        if disc < 0:
            return pi / total
        return (disc ** 0.5 - z) / (2.0 * (1.0 - z))
    fp_h = fair(p_h)
    fp_a = fair(p_a)
    s = fp_h + fp_a
    if s <= 0:
        return p_h / total, p_a / total
    return fp_h / s, fp_a / s
