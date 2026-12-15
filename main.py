import os
import sys
from math import gcd, isqrt, prod

B = 10000
B2 = B * B


def build_primes():
    s = bytearray(b"\x01") * (B // 2)
    for i in range(3, isqrt(B) + 1, 2):
        if s[i // 2]:
            step = i
            start = i * i // 2
            s[start::step] = b"\x00" * (((len(s) - 1 - start) // step) + 1)
    return [2] + [2 * i + 1 for i in range(1, B // 2) if s[i]]


PRIMES = build_primes()
BLOCKS = []
_cur = []
_bits = 0
for _p in PRIMES[1:]:
    _cur.append(_p)
    _bits += _p.bit_length()
    if _bits > 1400:
        BLOCKS.append(_cur)
        _cur = []
        _bits = 0
if _cur:
    BLOCKS.append(_cur)
BLOCKP = [prod(b) for b in BLOCKS]
_lvl = BLOCKP[:]
while len(_lvl) > 1:
    _nxt = [_lvl[i] * _lvl[i + 1] for i in range(0, len(_lvl) - 1, 2)]
    if len(_lvl) % 2:
        _nxt.append(_lvl[-1])
    _lvl = _nxt
PRIMORIAL = _lvl[0]


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    if n < 4759123141:
        bases = (2, 7, 61)
    elif n < 341550071728321:
        bases = (2, 3, 5, 7, 11, 13, 17)
    else:
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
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


def rho(n):
    _gcd = gcd
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        ys = y
        x = y
        while g == 1 and r <= 1 << 22:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                m = r - k
                if m > 128:
                    m = 128
                while m >= 4:
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    q %= n
                    m -= 4
                while m:
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                    m -= 1
                g = _gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = _gcd(x - ys, n)
        if g == 1 or g == n:
            c += 1
            continue
        return g


def cube_root(n):
    r = int(round(n ** (1.0 / 3.0)))
    if r < 2:
        return None
    while r * r * r > n:
        r -= 1
    while (r + 1) * (r + 1) * (r + 1) <= n:
        r += 1
    if r * r * r == n:
        return r
    return None


def factor_rest(m, out):
    stack = [m]
    while stack:
        n = stack.pop()
        if n == 1:
            continue
        if n < B2:
            out.append(n)
            continue
        r = isqrt(n)
        if r * r == n:
            stack.append(r)
            stack.append(r)
            continue
        if is_prime(n):
            out.append(n)
            continue
        r = cube_root(n)
        if r is not None:
            stack.extend((r, r, r))
            continue
        d = rho(n)
        stack.append(d)
        stack.append(n // d)


def batch_small_factors(ms):
    idx = [i for i, m in enumerate(ms) if m > 1]
    if not idx:
        return [1] * len(ms)
    vals = [ms[i] for i in idx]
    lvl = vals[:]
    tree = [lvl]
    while len(lvl) > 1:
        nxt = [lvl[i] * lvl[i + 1] for i in range(0, len(lvl) - 1, 2)]
        if len(lvl) % 2:
            nxt.append(lvl[-1])
        tree.append(nxt)
        lvl = nxt
    rems = [PRIMORIAL % lvl[0]]
    for depth in range(len(tree) - 1, 0, -1):
        parents = tree[depth]
        children = tree[depth - 1]
        new = [0] * len(children)
        for j in range(len(parents)):
            r = rems[j]
            new[2 * j] = r % children[2 * j]
            if 2 * j + 1 < len(children):
                new[2 * j + 1] = r % children[2 * j + 1]
        rems = new
    gs = [1] * len(ms)
    for pos, i in enumerate(idx):
        gs[i] = gcd(vals[pos], rems[pos])
    return gs


def factor_all(x, g):
    tz = (x & -x).bit_length() - 1
    m = x >> tz
    out = [2] * tz
    if g > 1:
        for block, bp in zip(BLOCKS, BLOCKP):
            if gcd(g, bp) == 1:
                continue
            for p in block:
                if g % p == 0:
                    while m % p == 0:
                        out.append(p)
                        m //= p
    if m > 1:
        factor_rest(m, out)
    out.sort()
    return out


def solve(xs):
    uniq = list(dict.fromkeys(xs))
    ms = []
    for x in uniq:
        tz = (x & -x).bit_length() - 1
        ms.append(x >> tz)
    gs = batch_small_factors(ms)
    cache = {}
    for x, g in zip(uniq, gs):
        cache[x] = " ".join(map(str, factor_all(x, g)))
    return [cache[x] for x in xs]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    data = None
    out_name = None
    try:
        names = [x for x in os.listdir(in_dir) if x.endswith(".in")]
    except OSError:
        names = []
    if names:
        names.sort()
        fname = names[0]
        with open(os.path.join(in_dir, fname), "rb") as f:
            data = f.read()
        out_name = fname[:-3] + ".out"
    else:
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    if not nums:
        return
    n = nums[0]
    xs = nums[1:1 + n]
    lines = solve(xs)
    text = "\n".join(lines) + ("\n" if lines else "")
    if out_name is not None:
        try:
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, out_name), "w") as f:
                f.write(text)
            return
        except OSError:
            pass
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
