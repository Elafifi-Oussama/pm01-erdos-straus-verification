"""Verify the Roihu records. Use --full for a fresh direct enumeration.

Python 3.9+ standard library. This program never runs the Slurm script.
"""
import csv
import hashlib
import io
import math
import sys
from array import array
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODULI = (1, 3, 5, 7, 9, 11, 13)
LIMIT = 2_000_000
SOURCE_SHA256 = "a3dafd0843ef9613a30c5b23e29aa126e702a56d5d15457746146b07bddc8750"
JOB_SHA256 = "9306a3ca4142828175771da75da48e4051518c8020a7431fbb4d9175f2ef4283"


def require(test, detail):
    if not test:
        raise ArithmeticError(detail)


def recorded():
    job = (HERE / "inputs/PM01-Roihu.sh.txt").read_bytes()
    src = (HERE / "inputs/audit.c").read_bytes()
    ref = (HERE / "inputs/local-run.txt").read_bytes()
    log = (HERE / "outputs/PM01-4310455.sanitized.out").read_bytes()
    err = (HERE / "outputs/PM01-4310455.err").read_bytes()
    raw = (HERE / "outputs/counts.csv").read_bytes()
    require(hashlib.sha256(job).hexdigest() == JOB_SHA256, "job digest")
    require(hashlib.sha256(src).hexdigest() == SOURCE_SHA256, "source digest")
    require(SOURCE_SHA256.encode() + b"  audit.c\n" in log, "logged source digest")
    require(b"#SBATCH --account=project_2020108\n" in job, "project in input")
    require(b"job 4310455, host [redacted], account project_2020108\n" in log,
            "job and project in output")
    require(not err, "error stream")
    require(job.split(b"<<'PM01_C_EOF'\n")[1].split(b"PM01_C_EOF\n")[0] == src,
            "embedded source")
    require(job.split(b"<<'PM01_REF_EOF'\n")[1].split(b"PM01_REF_EOF\n")[0] == ref,
            "embedded reference")
    require(ref == raw + b"PASS 680 finite witnesses and all local checks\n", "table")
    require(log.endswith(ref + b"2026-12-23T04:48:35Z\n"
                         b"PASS: local and batch outputs match exactly.\n"), "logged comparison")
    rows = list(csv.reader(io.StringIO(raw.decode("ascii"))))
    require(rows[0] == ["e", "max_n", "unit_inputs", "admissible", "failures",
                        "B_zero_failures", "exact_2_0", "composite_exact"], "table header")
    values = [tuple(map(int, row)) for row in rows[1:]]
    require([r[:2] for r in values] ==
            [(e, t) for e in MODULI for t in (LIMIT // 2, LIMIT)], "table keys")
    require(all(len(r) == 8 for r in values), "table width")
    sums = tuple(sum(r[j] for r in values if r[1] == LIMIT) for j in range(2, 8))
    require(sums == (11645290, 1889340, 43751, 29395, 19793, 9972), "totals")
    print("PASS  Source, job script, account, log, reference and all 14 CSV rows agree.")
    print("Totals at n <= 2000000 only:", *sums)
    return values


def prime_table(n):
    flags = bytearray(b"\x01") * (n + 1)
    flags[:2] = b"\x00\x00"
    for q in range(2, math.isqrt(n) + 1):
        if flags[q]:
            flags[q*q::q] = bytes(1 + (n - q*q)//q)
    return flags


def factors_table(n):
    small = array("I", [0]) * (n + 1)
    for q in range(2, math.isqrt(n) + 1):
        if not small[q]:
            for m in range(q*q, n+1, q):
                if not small[m]:
                    small[m] = q
    return small


def factor(n, small):
    result = []
    while n > 1:
        q = small[n] or n
        a = 0
        while n % q == 0:
            a += 1
            n //= q
        result.append((q, a))
    return result


def divisors_of_square(factors):
    divisors = [1]
    for q, a in factors:
        divisors = [d * power for power in (q**j for j in range(2*a + 1))
                    for d in divisors]
    return divisors


def count(e, n, p, divisors):
    residues = [d % e for d in divisors]
    return residues.count(-n % e), residues.count(-(p*n) % e)


def finite():
    prime = prime_table(4*52*1365)
    small = factors_table(52*1365)
    chosen = []
    for e in range(7, 1366, 2):
        for k in range(2, 53, 2):
            n = k*e - 1
            p = 4*n - e
            if p <= n or not prime[p]:
                continue
            fs = factor(n, small)
            if len(fs) > 4 or any(a > 1 for q, a in fs):
                continue
            a, b = count(e, n, p, divisors_of_square(fs))
            if (a, b) == (2, 0):
                chosen.append((e, k, n, p, a, b, len(fs)))
                break
        else:
            raise ArithmeticError(("missing witness", e))
    require(len(chosen) == 680 and sum(r[-1] > 1 for r in chosen) == 490,
            "finite witness counts")
    return chosen


def direct():
    prime = prime_table(4*LIMIT)
    small = factors_table(LIMIT)
    counters = {e: [0]*6 for e in MODULI}
    checks = {}
    for n in range(1, LIMIT + 1):
        divisors = None
        for e in MODULI:
            if math.gcd(e, n) != 1:
                continue
            t = counters[e]
            t[0] += 1
            p = 4*n - e
            if p < 5 or not prime[p] or n % p == 0:
                continue
            t[1] += 1
            if divisors is None:
                divisors = divisors_of_square(factor(n, small))
            a, b = count(e, n, p, divisors)
            t[2] += a > 2*b
            t[3] += a > 0 and b == 0
            t[4] += a == 2 and b == 0
            t[5] += a == 2 and b == 0 and n > 1 and not prime[n]
        if n == LIMIT//2 or n == LIMIT:
            for e in MODULI:
                checks[e, n] = tuple(counters[e])
    return [(e, n, *v) for (e, n), v in sorted(checks.items())]


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--full"]):
        raise SystemExit("usage: python recheck.py [--full]")
    rows = recorded()
    chosen = finite()
    with (HERE / "derived/finite.csv").open("r", encoding="ascii", newline="") as stream:
        csv_rows = csv.reader(stream)
        require(next(csv_rows) == ["e", "k", "n", "p", "A", "B", "omega"], "finite header")
        require(chosen == [tuple(map(int, r)) for r in csv_rows], "reconstructed list")
    print("PASS  Reconstructed 680 witnesses, including 490 with composite n.")
    if "--full" in sys.argv:
        require(direct() == rows, "direct enumeration versus Roihu")
        print("PASS  Independent divisor enumeration reproduced all 14 cumulative rows.")
