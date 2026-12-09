# LambdaCalculus (Lean 4 mini project)

Untyped λ-calculus with de Bruijn indices, normal-order evaluator, and proofs.

    lake build        # type-checks all theorems + examples
    lake exe lambda   # runs demo

Files: Syntax (Term, shift, subst, contract) · Reduction (Step, Steps, step?, normalize + soundness) · Church (booleans, numerals, arithmetic, pairs, pred, Y, factorial) · Main (demo)
Needs Lean 4.36.0 (see lean-toolchain), no Mathlib.
