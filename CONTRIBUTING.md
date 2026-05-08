# Contributing

We welcome PRs that:
- Add a new devig method (e.g., logarithmic, power-method with z!=1, etc.)
- Improve test coverage on edge cases (heavy favorites, 3-way markets, etc.)
- Fix bugs in existing math
- Improve documentation
- Add example notebooks

We will reject PRs that:
- Lower honesty guarantees (e.g., adding a "fallback" that fabricates fair
  probability when no books are quoted)
- Add silent failure paths (we fail loud, on purpose)
- Bundle proprietary data (no model weights, no historical odds without
  explicit license)
- Inline credentials in any form

## Process

1. Fork + branch
2. Run `pytest` (we expect green tests)
3. Add a test for whatever you changed
4. PR with a clear description of what + why

## Release cadence

This repo mirrors the math layer of the production Play 2 Win AI codebase.
Updates land here roughly weekly, batched. The internal codebase is the
source of truth; this repo is a curated subset.

## Security

If you find a security issue (silent fabrication path, math bug that could
cause wrong public claims, dependency vulnerability), please follow the
disclosure procedure in [SECURITY.md](SECURITY.md).
