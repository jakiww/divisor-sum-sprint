import os
from math import gcd, isqrt

# Primes below 100 and their product, for one-gcd small-factor screening.
SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59,
         61, 67, 71, 73, 79, 83, 89, 97)
PRIMORIAL = 1
for _p in SMALL:
    PRIMORIAL *= _p

# Deterministic Miller-Rabin bases for every n < 2^64.
BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    """Exact primality for n < 2^64 (n odd, no factor below 100)."""
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    # Smaller n need fewer bases: each threshold below is a proven
    # deterministic bound for its first-prime base set, and the full
    # seven-base set still decides everything up to 2^64.
    bases = BASES
    if n < 341550071728321:
        bases = (2, 3, 5, 7, 11, 13, 17)
    if n < 2152302898747:
        bases = (2, 3, 5, 7, 11)
    if n < 4759123141:
        bases = (2, 7, 61)
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def brent(n):
    """One nontrivial factor of composite n, Pollard rho with Brent's
    cycle search and batched gcd.  Tries x^2 + c for c = 1, 2, ... so a
    cycle that closes without a factor just moves to the next constant."""
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        m = 256
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                step = r - k
                if step > m:
                    step = m
                # Unrolled by four: the product is reduced once per
                # group instead of every step, with no counter branch
                # in the hot loop (measured ~5% on semiprime mixes).
                left = step
                while left >= 4:
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                    left -= 4
                for _ in range(left):
                    y = (y * y + c) % n
                    q *= x - y
                q %= n
                g = gcd(q % n, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def factor_into(n, out):
    """Add the prime factorisation of n (> 1, no factor below 100 unless
    n itself is small) into dict out: prime -> exponent."""
    stack = [n]
    while stack:
        n = stack.pop()
        if n == 1:
            continue
        if is_prime(n):
            out[n] = out.get(n, 0) + 1
            continue
        r = isqrt(n)
        if r * r == n:
            # Perfect square: factor the root once, double exponents.
            sub = {}
            factor_into(r, sub)
            for p, e in sub.items():
                out[p] = out.get(p, 0) + 2 * e
            continue
        d = brent(n)
        stack.append(d)
        stack.append(n // d)


def sigma(x):
    """Sum of all positive divisors of x."""
    if x == 1:
        return 1
    fac = {}
    g = gcd(x, PRIMORIAL)
    if g > 1:
        for p in SMALL:
            if g % p == 0:
                e = 0
                while x % p == 0:
                    x //= p
                    e += 1
                fac[p] = e
                if x == 1:
                    break
    if x > 1:
        factor_into(x, fac)
    total = 1
    for p, e in fac.items():
        total *= (pow(p, e + 1) - 1) // (p - 1)
    return total


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read().split()
    nums = [int(tok) for tok in data[1:1 + int(data[0])]]
    cache = {}
    lines = []
    for x in nums:
        ans = cache.get(x)
        if ans is None:
            ans = sigma(x)
            cache[x] = ans
        lines.append(str(ans))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name.rsplit(".", 1)[0] + ".out"),
              "w") as fh:
        fh.write("\n".join(lines) + "\n")


main()
