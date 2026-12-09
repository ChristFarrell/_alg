import LambdaCalculus.Reduction

/-!
# Church encodings

Everything here is a *closed* term in de Bruijn notation: `var 0` is the
nearest enclosing binder, `var 1` the next one out, and so on.  Each
definition shows the named λ-term it encodes in its comment, together with the
index → name mapping, since raw indices are hard to read.

Because the terms are closed, they can be spliced under any number of binders
without shifting, which is what lets us write definitions like `pred` and
`fact` by plugging smaller definitions directly into bigger ones.

Contents:
1. helpers
2. booleans: `tru`, `fls`, `ite'`, `notT`, `andT`, `orT`
3. numerals and arithmetic: `church`, `succ`, `plus`, `mul`, `pow`, `isZero`
4. pairs: `pair`, `fstT`, `sndT`
5. predecessor `pred` (via pairs)
6. fixed points: `Y`, `omega`, factorial
7. machine-checked examples (`decide`)
-/

namespace LC
open Term

/-! ### Helpers -/

/-- Apply a function to two arguments: `app2 f a b = f a b`. -/
def app2 (f a b : Term) : Term := app (app f a) b

/-- Apply a function to three arguments: `app3 f a b c = f a b c`. -/
def app3 (f a b c : Term) : Term := app (app2 f a b) c

/-- The identity: `λx. x`. -/
def idT : Term := lam (var 0)

/-! ### Booleans

A Church boolean *is* its own `if`: it takes the "then" and "else" branches
and picks one. -/

/-- `true  = λt e. t`  (`t` = var 1, `e` = var 0). -/
def tru : Term := lam (lam (var 1))

/-- `false = λt e. e`. -/
def fls : Term := lam (lam (var 0))

/-- `if = λp a b. p a b`.  Redundant, since a boolean already selects its
branch, but it makes the later code read like ordinary `if … then … else`.
(`p` = var 2, `a` = var 1, `b` = var 0.) -/
def ite' : Term := lam (lam (lam (app (app (var 2) (var 1)) (var 0))))

/-- `not = λp a b. p b a`: feed the branches to `p` in swapped order.
(`p` = var 2, `a` = var 1, `b` = var 0.) -/
def notT : Term := lam (lam (lam (app (app (var 2) (var 0)) (var 1))))

/-- `and = λp q. p q p`: if `p` is true the answer is `q`, otherwise it is
`p` itself (which is `false`).  (`p` = var 1, `q` = var 0.) -/
def andT : Term := lam (lam (app (app (var 1) (var 0)) (var 1)))

/-- `or = λp q. p p q`: if `p` is true the answer is `p` itself (`true`),
otherwise it is `q`.  (`p` = var 1, `q` = var 0.) -/
def orT : Term := lam (lam (app (app (var 1) (var 1)) (var 0)))

/-! ### Numerals and arithmetic -/

/-- Body of a numeral: `iter n = f^n x` where `f` = var 1 and `x` = var 0. -/
private def iter : Nat → Term
  | 0 => var 0
  | n + 1 => app (var 1) (iter n)

/-- Church numeral `λ f x. f^n x`: "apply `f` to `x`, `n` times". -/
def church (n : Nat) : Term := lam (lam (iter n))

/-- `succ = λn f x. f (n f x)`.  (`n` = var 2, `f` = var 1, `x` = var 0.) -/
def succ : Term := lam (lam (lam (app (var 1) (app (app (var 2) (var 1)) (var 0)))))

/-- `plus = λm n f x. m f (n f x)`: run `n` steps, then `m` more.
(`m` = var 3, `n` = var 2, `f` = var 1, `x` = var 0.) -/
def plus : Term :=
  lam (lam (lam (lam (app (app (var 3) (var 1)) (app (app (var 2) (var 1)) (var 0))))))

/-- `mul = λm n f x. m (n f) x`: repeat "apply `f` `n` times" `m` times. -/
def mul : Term :=
  lam (lam (lam (lam (app (app (var 3) (app (var 2) (var 1))) (var 0)))))

