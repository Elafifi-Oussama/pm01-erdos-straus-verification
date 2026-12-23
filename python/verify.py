"""Reproduce the finite and arithmetic checks with Python 3.9+.

Run python verify.py to print the checks. Add --csv to regenerate witnesses.csv
beside this script. Only integer and rational arithmetic is used. The analytic
sieve estimates and the limiting arguments are inputs from the paper.
"""
import csv
import sys
from fractions import Fraction as F
from itertools import combinations, product
from math import factorial, isqrt, prod
from pathlib import Path


def check(condition, message):
    if not condition:
        raise ArithmeticError(message)


def prime(n):
    if n < 2 or n % 2 == 0:
        return n == 2
    return all(n % d for d in range(3, isqrt(n) + 1, 2))


def witness(e):
    for k in range(2, 647, 2):
        n = k * e - 1
        p = 4 * n - e
        if prime(n) and prime(p):
            divisors = (1, n, n * n)
            a = sum((d + n) % e == 0 for d in divisors)
            b = sum((d + p * n) % e == 0 for d in divisors)
            row = e, k, n, p, a, b
            check(p > n and n % 2 == 1 and (n + 1) % e == 0, row)
            check((a, b) == (2, 0), row)
            return row
    raise ArithmeticError(f"No witness for e={e}")


def complement(alpha):
    return tuple(2 - x for x in alpha)


def pattern_counts(k):
    """Return the constant and u coefficients of F_k."""
    vectors = {a for a in product(range(3), repeat=k) if len(set(a)) > 1}
    mixed = {a for a in vectors if 1 in a}
    even = vectors - mixed
    M, H = len(mixed), len(even)
    check((M, H) == (3**k - 2**k - 1, 2**k - 2), k)
    for a in vectors:
        check(complement(a) in vectors and complement(a) != a, a)
        step = 1 if a in mixed else 2
        check(any(abs(x - a[-1]) == step for x in a[:-1]), a)

    # At target 1, discard the two families using only adjacent exponents.
    # As n^2 = 1 modulo e, complementation inverts the divisor residue.
    discard = {a for a in vectors if max(a) - min(a) == 1}
    check(discard <= mixed and len(discard) == 2 * H, k)
    for a in discard:
        check(complement(a) in discard, a)
        binary = complement(a) if 2 in a else a
        check(set(binary) == {0, 1}, a)
        square = tuple(2 * x for x in binary)
        check(square in even, (a, square))
        # After eliminating q_k, the new monomial is the old one raised
        # to +2 or -2. Both signs from (-1)^a_k disappear on squaring.
        power = -2 if 2 in a else 2
        check(square[-1] % 2 == 0 and all(
            y - square[-1] == power * (x - a[-1]) for x, y in zip(a, square)
        ), (a, square))

    # Keep one representative per remaining complementary pair at 1.
    # The target -4 retains all M mixed and H even tests. The total
    # even contribution is (H/2 + delta*H) * 2^r = (H/2) * u.
    mixed_pairs = sum(a < complement(a) for a in mixed - discard)
    even_pairs = sum(a < complement(a) for a in even)
    check(2 * mixed_pairs == M - 2 * H and 2 * even_pairs == H, k)
    print(f"k={k}, discarded {len(discard)} vectors in {H} pairs at target 1")
    return M + mixed_pairs, even_pairs


def vertex_bound(k):
    floor = F(1, 5)
    volume = (1 - k * floor) ** (k - 1) / (factorial(k - 1) * factorial(k))
    values = []
    for j in range(k):
        t = [floor] * j + [(1 - j * floor) / (k - j)] * (k - j)
        values.append(1 / (prod(t) * t[-1]))
    return volume * sum(values) / k


