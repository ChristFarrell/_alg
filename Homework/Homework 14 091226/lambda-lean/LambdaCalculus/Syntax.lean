/-!
# Syntax of the untyped λ-calculus (de Bruijn indices)

`var k` points to the k-th enclosing binder (0 = nearest).
No names, so α-equivalence is just `=`.
-/

namespace LC

inductive Term where
  | var : Nat → Term
  | lam : Term → Term
  | app : Term → Term → Term
  deriving Repr, DecidableEq

open Term

/-- `shift d c t`: add `d` to every free variable (index ≥ cutoff `c`). -/
def shift (d : Int) (c : Nat) : Term → Term
  | var k   => if k ≥ c then var (Int.toNat ((k : Int) + d)) else var k
  | lam t   => lam (shift d (c + 1) t)
  | app f a => app (shift d c f) (shift d c a)

/-- `subst j s t`: replace variable `j` in `t` by `s`. -/
def subst (j : Nat) (s : Term) : Term → Term
  | var k   => if k = j then s else var k
  | lam t   => lam (subst (j + 1) (shift 1 0 s) t)
  | app f a => app (subst j s f) (subst j s a)

/-- β-contraction of `(λ. body) arg`. -/
def contract (body arg : Term) : Term :=
  shift (-1) 0 (subst 0 (shift 1 0 arg) body)

/-- Shifting by 0 does nothing. -/
theorem shift_zero : ∀ (c : Nat) (t : Term), shift 0 c t = t
  | c, var k => by
      unfold shift
      split <;> simp
  | c, lam t => by
      simp [shift, shift_zero (c + 1) t]
  | c, app f a => by
      simp [shift, shift_zero c f, shift_zero c a]

/-- Pretty printer (de Bruijn style). -/
def Term.toStr : Term → String
  | var k   => toString k
  | lam b   => "λ." ++ b.toStr
  | app f a => "(" ++ f.toStr ++ " " ++ a.toStr ++ ")"

instance : ToString Term := ⟨Term.toStr⟩

end LC
