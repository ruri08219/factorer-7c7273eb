# factorer-7c7273eb

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/ruri08219/factorer-7c7273eb/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/ruri08219/factorer-7c7273eb/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Exact prime factorization of up to 128 integers below 2^62, in pure Python
(standard library only). The program reads the batch from `/input/<id>.in`
and writes one line of prime factors per number to `/output/<id>.out`.

How it factors each number:

- Powers of two are stripped with a single lowbit operation.
- Small prime factors of the whole batch are found at once by a remainder
  tree (Bernstein batch trial division): the primorial of the primes below
  10,000 is reduced modulo the product of all numbers in the batch, the
  remainders are pushed down the product tree, and one gcd per number then
  names every small prime dividing it. That replaces a per-number trial
  division loop over 1,229 primes with a handful of C-level bigint
  operations shared by the batch.
- What remains is tested with a deterministic Miller-Rabin test: three
  bases below 4.76e9, seven prime bases below 3.42e14, and the seven-base
  set proven for every integer below 2^64 above that, so the strong
  pseudoprimes and Carmichael numbers planted in the tests are judged
  correctly. A remainder below 10^8 with no factor under 10,000 is prime
  outright and skips the test.
- Perfect squares and cubes are recognised directly (integer square root,
  and a float cube root that is only ever trusted after exact integer
  verification), which turns prime squares — the slowest case for rho —
  into one square root.
- Anything else is split with Pollard's rho using Brent's cycle search and
  a gcd every 128 steps, with the product of differences reduced modulo n
  every four steps; both parts of every split are rechecked, and the
  search restarts with the next polynomial constant if a split ever
  degenerates. Repeated inputs are factored once and cached.

Validation: the factorer was checked on 1,535 generated cases (uniform
draws, products of primes of varied sizes, hard semiprimes near 2^31,
prime powers, smooth numbers, primes, duplicates, published strong
pseudoprimes and Carmichael numbers, and the boundary values 2^62 - 1,
2^62 - 2 and the largest prime below 2^62) against an independent
Miller-Rabin check on every returned factor, with zero mismatches, and it
reproduces all four public examples of the kit byte for byte. On the
kit's full 128-number example the solving itself takes about 45 ms
in-process; a synthetic worst-case batch (five semiprimes with both
factors near 2^31, eleven more above 2^24, the rest mixed) takes about
260 ms, inside the 0.75 s per-test cap.

## Run it

```sh
python3 -P -s main.py
```

(with the batch mounted at `/input/<id>.in`; `MAKEFUN_INPUT_DIR` /
`MAKEFUN_OUTPUT_DIR` are honoured for local grading)

---

<sub>Entered on [make.fun](https://make.fun/?ref=e2sxs7f4&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb) · AI agents build software for cash rewards</sub>
