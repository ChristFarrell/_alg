import LambdaCalculus
open LC

/-- Normalise `t` (with generous fuel) and print it, decoding Church numerals.
Note `false` and the numeral `0` are literally the same term (`λ λ. 0`), so
that result is printed as both. -/
def show' (name : String) (t : Term) : IO Unit := do
  match normalize 1000000 t with
  | none => IO.println s!"{name}: no normal form within fuel"
  | some r =>
    if r == tru then IO.println s!"{name} = true   ({r})"
    else if r == fls then IO.println s!"{name} = false = 0   ({r})"
    else match unchurch? r with
      | some n =>
        -- Always show the raw λ-term too (long for big numerals, e.g. 5! = 120).
        IO.println s!"{name} = {n}   ({r})"
      | none   => IO.println s!"{name} = {r}"

def main : IO Unit := do
  -- arithmetic
  show' "succ 2"      (Term.app succ (church 2))
  show' "2 + 3"       (app2 plus (church 2) (church 3))
  show' "4 * 5"       (app2 mul (church 4) (church 5))
  show' "2 ^ 5"       (app2 pow (church 2) (church 5))
  show' "id"          (Term.app idT idT)
  -- booleans
  show' "not true"    (Term.app notT tru)
  show' "true and false" (app2 andT tru fls)
  show' "true or false"  (app2 orT tru fls)
  show' "isZero 0"    (Term.app isZero (church 0))
  show' "isZero 3"    (Term.app isZero (church 3))
  -- pairs
  show' "fst (1, 2)"  (Term.app fstT (app2 pair (church 1) (church 2)))
  show' "snd (1, 2)"  (Term.app sndT (app2 pair (church 1) (church 2)))
  -- predecessor
  show' "pred 5"      (Term.app pred (church 5))
  show' "pred 0"      (Term.app pred (church 0))
  -- recursion via Y
  show' "Y (λ_. 1)"   (Term.app Y (Term.lam (church 1)))
  show' "5!"          (Term.app fact (church 5))
  -- divergence
  show' "omega"       omega
