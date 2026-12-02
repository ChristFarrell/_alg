# Homework 13 — Lean 4 examples

This folder is a small, self-contained **Lean 4** project that imports
[`minilib`](../../../lean-minilib) — the tiny no-Mathlib theorem library —
and shows how the material from this course is written as machine-checked
proofs.

In Python homework a program *runs* and prints a result. In Lean a proof
*compiles*: if `Homework13.lean` builds, every `example` in it is a proved
theorem. There is no way to "print the wrong answer" — the compiler rejects
false statements.

## Files

| File | Purpose |
|---|---|
| `Homework13.lean` | The examples, grouped by topic. This is the content to read. |
| `lakefile.toml` | Build config; points at `../../../lean-minilib` as a dependency. |
| `lean-toolchain` | Lean version (`v4.36.0`), matching `minilib`. |

## Requirements

- [Lean 4 via `elan`](https://leanprover.github.io/lean4/doc/setup.html)
- The `minilib` repo already checked out at `Farrell/lean-minilib` (it is).

## Run

From this folder:

```sh
lake build
```

First run will download the Lean toolchain and build `minilib`. A successful
build prints something like `Build completed successfully` and produces
`.lake/build/lib/lean/Homework13.olean`.

Open `Homework13.lean` in VS Code with the Lean 4 extension and put the cursor
inside a proof to see the goal and hypotheses in the **Infoview** panel.

## What is demonstrated

| Section | Topic | Example results |
|---|---|---|
| 1. Logic | classical logic, induction | excluded middle, De Morgan, contraposition |
| 2. Sets & functions | sets as predicates, images | membership by `rfl`, Cantor's theorem |
| 3. Algebra | groups, commutative rings | build `Two` as a `Group`, binomial theorem, `ring_ac` |
| 4. Number theory | primes, modular arithmetic | Fermat's little theorem, Euclid's lemma, infinitely many primes |
| 5. Real & calculus | ordered field, completeness | √2 exists and is irrational, quadratic formula, Bernoulli |
| 6. Sequences & series | limits, sums | `1/(n+1) → 0`, geometric series, harmonic divergence |
| 7. Geometry | vectors, distance | Pythagoras, law of cosines, Apollonius |
| 8. Probability | probability spaces | empty event, complement, Bayes |
| 9. Complex numbers | field, roots | `i² = −1`, modulus multiplicativity, square roots |
| 10. Axiom audit | proof transparency | `#print axioms` lists dependencies |

## A few things to notice

- **`example` is the unit test.** `example (a b : Real) : abs (a+b) ≤ abs a + abs b := abs_triangle a b`
  means "for all `a b`, this inequality holds", proved by the library theorem
  `abs_triangle`.

- **Sets are predicates.** `def evens : Set Nat := fun n => n % 2 = 0` needs no
  set-theory axioms; membership `4 ∈ evens` reduces to `4 % 2 = 0`, which is `rfl`.

- **Axioms are visible.** The last lines use `#print axioms`. `minilib` is
  designed so that a proof depending on an unintended axiom (or `sorry`) shows up
  immediately. This is the Lean counterpart of Gödel/incompleteness discussion
  from Homework 12: you can inspect exactly what a proof assumes.

## Exercises

1. Prove `example (a b : Real) : abs (a * b) = abs a * abs b := abs_mul a b`.
2. Prove `example (n : Nat) : 0 ≤ (n : Real) := natCast_nonneg n` (check the
   exact lemma name in `lean-minilib/Minilib/Real.lean`).
3. Add a `Three` type with addition mod 3, make it a `Group`, and prove
   `x + 0 = x` using the library lemma.
4. Change one `#print axioms` target to a theorem you care about and read its
   dependency list.
