# Lean certificate for the finite interval

The theorem `PM01.finite_separation` proves the existence assertion (3)
for each odd integer e from 7 to 1365 inclusive. These 680 moduli are
the finite range in Section 2. Lean checks a separate set of witnesses.

## Reproduce the check

Use the official Lean 4.37.1 distribution with its standard library.
The file `lean-toolchain` records the release for users of elan.
From this directory, with that release installed, run

```sh
lean --version
lean PM01Finite.lean
```

The original run on Windows returned exit status zero with no standard
error for both commands. Their standard outputs are in `version.txt`
and `output.txt`, respectively. The platform name may differ on other
systems. The input is self-contained and imports only Std.

## What the proof checks

- `PM01.accepted` evaluates the certificate by kernel reduction using
  `decide +kernel`. Lean reports no axiom dependencies for this check.
- `PM01.finite_separation` extracts a witness at each eligible modulus.
  Its listed axioms are `propext`, `Classical.choice` and `Quot.sound`.
- `PM01.Strong` gives 1 < n < p, p prime and at least 5, and 4n = p + e.
  The integer n is odd, congruent to −1 modulo e and a product of at most
  four distinct primes. Among divisors of n squared, the first target
  class consists of precisely 1 and n squared. The second class is empty.
  This is the set formulation of A = 2 and B = 0.

The file `lean-witnesses.csv` is a readable export of the embedded
certificate. The source defines the rows in blocks of 34, with e = 7 + 2i
at zero-based index i. Each row stores n, p, a trial division bound for p
and pairs consisting of a prime factor of n and its trial division bound.
The export uses k = (n + 1)/e. Asterisks separate the distinct factors.
Lean does not read a CSV file.

The 190 prime denominators agree with their Section 2 counterparts.
The remaining 490 denominators have two, three or four factors
(321, 153 and 16 rows, respectively). For example, at e = 13 the
certificate uses n = 155 and p = 607, while the prime-only construction
in Section 2 uses n = 233 and p = 919.

This file does not formalize the prime-only search, the asymptotic sieve
estimates, the improved numerical bound in Theorem 4, or the complete paper.