def totient_rows():
    # For delta = 0 the odd primes give valid lower bounds, while delta = 1
    # permits only primes congruent to 1 modulo 4.
    odd = [p for p in range(3, 30, 2) if prime(p)]
    restricted = [p for p in odd if p % 4 == 1]
    for primes, r, cutoff, bound in [(odd, 4, 17, 768), (restricted, 3, 29, 1344)]:
        # Repeated prime, largest prime >= cutoff, or smaller squarefree support.
        check(primes[0] * prod(p - 1 for p in primes[:r]) >= bound, r)
        check(prod(p - 1 for p in primes[:r - 1]) * (cutoff - 1) == bound, r)
        for support in combinations([p for p in primes if p < cutoff], r):
            check(prod(support) <= 1365 or prod(p - 1 for p in support) >= bound,
                  support)
    check(prod(F(p - 1, p) for p in odd[:3]) > F('0.45'), odd)
    check(prod(F(p - 1, p) for p in restricted[:2]) > F('0.738'), restricted)
    check(prod(p - 1 for p in odd[:5]) == 5760, odd)
    check(prod(p - 1 for p in restricted[:4]) == 21504, restricted)
    # Use the largest r in bounded rows. In the two infinite tails the
    # denominator at least doubles per step and the numerator grows less.
    return [
        (0, 3, F('0.45') * 1365, '2.120'),
        (0, 4, 768, '2.659'),
        (0, 5, 5760, '0.612'),
        (1, 2, F('0.738') * 1365, '1.660'),
        (1, 3, 1344, '2.071'),
        (1, 4, 21504, '0.233'),
    ]


def constants():
    coefficients = [(4, 1), (21, 3), (82, 7)]
    exact = [F(759, 320), F(16457, 16200), F(25712263, 497664000)]
    rounded = ['2.372', '1.016', '0.052']
    base = slope = 0
    for k in range(2, 5):
        a, b = pattern_counts(k)
        check((a, b) == coefficients[k - 2], (k, a, b))
        bound = vertex_bound(k)
        upper = rounded[k - 2]
        check(bound == exact[k - 2] < F(upper), (k, bound, upper))
        term = "u" if b == 1 else f"{b}u"
        print(f"F{k} = {a} + {term}, J{k} <= {bound} < {upper}")
        base += 16 * F(upper) * a
        slope += 16 * F(upper) * b
    check((base, slope) == (F('561.408'), F('92.544')), (base, slope))
    print(f"Rounded numerator = {base} + ({slope})u")

    losses = []
    for delta, r, phi, limit in totient_rows():
        loss = (base + slope * (1 + 2 * delta) * 2**r) / phi
        check(loss <= F(limit) <= F('2.659'), (delta, r, loss, limit))
        print(f"delta={delta}, r={r}, row bound {loss} <= {limit}")
        losses.append(loss)
    peak = max(losses)
    factors = (3, 5, 7, 17)
    check(prod(factors) == 1785 and all(prime(p) for p in factors), factors)
    phi = prod(p - 1 for p in factors)
    delta = int(all(p % 4 == 1 for p in factors))
    u = (1 + 2 * delta) * 2**len(factors)
    check((phi, u) == (768, 16), (phi, u))
    check((base + slope * u) / phi == peak == F('2.659'), peak)
    print(f"e=1785, phi={phi}, u={u}, R_e = {peak} = 2.659")

    # 8 log(3/2) = 16 atanh(1/5), whose series has positive terms.
    lower = 16 * sum(F(1, j * 5**j) for j in (1, 3, 5))
    margin = lower - peak - F('0.58')
    check(lower == F(152048, 46875) and margin == F(1759, 375000) > 0, margin)
    print(f"8 log(3/2) > {lower}")
    print(f"8 log(3/2) - 2.659 > 0.58 + {margin} > 0.58")


if __name__ == '__main__':
    if sys.argv[1:] not in ([], ['--csv']):
        raise SystemExit("usage: python verify.py [--csv]")
    rows = [witness(e) for e in range(7, 1366, 2)]
    check(len(rows) == 680, len(rows))
    max_k = max(rows, key=lambda row: row[1])
    max_p = max(rows, key=lambda row: row[3])
    check(max_k[:2] == (59, 646), max_k)
    check((max_p[0], max_p[3]) == (1327, 2514661), max_p)
    print(f"{len(rows)} witnesses (e, k, n, p, A, B)")
    print("Maximum k", max_k)
    print("Maximum p", max_p)
    constants()
    if '--csv' in sys.argv:
        with Path(__file__).with_name('witnesses.csv').open(
                'w', encoding='ascii', newline='') as stream:
            writer = csv.writer(stream, lineterminator='\n')
            writer.writerow(('e', 'k', 'n', 'p', 'A', 'B'))
            writer.writerows(rows)
