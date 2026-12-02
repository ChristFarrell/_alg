/-
# Homework 13 — Lean 4 examples on top of `minilib`

`minilib` is a tiny Lean 4 library (no Mathlib) covering logic, sets,
number theory, algebra, calculus, geometry, probability, and complex numbers.

Every `example` below is a *compile-time assertion*: if this file builds,
all of the statements are proved. This is Lean's version of a unit test.

Run from this folder:

```sh
lake build
```

Read the companion `readme.md` for what each section demonstrates.
-/

import Minilib

set_option autoImplicit false

/-! ## 1. Logic

Classical logic: the library adds exactly one axiom, excluded middle `em`.
-/

namespace Homework13.Logic

open Minilib

/-- Law of excluded middle: every proposition is true or false. -/
example (P : Prop) : P ∨ ¬ P := em P

/-- Double-negation elimination. -/
example : ¬ ¬ (2 + 2 = 4) → (2 + 2 = 4) := dne

/-- De Morgan's law (conjunction version). -/
example : ¬ (1 = 2 ∧ 1 = 3) → ¬ (1 = 2) ∨ ¬ (1 = 3) := demorgan_and.mp

/-- Contraposition: from `P → Q` get `¬Q → ¬P`. -/
example (h : (1 : Nat) = 2 → (3 : Nat) = 4) : ¬ (3 = 4) → ¬ (1 = 2) :=
  contraposition h

/-- `¬∀ ↔ ∃¬`. -/
example : ¬ (∀ n : Nat, n + 1 = n) ↔ ∃ n : Nat, ¬ (n + 1 = n) := not_forall

/-- Induction on natural numbers (Peano). -/
example : ∀ n : Nat, n = n := peano_induction rfl (fun _ _ => rfl)

end Homework13.Logic

/-! ## 2. Sets and functions

A set is literally a predicate `α → Prop`, so membership needs no axioms.
-/

namespace Homework13.Sets

open Minilib Set

/-- The even numbers as a predicate. -/
def evens : Set Nat := fun n => n % 2 = 0

/-- The odd numbers as a predicate. -/
def odds : Set Nat := fun n => n % 2 = 1

/-- `4` is even, by computation. -/
example : 4 ∈ evens := rfl

/-- Union: it is enough to belong to one side. -/
example : 4 ∈ evens ∪ odds := Or.inl rfl

/-- Intersection: both conditions must hold. -/
example : 4 ∈ evens ∩ univ := ⟨rfl, trivial⟩

/-- Image: `{1}` shifted by one contains `2`. -/
example : 2 ∈ image (fun n : Nat => n + 1) (singleton 1) := ⟨1, rfl, rfl⟩

/-- **Cantor's theorem**: no surjection from `ℕ` onto `Set ℕ`. -/
example (f : Nat → Set Nat) : ¬ Function.Surjective f := Fn.cantor f

end Homework13.Sets

/-! ## 3. Algebra

How to build a group by supplying a multiplication table and the axioms,
then use the library's group lemmas for free.
-/

namespace Homework13.Algebra

open Minilib

/-- A two-element type `{e, a}`. -/
inductive Two where
  | e | a

/-- Multiplication: `a * a = e`. -/
instance : Mul Two := ⟨fun x y =>
  match x, y with
  | .e, y => y
  | .a, .e => .a
  | .a, .a => .e⟩

/-- A monoid instance: every field is proved by case analysis. -/
instance : Monoid Two where
  one := .e
  mul_assoc := by intro x y z; cases x <;> cases y <;> cases z <;> rfl
  one_mul := by intro x; cases x <;> rfl
  mul_one := by intro x; cases x <;> rfl

/-- A group instance: every element is its own inverse. -/
instance : Group Two where
  inv x := x
  mul_left_inv := by intro x; cases x <;> rfl

open Two in
/-- Library theorem applies directly: `a * a⁻¹ = e`. -/
example : a * Group.inv a = e := Group.mul_right_inv a

open Two in
/-- Left cancellation, again straight from the library. -/
example (x y : Two) (h : e * x = e * y) : x = y := Group.mul_left_cancel e x y h

/-- `ring_ac` is a tiny normaliser for commutative-ring identities. -/
example {R : Type} [CommRing R] (a b c : R) : (a + b) * c = c * b + a * c := by
  ring_ac

/-- **Binomial theorem** in an arbitrary commutative ring. -/
example {R : Type} [CommRing R] (a b : R) (n : Nat) :
    npow (a + b) n = Binomial.sumRange (Binomial.term a b n) (n + 1) :=
  Binomial.binomial a b n

end Homework13.Algebra

/-! ## 4. Number theory

All of these are proved from Peano arithmetic only (no extra axioms).
-/

namespace Homework13.NumberTheory

open Minilib

/-- **Fermat's little theorem**: `p ∣ aᵖ − a` for a prime `p`. -/
example (p a : Nat) (hp : Minilib.NumberTheory.Prime p) :
    (p : Int) ∣ (a : Int) ^ p - a := Minilib.NumberTheory.fermat_little hp a

/-- **Euclid's lemma**: if `p ∣ a·b` for a prime `p`, then `p ∣ a` or `p ∣ b`. -/
example (p a b : Nat) (hp : Minilib.NumberTheory.Prime p) (h : p ∣ a * b) :
    p ∣ a ∨ p ∣ b := Minilib.NumberTheory.euclid_lemma hp h

/-- **Infinitely many primes** (Euclid): for every `n` there is a bigger prime. -/
example (n : Nat) : ∃ p, n < p ∧ Minilib.NumberTheory.Prime p :=
  Minilib.NumberTheory.exists_prime_gt n

