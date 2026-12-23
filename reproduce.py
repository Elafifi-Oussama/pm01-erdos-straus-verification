"""Verify the accompanying PM01 data with the standard library, Python >= 3.9."""
from pathlib import Path
import ast
import csv
import hashlib
from collections import Counter
import math
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def check(ok, where):
    if not ok:
        raise ValueError(where)


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def rows(path):
    with (ROOT / path).open(encoding="ascii", newline="") as stream:
        return list(csv.DictReader(stream))


def compare_tables():
    prime = rows("python/witnesses.csv")
    lean = rows("lean/lean-witnesses.csv")
    c = rows("roihu/derived/finite.csv")
    src = read("lean/PM01Finite.lean")
    # Read the literal data in the 20 Lean blocks without running Lean.
    parts = re.findall(r"^def block(\d+) : List Row := \[(.*?)\]\s*$", src, re.M | re.S)
    check([int(i) for i, _ in parts] == list(range(0, 680, 34)), "Lean blocks")
    order = src.split("def cert : List Row :=")[1].split("theorem numberOfRows")[0]
    check(re.findall(r"block(\d+)", order) == [i for i, _ in parts], "block order")
    embedded = [v for _, s in parts for v in ast.literal_eval("[" + s + "]")]
    check(len(embedded) == len(prime) == len(lean) == len(c) == 680, "row counts")
    hist = Counter()
    keys = "e k n p A B".split()
    same = 0
    for i, (a, b, d) in enumerate(zip(prime, lean, c)):
        e = 7 + 2*i
        n, p, _, fs = embedded[i]
        factors = [q for q, _ in fs]
        check(math.prod(factors) == n and len(factors) == len(set(factors)), e)
        check(list(map(int, b["prime_factors"].split("*"))) == factors, e)
        check([int(b[x]) for x in keys] == [e, (n+1)//e, n, p, 2, 0], e)
        check(all(b[x] == d[x] for x in keys) and int(d["omega"]) == len(fs), e)
        check(int(a["e"]) == e and a["A"] == "2" and a["B"] == "0", e)
        identical = all(a[x] == b[x] for x in keys)
        check(identical == (len(fs) == 1), e)
        same += identical
        hist[len(fs)] += 1
    check(same == 190 and hist == {1: 190, 2: 321, 3: 153, 4: 16}, "witness types")
    print("PASS  All 680 Lean witnesses match the reconstructed Roihu search.")
    print("PASS  Section 2 uses 190 of those rows and 490 alternative prime witnesses.")


def run_paper():
    with tempfile.TemporaryDirectory() as name:
        for script, log, args in [("verify", "verify.txt", ["--csv"]),
                                  ("check_orders", "check_orders.txt", [])]:
            src = ROOT / "python" / (script + ".py")
            tmp = Path(name) / src.name
            shutil.copyfile(src, tmp)
            out = subprocess.run([sys.executable, "-I", str(tmp), *args], cwd=name,
                                 capture_output=True, check=True, text=True)
            check(out.stdout == read("python/" + log), log)
            if script == "verify":
                check((tmp.parent / "witnesses.csv").read_bytes() ==
                      (src.parent / "witnesses.csv").read_bytes(), "prime witness CSV")
            else:
                counts = rows("roihu/outputs/counts.csv")
                for e in (7, 9):
                    line, = [r for r in counts if r["e"] == str(e) and r["max_n"] == "1000000"]
                    prefix = "e={}  admissible={}  failures={}  ".format(
                        e, line["admissible"], line["failures"])
                    check(prefix in out.stdout, prefix)
            print("PASS  " + tmp.name + " reproduced its archived results.")


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--full"]):
        raise SystemExit("usage: python reproduce.py [--full]")
    for item in read("SHA256SUMS").splitlines():
        expected, file = item.split("  ", 1)
        check(hashlib.sha256((ROOT / file).read_bytes()).hexdigest() == expected, file)
    print("PASS  All archived file digests agree.")
    compare_tables()
    run_paper()
    audit = subprocess.run([sys.executable, "-I", "recheck.py", *sys.argv[1:]],
                           cwd=ROOT / "roihu", capture_output=True, check=True, text=True)
    print(audit.stdout.strip())
    if "--full" in sys.argv:
        check(audit.stdout == read("roihu/derived/recheck.txt"), "full Roihu comparison")
    print("Python checks complete. See lean/README.md to run the formal certificate in Lean.")
