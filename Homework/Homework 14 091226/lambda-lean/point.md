# point.md — session notes (keep this file; download when session nears token limit)

## Session 1: Lambda Calculus in Lean 4
**Request:** mini project in Lean, "redo Lambda Calculus". Language: English.
**Preference:** log every discussion into point.md.

### Done
- Project `lambda-lean/` (Lean 4.36.0, no Mathlib, lake). Builds clean.
- `Syntax.lean`: `Term` = var | lam | app (de Bruijn); `shift`, `subst`, `contract` (β); theorem `shift_zero`; pretty printer.
- `Reduction.lean`: `Step` (one-step relation), `Steps` (refl-trans closure, `Steps.trans`);
  `step?` (normal-order function); `normalize fuel t`;
  theorems `step?_sound` (step? ⇒ Step) and `normalize_sound` (normalize ⇒ Steps).
- `Church.lean`: id, tru/fls, `church n`, succ/plus/mul/pow, `unchurch?`, omega.
  Examples checked by `decide`: 2+3=5, 2*3=6, 2^3=8, booleans, Ω diverges (out of fuel).
- `Main.lean`: demo executable (`lake exe lambda`).

### Key decisions
- de Bruijn indices → α-equivalence is `=`.
- `contract b a = shift (-1) 0 (subst 0 (shift 1 0 a) b)`.
- Fuel-based `normalize` keeps functions structural → `decide` works in kernel.

### Setup notes (sandbox)
- elan couldn't reach release.lean-lang.org; installed Lean by downloading the GitHub release tar.zst and extracting with Python `zstandard`.

### Open / next ideas
- Prove `Step` confluence (Church–Rosser) via parallel reduction.
- Prove `shift`/`subst` commutation lemmas; substitution lemma.
- Simply-typed λ-calculus + progress/preservation.
- Completeness of `step?` (normal form ⇒ no Step).

## Session 2: Missing Church examples
**Request:** expand the project with all missing examples (not/and/or, pairs, pred, Y, factorial) plus comments.

### Done
- `Church.lean` rewritten with a module docstring and a comment on every definition (named λ-term + index→name mapping).
- New terms: `app3`, `notT`, `andT`, `orT`, `isZero`, `pair`, `fstT`, `sndT`, `predStep`, `pred` (Kleene pair trick, `pred 0 = 0`), `Y`, `factStep`, `fact = Y factStep`.
- New examples: `ite'`; `not`; full truth tables for `and`/`or`; a De Morgan instance; `isZero`; `fst`/`snd`; `pred` 0/1/3; `Y (λ_. 1) = 1`; factorial.
- `Main.lean` demo extended (booleans, pairs, pred, Y, 5! = 120); prints `true`/`false = 0`.
- README file list updated.

### Key decisions / gotchas
- Names carry a `T` suffix (`notT`, `andT`, `orT`, `fstT`, `sndT`) to avoid clashing with Lean's root `not`/`and`/`or`.
- `false` and the numeral `0` are the same term (`λ λ. 0`), so the demo prints it as both.
- Factorial: `decide +kernel` works for 0!, 1!, 2!. 3! passes but needs ~6 GB (kernel has no term sharing), too heavy for `lake build`. So 3! (1535 steps) and 4! (10425 steps) use `#guard` (compiled evaluator: fails the build if wrong, but not a kernel proof).
- `Y` only works because the evaluator is normal-order (lazy in arguments); under call-by-value it would loop.

### Setup notes (sandbox)
- Lean 4.36.0 fetched from the GitHub release `.tar.zst` (github.com reachable via the proxy, release.lean-lang.org not), extracted with Python `zstandard`.

### Open / next ideas
- Same as session 1, plus: kernel-checked proofs for 3!/4! via a smarter evaluator (e.g. sharing / closure-based), and a general `Y f ⟶* f (Y f)` theorem (needs shift/subst lemmas).
