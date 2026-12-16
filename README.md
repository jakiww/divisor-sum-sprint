# Divisor Sum Sprint

Fastest-Python entry for the make.fun bounty: sigma(X) for up to 128
integers up to 2^62 - 1, least CPU time wins.

[![make.fun](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![rank](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/jakiww/divisor-sum-sprint/rank.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![reward](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/jakiww/divisor-sum-sprint/reward.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)

Bounty: https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3

## Approach

- One gcd against the primorial of the primes below 100 screens out
  every small factor at C speed; exponents are then divided out.
- Deterministic Miller-Rabin: the seven bases that decide every
  n < 2^64, with proven smaller first-prime base sets below their
  thresholds (2/7/61 under 4.76e9, and so on), so strong
  pseudoprimes and Carmichael numbers are still caught exactly.
- Perfect squares are split by integer square root before rho runs.
- Pollard rho with Brent's cycle search, batched gcd (256 steps),
  the inner loop unrolled by four so the product is reduced once
  per group with no counter branch; constants c = 1, 2, ... on
  failure. Measured ~5% faster than the counted version on a
  128-number mix of near-2^62 primes, balanced semiprimes, smooth
  composites and prime powers (0.585s vs 0.629s median, local).
- Results cached across duplicate inputs; input parsed in one split,
  output written in one join.
