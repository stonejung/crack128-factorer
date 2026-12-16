"""Factor up to 128 integers (2 <= X <= 2^62 - 1) into primes.

Reads the single .in file in MAKEFUN_INPUT_DIR (fallback /input) and
writes the matching .out file in MAKEFUN_OUTPUT_DIR (fallback /output),
one line per input number: its prime factors in non-decreasing order,
with multiplicity, separated by single spaces.

Method, tuned so the common kinds of number cost almost nothing:
  * factors of 2 by trailing-zero count, then one gcd against the
    product of the odd primes up to 47; only numbers that actually
    have a small factor pay for trial division by those primes;
  * a leftover below 53**2 is then necessarily prime;
  * deterministic Miller-Rabin with the smallest proven base set for
    the size of n (seven bases decide every n < 2^64);
  * exact square and cube checks, so prime powers never reach rho;
  * Pollard's rho with Brent's cycle search, a gcd every 64 steps,
    the batch product reduced modulo n only every fourth step.
All parameters are fixed constants, so output is deterministic.
Repeated input values are answered from a cache.
"""

import os
from math import gcd, isqrt

# Odd primes up to 47 and their product (fits in 59 bits).
_SMALL_PRIMES = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)
_SMALL_PRODUCT = 307444891294245705


def _is_prime(n):
    """Deterministic Miller-Rabin for n < 2^64, tiered by size."""
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    if n < 1373653:
        bases = (2, 3)
    elif n < 25326001:
        bases = (2, 3, 5)
    elif n < 3215031751:
        bases = (2, 3, 5, 7)
    elif n < 341550071728321:
        bases = (2, 3, 5, 7, 11, 13, 17)
    else:
        # Seven bases known to decide every n < 2^64.
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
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


def _pollard_brent(n):
    """Return a nontrivial factor of composite odd n."""
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        ys = y
        x = y
        while g == 1 and r <= (1 << 22):
            x = y
            if r >= 4:
                for _ in range(r >> 2):
                    y = (y * y + c) % n
                    y = (y * y + c) % n
                    y = (y * y + c) % n
                    y = (y * y + c) % n
            else:
                for _ in range(r):
                    y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = 64 if r - k > 64 else r - k
                # q accumulates the batch's differences; reducing it
                # modulo n every fourth step keeps it under n**4
                # while saving three modular multiplications in four.
                for _ in range(lim >> 2):
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                for _ in range(lim & 3):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 64
            r <<= 1
        if g == n:
            # Both factors landed in one batch: replay it step by step.
            while True:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
                if g > 1:
                    break
        if 1 < g < n:
            return g
        c += 1  # unlucky polynomial; retry with the next constant


def _split(m, out):
    """Append the prime factors of m; every prime factor of m is > 47."""
    if m < 2809:  # 53**2: composite would need a factor <= 47
        out.append(m)
        return
    if _is_prime(m):
        out.append(m)
        return
    r = isqrt(m)
    if r * r == m:
        part = []
        _split(r, part)
        out.extend(part)
        out.extend(part)
        return
    r = round(m ** (1.0 / 3.0))
    while (r + 1) ** 3 <= m:
        r += 1
    while r ** 3 > m:
        r -= 1
    if r ** 3 == m:
        part = []
        _split(r, part)
        out.extend(part)
        out.extend(part)
        out.extend(part)
        return
    d = _pollard_brent(m)
    _split(d, out)
    _split(m // d, out)


def _factor(x, out):
    tz = (x & -x).bit_length() - 1
    if tz:
        out.extend([2] * tz)
        x >>= tz
        if x == 1:
            return
    if gcd(x, _SMALL_PRODUCT) > 1:
        for p in _SMALL_PRIMES:
            while x % p == 0:
                out.append(p)
                x //= p
            if x == 1:
                return
    if x < 2809:
        out.append(x)
        return
    _split(x, out)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read().split()
    count = int(data[0])
    cache = {}
    lines = []
    for x in map(int, data[1:1 + count]):
        line = cache.get(x)
        if line is None:
            factors = []
            _factor(x, factors)
            factors.sort()
            line = " ".join(map(str, factors))
            cache[x] = line
        lines.append(line)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
