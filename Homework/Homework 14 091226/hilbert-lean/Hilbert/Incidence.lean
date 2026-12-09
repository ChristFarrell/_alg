/-!
# Hilbert, Group I — Axioms of Incidence

* `PlaneIncidence`  : axioms I.1–I.3 (points and lines)
* `IncidenceSpace`  : adds planes, axioms I.4–I.8 (geometry of space)

Theorems proved from the axioms alone (Hilbert's Theorems 1–4 and friends).
-/

namespace Hilbert

/-- I.1–I.3: incidence axioms of the plane. -/
class PlaneIncidence (Pt : Type) (Ln : outParam Type) where
  /-- `On A a` : the point `A` lies on the line `a`. -/
  On : Pt → Ln → Prop
  /-- I.1 : two distinct points lie on a line. -/
  I1 : ∀ A B : Pt, A ≠ B → ∃ a : Ln, On A a ∧ On B a
  /-- I.2 : not more than one line through two distinct points. -/
  I2 : ∀ (A B : Pt) (a b : Ln), A ≠ B → On A a → On B a → On A b → On B b → a = b
  /-- I.3 : every line has at least two points … -/
  I3a : ∀ a : Ln, ∃ A B : Pt, A ≠ B ∧ On A a ∧ On B a
  /-- … and there are three points not on one line. -/
  I3b : ∃ A B C : Pt, ¬ ∃ a : Ln, On A a ∧ On B a ∧ On C a

section PlaneIncidenceTheorems
variable {Pt Ln : Type} [PlaneIncidence Pt Ln]
open PlaneIncidence

/-- Three points lie on a common line. -/
def Collinear (A B C : Pt) : Prop := ∃ a : Ln, On A a ∧ On B a ∧ On C a

theorem Collinear.comm12 {A B C : Pt} : Collinear A B C → Collinear B A C
  | ⟨a, hA, hB, hC⟩ => ⟨a, hB, hA, hC⟩

theorem Collinear.comm23 {A B C : Pt} : Collinear A B C → Collinear A C B
  | ⟨a, hA, hB, hC⟩ => ⟨a, hA, hC, hB⟩

theorem not_collinear_comm12 {A B C : Pt} (h : ¬ Collinear A B C) : ¬ Collinear B A C :=
  fun h' => h h'.comm12

theorem not_collinear_comm23 {A B C : Pt} (h : ¬ Collinear A B C) : ¬ Collinear A C B :=
  fun h' => h h'.comm23

/-- **Theorem 1 (Hilbert).** Two distinct lines have at most one point in common. -/
theorem lines_meet_at_most_once {A B : Pt} {a b : Ln} (hab : a ≠ b)
    (hAa : On A a) (hAb : On A b) (hBa : On B a) (hBb : On B b) : A = B := by
  refine Classical.byContradiction fun h => ?_
  exact hab (I2 A B a b h hAa hBa hAb hBb)

/-- **Two distinct points determine a unique line.** Combining I.1 (existence)
with I.2 (uniqueness). -/
theorem exists_unique_line {A B : Pt} (hAB : A ≠ B) :
    (∃ a : Ln, On A a ∧ On B a) ∧
      ∀ a b : Ln, On A a ∧ On B a → On A b ∧ On B b → b = a := by
  obtain ⟨a, hAa, hBa⟩ := I1 A B hAB
  refine ⟨⟨a, hAa, hBa⟩, fun a b ⟨hAa', hBa'⟩ ⟨hAb', hBb'⟩ =>
    I2 A B b a hAB hAb' hBb' hAa' hBa'⟩

/-- Every line has a point different from a given one. -/
theorem exists_other_point {a : Ln} {A : Pt} (_hA : On A a) : ∃ B : Pt, B ≠ A ∧ On B a := by
  obtain ⟨P, Q, hPQ, hP, hQ⟩ := I3a (Pt := Pt) a
  by_cases h : P = A
  · exact ⟨Q, fun hQA => hPQ (h.trans hQA.symm), hQ⟩
  · exact ⟨P, h, hP⟩

/-- Every line misses some point. -/
theorem exists_point_off_line (a : Ln) : ∃ P : Pt, ¬ On P a := by
  obtain ⟨A, B, C, h⟩ := I3b (Pt := Pt) (Ln := Ln)
  refine Classical.byContradiction fun hne => ?_
  have hall : ∀ P : Pt, On P a := fun P =>
    Classical.byContradiction fun hP => hne ⟨P, hP⟩
  exact h ⟨a, hall A, hall B, hall C⟩

/-- A point off a line, together with two points of the line, is a non-degenerate triple. -/
theorem not_collinear_of_not_on {A B C : Pt} {a : Ln} (hBC : B ≠ C)
    (hB : On B a) (hC : On C a) (hA : ¬ On A a) : ¬ Collinear A B C := by
  rintro ⟨b, hAb, hBb, hCb⟩
  have h : b = a := I2 B C b a hBC hBb hCb hB hC
  exact hA (h ▸ hAb)

end PlaneIncidenceTheorems

/-- I.1–I.8: incidence axioms of space (adds planes). -/
class IncidenceSpace (Pt : Type) (Ln Pl : outParam Type) extends PlaneIncidence Pt Ln where
  /-- `In A α` : the point `A` lies in the plane `α`. -/
  In : Pt → Pl → Prop
  /-- I.4 : three non-collinear points lie in a plane. -/
  I4 : ∀ A B C : Pt, (¬ ∃ a : Ln, On A a ∧ On B a ∧ On C a) →
        ∃ α : Pl, In A α ∧ In B α ∧ In C α
  /-- I.5 : … and in only one plane. -/
  I5 : ∀ (A B C : Pt) (α β : Pl), (¬ ∃ a : Ln, On A a ∧ On B a ∧ On C a) →
        In A α → In B α → In C α → In A β → In B β → In C β → α = β
  /-- I.6 : a line with two points in a plane lies in that plane. -/
  I6 : ∀ (A B : Pt) (a : Ln) (α : Pl), A ≠ B → On A a → On B a → In A α → In B α →
        ∀ C : Pt, On C a → In C α
  /-- I.7 : two planes with a common point share another point. -/
  I7 : ∀ (A : Pt) (α β : Pl), In A α → In A β → ∃ B : Pt, B ≠ A ∧ In B α ∧ In B β
  /-- I.8 : there are four points not in one plane. -/
  I8 : ∃ A B C D : Pt, ∀ α : Pl, ¬ (In A α ∧ In B α ∧ In C α ∧ In D α)

section SpaceTheorems
variable {Pt Ln Pl : Type} [IncidenceSpace Pt Ln Pl]
open PlaneIncidence IncidenceSpace

/-- **Theorem 2 (Hilbert).** Two planes with a common point share a whole line through it. -/
theorem planes_share_line (A : Pt) (α β : Pl) (hα : In A α) (hβ : In A β) :
    ∃ c : Ln, ∀ P : Pt, On P c → In P α ∧ In P β := by
  obtain ⟨B, hBA, hBα, hBβ⟩ := I7 A α β hα hβ
  obtain ⟨c, hAc, hBc⟩ := I1 A B hBA.symm
  exact ⟨c, fun P hP =>
    ⟨I6 A B c α hBA.symm hAc hBc hα hBα P hP, I6 A B c β hBA.symm hAc hBc hβ hBβ P hP⟩⟩

/-- **Theorem 3 (Hilbert).** A line and a point off it lie in exactly one plane. -/
theorem plane_of_line_point {a : Ln} {A : Pt} (hA : ¬ On A a) :
    ∃ α : Pl, In A α ∧ (∀ P : Pt, On P a → In P α) ∧
      ∀ β : Pl, In A β → (∀ P : Pt, On P a → In P β) → β = α := by
  obtain ⟨B, C, hBC, hB, hC⟩ := I3a (Pt := Pt) a
  have hnc : ¬ Collinear A B C := not_collinear_of_not_on hBC hB hC hA
  obtain ⟨α, hAα, hBα, hCα⟩ := I4 A B C hnc
  refine ⟨α, hAα, fun P hP => I6 B C a α hBC hB hC hBα hCα P hP, ?_⟩
  intro β hAβ hβ
  exact I5 A B C β α hnc hAβ (hβ B hB) (hβ C hC) hAα hBα hCα

/-- **Theorem 4 (Hilbert).** Two distinct lines with a common point lie in exactly one plane. -/
theorem plane_of_intersecting_lines {a b : Ln} {A : Pt} (hab : a ≠ b)
    (hAa : On A a) (hAb : On A b) :
    ∃ α : Pl, (∀ P : Pt, On P a → In P α) ∧ (∀ P : Pt, On P b → In P α) ∧
      ∀ β : Pl, (∀ P : Pt, On P a → In P β) → (∀ P : Pt, On P b → In P β) → β = α := by
  obtain ⟨B, hBA, hBb⟩ := exists_other_point hAb
  obtain ⟨C, hCA, hCa⟩ := exists_other_point hAa
  have hnc : ¬ Collinear A B C := by
    rintro ⟨c, hAc, hBc, hCc⟩
    have h1 : c = b := I2 A B c b hBA.symm hAc hBc hAb hBb
    have h2 : c = a := I2 A C c a hCA.symm hAc hCc hAa hCa
    exact hab (h2.symm.trans h1)
  obtain ⟨α, hAα, hBα, hCα⟩ := I4 A B C hnc
  refine ⟨α, fun P hP => I6 A C a α hCA.symm hAa hCa hAα hCα P hP,
             fun P hP => I6 A B b α hBA.symm hAb hBb hAα hBα P hP, ?_⟩
  intro β hβa hβb
  exact I5 A B C β α hnc (hβa A hAa) (hβb B hBb) (hβa C hCa) hAα hBα hCα

end SpaceTheorems

end Hilbert