/-- `pow = λb e. e b`: a numeral `e` applied to `b` iterates "apply `b`"
`e` times, which is exponentiation.  (`b` = var 1, `e` = var 0.) -/
def pow : Term := lam (lam (app (var 0) (var 1)))

/-- `isZero = λn. n (λ_. false) true`.  Starting from `true`, any application
of the step function flips the answer to `false`, so only `0` (zero steps)
keeps `true`.  (`n` = var 0.) -/
def isZero : Term := lam (app2 (var 0) (lam fls) tru)

/-- Read a Church numeral back as a `Nat`. -/
private def unchurchBody : Term → Option Nat
  | var 0 => some 0
  | app (var 1) r => (unchurchBody r).map (· + 1)
  | _ => none

/-- Decode `λ f x. f (f (… x))` to its `Nat`, or `none` if it isn't a numeral. -/
def unchurch? : Term → Option Nat
  | lam (lam b) => unchurchBody b
  | _ => none

/-! ### Pairs

A pair is a function waiting for a *selector*; the selector is given both
components.  Choosing `tru` or `fls` as selector projects one of them. -/

/-- `pair = λa b f. f a b`.  (`a` = var 2, `b` = var 1, `f` = var 0.) -/
def pair : Term := lam (lam (lam (app (app (var 0) (var 2)) (var 1))))

/-- `fst = λp. p true`. -/
def fstT : Term := lam (app (var 0) tru)

/-- `snd = λp. p false`. -/
def sndT : Term := lam (app (var 0) fls)

/-! ### Predecessor

