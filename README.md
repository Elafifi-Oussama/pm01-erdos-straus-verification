# A local divisor inequality for the Erdős–Straus equation

**Verification data and code · PM01 · Release 1.0.0**

Oussama Elafifi · [ORCID](https://orcid.org/0000-0002-8104-0148) · 23 December 2026

This package accompanies the preprint on a fixed-denominator divisor inequality. It includes the finite witnesses, arithmetic checks, a Lean certificate, the inputs and outputs of a separate computation on CSC's Roihu cluster, and instructions to reproduce them without a cluster account. The analytic sieve estimates in Sections 4–8 require the mathematical arguments in the paper.

| Record | Zenodo identifier |
|---|---|
| Verification data and code | [10.5281/zenodo.25554226](https://doi.org/10.5281/zenodo.25554226) |
| Preprint | [10.5281/zenodo.25554294](https://doi.org/10.5281/zenodo.25554294) |

The identifiers were reserved before deposit. Each link resolves after its record is published.

## Start here

Use Python 3.9 or later with the standard library from the top of an extracted copy. The first command checks the manifest, compares all three witness tables, regenerates the Section 2 CSV in a temporary directory, runs the checks at 7 and 9, and verifies the archived C inputs and outputs. The second command adds independent enumeration at all seven moduli through two million.

```sh
python reproduce.py
python reproduce.py --full
```

The Python checks read the data embedded in the Lean source. To check the formal proof itself use Lean 4.37.1 in the `lean` directory. The C program can also be compiled directly. See the [Lean instructions](lean/README.md) and [Roihu instructions](roihu/README.md).

## What the files establish

| Paper | Input | Recorded result |
|---|---|---|
| Section 2 | [Prime search](python/verify.py) with even k from 2 to 646 | [680 prime witnesses](python/witnesses.csv), one per odd modulus from 7 to 1365 |
| Sections 5, 7 and 8 | Same program, using exact fractions | [Pattern counts, vertex bounds and arithmetic margin](python/verify.txt) |
| Section 9 | [Direct divisor enumeration and order formulas](python/check_orders.py) through n = 1,000,000 | [283,144 agreements](python/check_orders.txt) across e = 7 and 9 |
| Statement (3), finite range | [Lean source with embedded certificate](lean/PM01Finite.lean) | [Kernel check and axiom report](lean/output.txt), [witness export](lean/lean-witnesses.csv) |
| Auxiliary checks on Roihu | [Submitted script](roihu/inputs/PM01-Roihu.sh.txt), [C11 source](roihu/inputs/audit.c), [comparison input](roihu/inputs/local-run.txt) | [Sanitized stdout](roihu/outputs/PM01-4310455.sanitized.out), [empty stderr](roihu/outputs/PM01-4310455.err), [14 cumulative rows](roihu/outputs/counts.csv) |

### Why the tables differ

For each odd e from 7 to 1365, the paper takes the first even k making both n = ke − 1 and p = 4n − e prime. Lean permits n to be a product of up to four distinct primes. The reconstructed C search agrees with all Lean rows. Of these, 190 also appear in the prime-only list and 490 have composite n. For instance, e = 13 gives (n,p) = (233,919) in Section 2 and (155,607) in the other two lists. Both yield (A,B) = (2,0).

The Roihu output gives cumulative counts at one and two million. For the latter endpoint it covers 1,889,340 admissible pairs over e = 1, 3, 5, 7, 9, 11 and 13. The checks at 11 and 13 are exploratory. Theorem 5 concerns 7 and 9 only. The [reconstructed finite table](roihu/derived/finite.csv) and [direct Python check](roihu/derived/recheck.txt) are derived files. They are separate from the archived batch output.

### Provenance and limits

The author acknowledges CSC – IT Center for Science, Finland, for computational resources on Roihu under project 2020108, Slurm job 4310455. Lean ran separately on a local Windows installation. The public batch output omits the compute hostname and temporary directory. The numerical rows are unchanged.

The author selected the research question, reviewed the proposed proof and requested separate computational checks. OpenAI ChatGPT and Codex proposed the solution, developed the mathematical arguments, generated the Python, Lean and C implementations, executed and compared checks, and drafted the documentation. The archived results come from program executions. Finite tests and the partial formalization cannot establish the analytic part of the proof or replace peer review.

## Reuse

The original code, including the batch script and Lean formalization, is released under the [MIT license](LICENSE-CODE). The tables, documentation and research outputs are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Attribute the package to Oussama Elafifi, cite the dataset DOI and identify any changes. Third-party notices in the compiler output remain with their respective holders.

The manifest `SHA256SUMS` covers the accompanying files except itself. For an independent check, run `sha256sum -c SHA256SUMS` where available. Preserve the original line endings and the zero-byte error log.
