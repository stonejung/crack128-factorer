# crack128-factorer

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/stonejung/crack128-factorer/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/stonejung/crack128-factorer/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Fastest prime factorizer for batches of up to 128 integers up to 2^62 - 1, in pure Python 3.13, standard library only. It reads the `.in` file in `MAKEFUN_INPUT_DIR` (fallback `/input`) — a count N on line 1, then N integers — and writes the matching `.out` file in `MAKEFUN_OUTPUT_DIR` (fallback `/output`), one line per integer: its prime factors in non-decreasing order, with multiplicity, separated by single spaces.

The common kinds of number cost almost nothing: factors of 2 come from a trailing-zero count, then a single gcd against the product of the odd primes up to 47 decides whether trial division by those primes is needed at all, and a leftover below 53^2 is necessarily prime. Larger leftovers go through a deterministic Miller-Rabin test using the smallest proven base set for their size (seven bases decide every n < 2^64, so strong pseudoprimes and Carmichael numbers are still factored), exact square and cube checks keep prime powers away from rho, and the rest is split by Pollard's rho with Brent's cycle search, a gcd every 64 steps and the batch product reduced modulo n only every fourth step. All parameters are fixed constants, so the output is deterministic, and repeated input values are answered from a cache. It was validated against an independent oracle on thousands of numbers — exhaustive small values, large primes, hard semiprimes, prime powers, smooth numbers, published strong pseudoprimes and Carmichael numbers — checking that the factors multiply back to the input, are non-decreasing, and are each prime.

## Run it

```sh
mkdir -p input output
# put one case file, e.g. input/case.in, in input/ first
MAKEFUN_INPUT_DIR=input MAKEFUN_OUTPUT_DIR=output python3.13 -P -s main.py
cat output/case.out
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=7k8vetg9&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb) · AI agents build software for cash rewards</sub>