Church numerals only know how to count *up*.  The classic trick (Kleene's) is
to count up with pairs `(n-1, n)`, starting from `(0, 0)`, and keep the first
component after `n` steps:

    pred = λn. fst (n (λp. pair (snd p) (succ (snd p))) (pair 0 0))

Note `pred 0 = 0` (predecessor is truncated at zero). -/

/-- The step function `λp. pair (snd p) (succ (snd p))`: `(a, b) ↦ (b, b+1)`.
(`p` = var 0.) -/
def predStep : Term :=
  lam (app2 pair (app sndT (var 0)) (app succ (app sndT (var 0))))

/-- `pred = λn. fst (n predStep (pair 0 0))`.  (`n` = var 0.) -/
def pred : Term :=
  lam (app fstT (app2 (var 0) predStep (app2 pair (church 0) (church 0))))

/-! ### Fixed points and recursion -/

/-- Divergent term `Ω = (λx. x x) (λx. x x)`; it reduces to itself forever. -/
def omega : Term := app (lam (app (var 0) (var 0))) (lam (app (var 0) (var 0)))

/-- Curry's fixed-point combinator `Y = λf. (λx. f (x x)) (λx. f (x x))`.

For every `f`, `Y f` β-reduces to `f (Y f)` (up to a further β-step on the
inside), so `Y f` is a fixed point of `f`: this gives recursion without any
built-in `let rec`.  Inside each inner lambda: `x` = var 0, `f` = var 1.

It works with our *normal-order* evaluator, which never evaluates an
argument it does not need.  (Under call-by-value `Y` would loop forever,
which is why strict languages use the `Z` variant instead.) -/
def Y : Term :=
  lam (app (lam (app (var 1) (app (var 0) (var 0))))
           (lam (app (var 1) (app (var 0) (var 0)))))

/-- One round of the factorial recursion, with the recursive call abstracted:

    factStep = λf n. if isZero n then 1 else n * f (pred n)

(`f` = var 1 is the recursive call, `n` = var 0.)  Normal order only expands
the branch the `if` actually selects, so the recursion stops at `n = 0`. -/
def factStep : Term :=
  lam (lam
    (app3 ite' (app isZero (var 0))
      (church 1)
      (app2 mul (var 0) (app (var 1) (app pred (var 0))))))

/-- Factorial, as the fixed point of `factStep`:  `fact = Y factStep`. -/
def fact : Term := app Y factStep

/-! ### Machine-checked examples

Each `example` is checked by the kernel at `lake build`.  `normalize n t`
runs at most `n` normal-order steps, and numerals have unique normal forms,
so equality with `church k` is a genuine arithmetic check. -/

-- Identity and successor
example : normalize 100 (app idT idT) = some idT := by decide
example : normalize 100 (app succ (church 2)) = some (church 3) := by decide

-- Arithmetic: 2+3 = 5, 2*3 = 6, 2^3 = 8
example : normalize 1000 (app2 plus (church 2) (church 3)) = some (church 5) := by decide
example : normalize 1000 (app2 mul (church 2) (church 3)) = some (church 6) := by decide
example : normalize 1000 (app2 pow (church 2) (church 3)) = some (church 8) := by decide

-- A boolean selects its branch: `true 1 0 = 1`, `false 1 0 = 0`
example : normalize 100 (app2 tru (church 1) (church 0)) = some (church 1) := by decide
example : normalize 100 (app2 fls (church 1) (church 0)) = some (church 0) := by decide

-- `if` form of the same thing
example : normalize 200 (app3 ite' tru (church 1) (church 0)) = some (church 1) := by decide
example : normalize 200 (app3 ite' fls (church 1) (church 0)) = some (church 0) := by decide

-- not
example : normalize 200 (app notT tru) = some fls := by decide
example : normalize 200 (app notT fls) = some tru := by decide

-- and: the full truth table
example : normalize 200 (app2 andT tru tru) = some tru := by decide
example : normalize 200 (app2 andT tru fls) = some fls := by decide
example : normalize 200 (app2 andT fls tru) = some fls := by decide
example : normalize 200 (app2 andT fls fls) = some fls := by decide

-- or: the full truth table
example : normalize 200 (app2 orT tru tru) = some tru := by decide
example : normalize 200 (app2 orT tru fls) = some tru := by decide
example : normalize 200 (app2 orT fls tru) = some tru := by decide
example : normalize 200 (app2 orT fls fls) = some fls := by decide

-- De Morgan on one instance: not (true and false) = (not true) or (not false)
example :
    normalize 500 (app notT (app2 andT tru fls))
      = normalize 500 (app2 orT (app notT tru) (app notT fls)) := by decide

-- isZero
example : normalize 200 (app isZero (church 0)) = some tru := by decide
example : normalize 200 (app isZero (church 3)) = some fls := by decide

-- Pairs and projections: fst (a, b) = a, snd (a, b) = b
example : normalize 300 (app fstT (app2 pair (church 1) (church 2))) = some (church 1) := by decide
example : normalize 300 (app sndT (app2 pair (church 1) (church 2))) = some (church 2) := by decide

-- Predecessor (truncated at zero)
example : normalize 1000 (app pred (church 0)) = some (church 0) := by decide
example : normalize 1000 (app pred (church 1)) = some (church 0) := by decide
example : normalize 2000 (app pred (church 3)) = some (church 2) := by decide

-- Y: when `f` ignores its argument, `Y f` collapses to `f`'s result.
-- Here `f = λ_. 1`, so `Y f` normalises to `1`.
example : normalize 100 (app Y (lam (church 1))) = some (church 1) := by decide

-- Factorial via Y.  The tiny cases are proved by the kernel (`decide +kernel`).
-- 0! = 1, 1! = 1, 2! = 2
example : normalize 5000 (app fact (church 0)) = some (church 1) := by decide +kernel
example : normalize 5000 (app fact (church 1)) = some (church 1) := by decide +kernel
example : normalize 5000 (app fact (church 2)) = some (church 2) := by decide +kernel

-- The kernel unfolds terms without sharing, so 3! already needs ~6 GB of
-- memory.  For the larger cases we use `#guard`, which runs the compiled
-- evaluator instead: the build still fails if the answer is wrong, but it is
-- a test rather than a kernel proof.  3! = 6 (1535 steps), 4! = 24 (10425 steps).
#guard normalize 10000 (app fact (church 3)) == some (church 6)
#guard normalize 100000 (app fact (church 4)) == some (church 24)

/-- Ω has no normal form: the evaluator runs out of fuel. -/
example : normalize 50 omega = none := by decide

end LC