/-- Every `n ≥ 2` has a prime divisor. -/
example (n : Nat) (h : 2 ≤ n) : ∃ p, Minilib.NumberTheory.Prime p ∧ p ∣ n :=
  Minilib.NumberTheory.exists_prime_dvd n h

end Homework13.NumberTheory

/-! ## 5. Real numbers and calculus

The reals are axiomatised (ordered field + Dedekind completeness).
-/

namespace Homework13.Real

open Minilib LinearOrderedField Real

/-- Squares are non-negative. -/
example (a : Real) : 0 ≤ a * a := sq_nonneg a

/-- `0 < 1` in any ordered field. -/
example : (0 : Real) < 1 := zero_lt_one

/-- Triangle inequality for the absolute value. -/
example (a b : Real) : abs (a + b) ≤ abs a + abs b := abs_triangle a b

/-- **`√2` exists**, by completeness. -/
example : ∃ L : Real, Ring.sq L = 2 := sqrt2_exists

/-- **`√2` is irrational** (via `p² = 2q²` having no positive integer solution). -/
example (p q : Nat) (hq : q ≠ 0) :
    natCast p * Field.inv (natCast q) ≠ sqrt 2 := sqrt_two_irrational p q hq

/-- Bernoulli's inequality. -/
example (x : Real) (hx : -1 ≤ x) (n : Nat) :
    1 + natCast n * x ≤ npow (1 + x) n := Real.bernoulli hx n

/-- Quadratic formula: roots of `ax² + bx + c = 0`. -/
example (a b c x : Real) (ha : a ≠ 0) (hD : 0 ≤ b * b - 4 * a * c) :
    a * x * x + b * x + c = 0 ↔
      x = (-b + sqrt (b * b - 4 * a * c)) / (2 * a) ∨
      x = (-b - sqrt (b * b - 4 * a * c)) / (2 * a) :=
  quadratic_formula ha hD

end Homework13.Real

/-! ## 6. Sequences and series
-/

namespace Homework13.Series

open Minilib Series LinearOrderedField RealAnalysis Real

/-- `1/(n+1) → 0`. -/
example : SeqTendsTo (fun n => Field.inv (natCast n + 1)) 0 := seq_inv_nat

/-- **Geometric series**: for `|r| < 1`, `Σ rⁿ = 1/(1−r)`. -/
example (r : Minilib.Real) (hr : LinearOrderedField.abs r < 1) :
    HasSum (fun k => npow r k) (Field.inv (1 - r)) := hasSum_geom hr

/-- **The harmonic series diverges**. -/
example : ¬ ∃ S, HasSum harm S := harmonic_diverges

/-- `exp 0 = 1`, where `exp x = Σ xⁿ/n!`. -/
example : exp 0 = 1 := exp_zero

end Homework13.Series

/-! ## 7. Geometry

A point is just a pair of real numbers: `Point = Real × Real`.
-/

namespace Homework13.Geometry

open Minilib Point Ring Field

/-- **Pythagoras**: a right angle at `q` gives `|pr|² = |pq|² + |qr|²`. -/
example (p q r : Point) (h : dot (subP p q) (subP r q) = 0) :
    distSq p r = distSq p q + distSq q r := pythagoras p q r h

/-- **Law of cosines** (vector form). -/
example (p q r : Point) :
    distSq p r = distSq p q + distSq r q - 2 * dot (subP p q) (subP r q) :=
  law_of_cosines p q r

/-- **Apollonius / median length formula**. -/
example (P A B : Point) :
    distSq P A + distSq P B = 2 * distSq P (midpoint A B) + 2 * distSq A (midpoint A B) :=
  apollonius P A B

end Homework13.Geometry

/-! ## 8. Probability

A probability space is a type class with five axioms, so any model can
`instance` it (the library ships a uniform distribution on a non-empty list).
-/

namespace Homework13.Probability

open Minilib ProbSpace Set Ring Stats Real

/-- The empty event has probability `0`. -/
example (Ω : Type) [ProbSpace Ω] : P (∅ : Set Ω) = 0 := p_empty

/-- Complement rule: `P(sᶜ) = 1 − P(s)`. -/
example (Ω : Type) [ProbSpace Ω] (s : Set Ω) : P (compl s) = 1 - P s := p_compl s

/-- **Bayes' theorem**. -/
example (Ω : Type) [ProbSpace Ω] (s t : Set Ω) (hs : P s ≠ 0) (ht : P t ≠ 0) :
    p_cond s t ht = p_cond t s hs * P s / P t := bayes s t hs ht

end Homework13.Probability

/-! ## 9. Complex numbers

`Complex` is proved to be a `Field`, and is closed under square roots.
-/

namespace Homework13.ComplexExamples

open Minilib Complex Ring

/-- `i² = −1`. -/
example : I * I = -1 := I_mul_I

/-- The squared modulus is multiplicative: `|zw|² = |z|²|w|²`. -/
example (z w : Complex) : normSq (z * w) = normSq z * normSq w := normSq_mul z w

/-- Every complex number has a square root. -/
example (z : Complex) : csqrt z * csqrt z = z := csqrt_mul_self z

/-- **Every complex quadratic has a root**. -/
example (a b c : Complex) (ha : a ≠ 0) : ∃ x, a * x * x + b * x + c = 0 :=
  quadratic_has_root ha

end Homework13.ComplexExamples

/-! ## 10. Axiom audit

`minilib` promises only a handful of axioms. `#print axioms` reveals exactly
which ones a theorem depends on. Try changing one name to see its dependencies.
-/

#print axioms Minilib.em
#print axioms Minilib.NumberTheory.fermat_little
#print axioms Minilib.RealAnalysis.IVT
#print axioms Minilib.Complex.quadratic_has_root
#print axioms Minilib.Fn.cantor
