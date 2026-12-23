"""Check the criteria at e = 7 and 9 by enumerating divisors of n squared.

Run python check_orders.py with Python 3.8+. No input files or dependencies.
This finite regression test does not establish the general classification.
"""
from math import isqrt

LIMIT = 1_000_000


def prime_table(limit):
    flags = bytearray([1]) * (limit + 1)
    flags[:2] = bytes(2)
    for q in range(2, isqrt(limit) + 1):
        if flags[q]:
            flags[q*q::q] = bytes(1 + (limit - q*q) // q)
    return flags


def factor(n):
    factors = []
    q = 2
    while q*q <= n:
        if n % q == 0:
            a = 0
            while n % q == 0:
                n //= q
                a += 1
            factors.append((q, a))
        q = 3 if q == 2 else q + 2
    if n > 1:
        factors.append((n, 1))
    return factors


def counts(e, n, p, factors):
    divisors = [1]
    for q, a in factors:
        divisors = [d * power for power in (q**j for j in range(2*a + 1))
                    for d in divisors]
    return (sum((d + n) % e == 0 for d in divisors),
            sum((d + p*n) % e == 0 for d in divisors))


def criterion(e, n, factors):
    g = 3 if e == 7 else 2
    ell = next(j for j in range(6) if pow(g, j, e) == (-4*n) % e)
    weights = {1: 1, 2: 1, 3: 1, 6: 1}
    S = H = R = 1
    for q, a in factors:
        order = next(j for j in weights if pow(q, j, e) == 1)
        weights[order] *= 2*a + 1
        if order == 3:
            S *= (1, 0, -1)[a % 3]
        if order == 6:
            H *= (1, -2, 1)[a % 3]
            R *= (1, 0, -1)[a % 3]
    U, V, W, X = (weights[j] for j in (1, 2, 3, 6))

    # Signed formula, including non-failures. D = 6(2B-A)/U.
    if ell == 0:
        D = (V*X - 3)*W - 6*S*H + 2*V*S*R
    elif ell in (1, 5):
        D = (V*X - 1)*W + 4*S*H - 4*V*S*R
    elif ell in (2, 4):
        D = (V*X - 3)*W - 4*V*S*R
    else:
        D = V*W*X - W - 2*S*H + 2*V*S*R  # 6 N_3

    # Independent failure conditions and the predicted positive gap A-2B.
    case, gap = 0, 0
    if ell == 0 and V == 1 and X == 3 and S == -1:
        case, gap = 1, 2*U
    elif ell in (1, 5) and W == X == 1 and V > 1:
        case, gap = 2, U*(V - 1)//2
    elif ell in (2, 4) and X == S == 1 and (W == 1 or V == 3):
        case, gap = 3, U*(V + 1)//2 if W == 1 else 2*U
    return case, gap, U*D


if __name__ == '__main__':
    prime = prime_table(4*LIMIT)
    print(f"1 <= n <= {LIMIT} | direct counts, signed formula and positive gaps")
    for e in (7, 9):
        totals = [0]*4
        for n in range(1, LIMIT + 1):
            p = 4*n - e
            if p < 5 or not prime[p] or n % p == 0:
                continue
            factors = factor(n)
            A, B = counts(e, n, p, factors)
            case, gap, signed = criterion(e, n, factors)
            if ((A > 2*B) != bool(case) or gap != max(A - 2*B, 0)
                    or signed != 6*(2*B - A)):
                raise ArithmeticError((e, n, p, A, B, case, gap, signed))
            totals[case] += 1
        print(f"e={e}  admissible={sum(totals)}  failures={sum(totals[1:])}"
              f"  I={totals[1]}  II={totals[2]}  III={totals[3]}  PASS")
