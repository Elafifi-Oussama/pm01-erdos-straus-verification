# PM01 finite divisor counts on Roihu

CSC – IT Center for Science, Finland, provided Roihu CPU resources under project **2020108**. Slurm job **4310455** used one CPU and GCC 15.2.0 with C11 and optimization level 2. Its output records 23 December 2026, 04:48:30–04:48:35 UTC. The program completed its checks and matched the reference output byte for byte.

The job checked finite arithmetic. The Lean checks ran separately. The analytic sieve estimates in the manuscript require a mathematical proof.

## Reproduce the result

Run these commands from this directory with Python 3.9 or later and its standard library. The saved check used CPython 3.12.13. The second command additionally enumerates the divisors of each admissible input and checks every entry in the two cumulative tables.

```sh
python recheck.py
python recheck.py --full
```

To repeat the original C computation on Linux with GCC, use a fresh working copy and run

```sh
gcc -std=c11 -O2 -Wall -Wextra inputs/audit.c -o audit
./audit > observed.txt
diff -u inputs/local-run.txt observed.txt
```

The expected diff is empty. The standalone C program takes all bounds and moduli from the source. It reads no data files. No cluster account is needed. The archived batch script identifies the original allocation and is included for provenance only.

## Inputs, outputs and provenance

- `inputs/PM01-Roihu.sh.txt` preserves the exact submitted script bytes with a .txt suffix added. It embeds both `inputs/audit.c` and `inputs/local-run.txt`. The latter came from a local WebAssembly build of the same C program. The program computes its results before the batch script compares them with this reference.
- `outputs/PM01-4310455.sanitized.out` preserves the original standard output except for the compute hostname and the directory preceding the source filename. The source digest and every numerical row are unchanged. `outputs/PM01-4310455.err` is the original empty error stream. `outputs/counts.csv` contains the exact header and 14 data lines extracted from the run.
- The archived SHA-256 digests of the submitted script, source, original standard output and error stream were checked before redaction. The digest of the C source printed by the job is `a3dafd0843ef9613a30c5b23e29aa126e702a56d5d15457746146b07bddc8750`.
- `recheck.py` and the files in `derived/` were created separately for reproducibility. The saved text records the full Python check. The C program counts divisors across multiples and compares them with residue histograms. Python constructs divisors directly from prime factors for each admissible pair.

## Reading the counts

Each row covers 1 ≤ n ≤ max_n for a fixed e. The checkpoints at one and two million are cumulative. Only the rows ending at two million enter the totals below. The moduli are 1, 3, 5, 7, 9, 11 and 13. The checks at 11 and 13 provide extra finite data beyond the manuscript's classification at 7 and 9.

Set p = 4n − e. Among positive divisors of n², A counts residues −n modulo e and B counts residues −pn modulo e. The last four columns use admissible pairs only.

| Field | Meaning | Total |
|---|---|---:|
| unit_inputs | Pairs (e, n) with gcd(e, n) = 1 | 11,645,290 |
| admissible | p ≥ 5 prime and p does not divide n | 1,889,340 |
| failures | Strict inequalities A > 2B | 43,751 |
| B_zero_failures | A > 0 and B = 0 | 29,395 |
| exact_2_0 | A = 2 and B = 0 | 19,793 |
| composite_exact | A = 2 and B = 0 with composite n | 9,972 |

At one million, the e = 7 and e = 9 rows give 141,502 and 141,642 admissible pairs, respectively. Their 4,131 and 4,610 strict inequalities agree with the manuscript's separate check.

## The additional finite search

The C job also searched every odd e from 7 to 1365 for the first even k from 2 through 52 giving n = ke − 1 squarefree with at most four distinct prime factors, p > n prime and (A, B) = (2, 0). It checked that all 680 searches succeeded, with 490 composite n. The job logged a summary only. The table `derived/finite.csv` reconstructs those witnesses in Python. Its omega column counts distinct prime factors of n. Section 2 of the manuscript uses its own prime-only search up to k = 646, so the two witness tables can differ.
