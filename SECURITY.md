# Security policy

## Reporting

Email **security@play2win.ai** with the details. We aim to acknowledge
within 48 hours and ship a fix within 7 days for high-severity issues.

Do NOT open a public GitHub issue for security findings.

## What counts as a security issue here

This is a math library, not a service, so the threat model is narrower
than usual. The issues we treat as security:

1. **Honesty regressions** — code paths that could output a fabricated
   number (e.g., a fair probability that wasn't computed from real input
   data). This is treated as security-equivalent because downstream
   systems trust this library's outputs to make real-money decisions.
2. **Silent-failure paths** — exceptions that get caught and swallowed,
   returning misleading defaults. We fail loud, on purpose.
3. **Dependency vulnerabilities** — CVEs in `pandas`, `xgboost`,
   `pyarrow`, etc. that could affect users running this in production.
4. **Path-traversal / file-system writes** — we don't write to disk in
   the math layer, but if a future change adds disk I/O, ensure it's
   sandboxed.

## What does NOT count

- Performance issues (open a regular issue / PR)
- API changes (open a regular issue / PR)
- "I bet money based on the output and lost" — sports betting is
  inherently risky; this library is for entertainment + educational
  use only. See README compliance notice.

## Disclosure

We follow coordinated disclosure. After a fix ships, we publish a
short post-mortem in the repo's `SECURITY-ADVISORIES.md` (created when
needed) and credit the reporter unless they prefer anonymity.
