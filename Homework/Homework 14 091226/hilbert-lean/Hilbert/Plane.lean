import Hilbert.Incidence

/-!
# Hilbert's plane geometry: Groups I–V

`HilbertPlane` bundles I.1–I.3 (via `PlaneIncidence`), order II.1–II.4,
congruence III.1–III.5 and the parallel axiom IV.
`ContinuousHilbertPlane` adds continuity V.1 (Archimedes) and V.2 (completeness,
in its Dedekind-cut form).

Notation used throughout
* `Btw A B C`          : `B` lies between `A` and `C`
* `Cong A B C D`       : segment `AB ≡ CD`
* `CongA A B C D E F`  : angle `∠ABC ≡ ∠DEF` (vertex = middle letter)
-/

namespace Hilbert
open PlaneIncidence

class HilbertPlane (Pt : Type) (Ln : outParam Type) extends PlaneIncidence Pt Ln where
  /-- `Btw A B C` : `B` is between `A` and `C`. -/
  Btw : Pt → Pt → Pt → Prop
  /-- `Cong A B C D` : segment `AB` is congruent to segment `CD`. -/
  Cong : Pt → Pt → Pt → Pt → Prop
  /-- `CongA A B C D E F` : angle `ABC` is congruent to angle `DEF`. -/
  CongA : Pt → Pt → Pt → Pt → Pt → Pt → Prop
  -- ===== Group II — order =====
  /-- II.1 : if `B` is between `A` and `C`, the three points are distinct, collinear,
      and `B` is also between `C` and `A`. -/
  II1 : ∀ A B C : Pt, Btw A B C →
        Btw C B A ∧ A ≠ B ∧ B ≠ C ∧ A ≠ C ∧ ∃ l : Ln, On A l ∧ On B l ∧ On C l
  /-- II.2 (a) : between two distinct points there is a third. -/
  II2a : ∀ A C : Pt, A ≠ C → ∃ B : Pt, Btw A B C
  /-- II.2 (b) : every segment can be extended beyond its endpoint. -/
  II2b : ∀ A C : Pt, A ≠ C → ∃ D : Pt, Btw A C D
  /-- II.3 : of three points on a line, at most one lies between the other two. -/
  II3 : ∀ A B C : Pt, Btw A B C → ¬ Btw B A C ∧ ¬ Btw A C B
  /-- II.4 (Pasch) : a line entering a triangle through a side leaves through another side. -/
  II4 : ∀ (A B C : Pt) (l : Ln), (¬ ∃ m : Ln, On A m ∧ On B m ∧ On C m) →
        ¬ On A l → ¬ On B l → ¬ On C l →
        (∃ D : Pt, On D l ∧ Btw A D B) →
        (∃ D : Pt, On D l ∧ Btw A D C) ∨ (∃ D : Pt, On D l ∧ Btw B D C)
  -- ===== Group III — congruence =====
  /-- III.1 : a segment can be laid off on any ray, from its starting point, in
      exactly the sense of `A'X` (existence). -/
  III1 : ∀ A B A' X : Pt, A ≠ B → A' ≠ X →
        ∃ B' : Pt, B' ≠ A' ∧ ¬ Btw B' A' X ∧ (∃ l : Ln, On A' l ∧ On X l ∧ On B' l) ∧
          Cong A B A' B'
  /-- III.2 : congruence of segments is "Euclidean": two segments congruent to a third
      are congruent to each other. -/
  III2 : ∀ A B C D E F : Pt, Cong A B C D → Cong A B E F → Cong C D E F
  /-- every segment is congruent to itself … -/
  III2r : ∀ A B : Pt, Cong A B A B
  /-- … and a segment has no orientation. -/
  III2s : ∀ A B : Pt, Cong A B B A
  /-- III.3 : addition of segments. -/
  III3 : ∀ A B C A' B' C' : Pt, Btw A B C → Btw A' B' C' →
        Cong A B A' B' → Cong B C B' C' → Cong A C A' C'
  /-- III.4 (existence) : an angle can be laid off on a given side of a given ray. -/
  III4a : ∀ (A B C O E S : Pt) (l : Ln),
        (¬ ∃ m : Ln, On A m ∧ On B m ∧ On C m) → On O l → On E l → O ≠ E → ¬ On S l →
        ∃ F : Pt, ¬ On F l ∧ (¬ ∃ X : Pt, On X l ∧ Btw F X S) ∧ CongA A B C E O F
  /-- III.4 (uniqueness) : the second ray is unique. -/
  III4b : ∀ (A B C O E F F' : Pt) (l : Ln),
        (¬ ∃ m : Ln, On A m ∧ On B m ∧ On C m) → On O l → On E l → O ≠ E →
        ¬ On F l → ¬ On F' l → (¬ ∃ X : Pt, On X l ∧ Btw F X F') →
        CongA A B C E O F → CongA A B C E O F' →
        ¬ Btw F O F' ∧ ∃ m : Ln, On O m ∧ On F m ∧ On F' m
  /-- Every angle is congruent to itself. -/
  III4r : ∀ A B C : Pt, (¬ ∃ m : Ln, On A m ∧ On B m ∧ On C m) → CongA A B C A B C
  /-- An angle has no orientation (it is an *unordered* pair of rays). -/
  III4s : ∀ A B C : Pt, (¬ ∃ m : Ln, On A m ∧ On B m ∧ On C m) → CongA A B C C B A
  /-- (Hilbert derives symmetry and transitivity of angle congruence from III.4/III.5;
      here they are assumed to keep the development short.) -/
  III4sym : ∀ A B C D E F : Pt, CongA A B C D E F → CongA D E F A B C
  III4trans : ∀ A B C D E F G H I : Pt,
        CongA A B C D E F → CongA D E F G H I → CongA A B C G H I
  /-- III.5 (SAS) : side–angle–side. -/
  III5 : ∀ A B C A' B' C' : Pt,
        (¬ ∃ m : Ln, On A m ∧ On B m ∧ On C m) →
        (¬ ∃ m : Ln, On A' m ∧ On B' m ∧ On C' m) →
        Cong A B A' B' → Cong A C A' C' → CongA B A C B' A' C' → CongA A B C A' B' C'
  -- ===== Group IV — parallels =====
  /-- IV (Playfair) : through a point off a line there is at most one parallel to it. -/
  IV : ∀ (a : Ln) (P : Pt) (b c : Ln), ¬ On P a → On P b → On P c →
        (¬ ∃ Q : Pt, On Q a ∧ On Q b) → (¬ ∃ Q : Pt, On Q a ∧ On Q c) → b = c

/-- Group V : continuity. -/
class ContinuousHilbertPlane (Pt : Type) (Ln : outParam Type) extends HilbertPlane Pt Ln where
  /-- V.1 (Archimedes) : laying off `CD` repeatedly from `A` along ray `AB` passes `B`. -/
  V1 : ∀ (A B C D : Pt) (P : Nat → Pt), A ≠ B → C ≠ D → P 0 = A →
        (∀ n, Cong (P n) (P (n + 1)) C D) →
        (P 1 ≠ A ∧ ¬ Btw (P 1) A B ∧ ∃ l : Ln, On A l ∧ On B l ∧ On (P 1) l) →
        (∀ n, Btw (P n) (P (n + 1)) (P (n + 2))) →
        ∃ n, Btw A B (P n)
  /-- V.2 (completeness, Dedekind form) : every cut of a line has a boundary point. -/
  V2 : ∀ (l : Ln) (S T : Pt → Prop),
        (∀ P, On P l → S P ∨ T P) → (∀ P, ¬ (S P ∧ T P)) →
        (∃ P, On P l ∧ S P) → (∃ Q, On Q l ∧ T Q) →
        (∀ P P' Q, On P l → On P' l → On Q l → S P → S P' → T Q → ¬ Btw P Q P') →
        (∀ Q Q' P, On Q l → On Q' l → On P l → T Q → T Q' → S P → ¬ Btw Q P Q') →
        ∃ O, On O l ∧ ∀ P Q, On P l → On Q l → S P → T Q → P ≠ O → Q ≠ O → Btw P O Q

/-! ## Theorems -/
section Theorems
variable {Pt Ln : Type} [HilbertPlane Pt Ln]
open HilbertPlane

/-! ### Order -/

theorem btw_symm {A B C : Pt} (h : Btw A B C) : Btw C B A := (II1 A B C h).1

theorem btw_ne_left {A B C : Pt} (h : Btw A B C) : A ≠ B := (II1 A B C h).2.1
theorem btw_ne_right {A B C : Pt} (h : Btw A B C) : B ≠ C := (II1 A B C h).2.2.1
theorem btw_ne_ends {A B C : Pt} (h : Btw A B C) : A ≠ C := (II1 A B C h).2.2.2.1

theorem btw_collinear {A B C : Pt} (h : Btw A B C) : Collinear A B C :=
  (II1 A B C h).2.2.2.2

/-- **Hilbert Theorem (exclusion).** If `B` is between `A` and `C`, no other of the three
points is between the remaining two, in any order of writing. -/
theorem btw_exclusive {A B C : Pt} (h : Btw A B C) :
    ¬ Btw B A C ∧ ¬ Btw A C B ∧ ¬ Btw C A B ∧ ¬ Btw B C A := by
  obtain ⟨h1, h2⟩ := II3 A B C h
  exact ⟨h1, h2, fun h' => h1 (btw_symm h'), fun h' => h2 (btw_symm h')⟩

/-- Every line contains at least three distinct points (I.3 + II.2 + II.1 + I.2). -/
theorem line_has_three_points (l : Ln) :
    ∃ A B C : Pt, A ≠ B ∧ B ≠ C ∧ A ≠ C ∧ On A l ∧ On B l ∧ On C l := by
  obtain ⟨A, B, hAB, hA, hB⟩ := I3a (Pt := Pt) l
  obtain ⟨C, hABC⟩ := II2b A B hAB
  obtain ⟨l', hA', hB', hC'⟩ := btw_collinear hABC
  have hll : l = l' := I2 A B l l' hAB hA hB hA' hB'
  subst hll
  exact ⟨A, B, C, hAB, btw_ne_right hABC, btw_ne_ends hABC, hA, hB, hC'⟩

/-- Between any two points of a line there is a point *of that line*. -/
theorem exists_btw_on_line {A C : Pt} {l : Ln} (hAC : A ≠ C) (hA : On A l) (hC : On C l) :
    ∃ B : Pt, Btw A B C ∧ On B l := by
  obtain ⟨B, hB⟩ := II2a A C hAC
  obtain ⟨l', hA', hB', hC'⟩ := btw_collinear hB
  have hll : l = l' := I2 A C l l' hAC hA hC hA' hC'
  subst hll
  exact ⟨B, hB, hB'⟩

/-! ### Congruence of segments is an equivalence relation -/

theorem cong_refl (A B : Pt) : Cong A B A B := III2r A B

theorem cong_symm {A B C D : Pt} (h : Cong A B C D) : Cong C D A B :=
  III2 A B C D A B h (III2r A B)

theorem cong_trans {A B C D E F : Pt} (h₁ : Cong A B C D) (h₂ : Cong C D E F) :
    Cong A B E F :=
  III2 C D A B E F (cong_symm h₁) h₂

theorem cong_swap_left {A B C D : Pt} (h : Cong A B C D) : Cong B A C D :=
  cong_trans (III2s B A) h

theorem cong_swap_right {A B C D : Pt} (h : Cong A B C D) : Cong A B D C :=
  cong_trans h (III2s C D)

/-! ### Pons asinorum -/

/-- **Pons asinorum (Euclid I.5, via Hilbert's SAS axiom III.5).**
In an isosceles triangle `AB ≡ AC`, the base angles `∠ABC` and `∠ACB` are congruent. -/
theorem pons_asinorum {A B C : Pt} (hnc : ¬ Collinear A B C) (h : Cong A B A C) :
    CongA A B C A C B :=
  III5 A B C A C B hnc (not_collinear_comm23 hnc) h (cong_symm h)
    (III4s B A C (not_collinear_comm12 hnc))

/-! ### Parallels -/

/-- Two lines are parallel if they are distinct and have no common point. -/
def Parallel (a b : Ln) : Prop := a ≠ b ∧ ¬ ∃ P : Pt, On P a ∧ On P b

theorem Parallel.symm {a b : Ln} (h : Parallel (Pt := Pt) a b) : Parallel (Pt := Pt) b a :=
  ⟨fun e => h.1 e.symm, fun ⟨P, hb, ha⟩ => h.2 ⟨P, ha, hb⟩⟩

/-- Playfair's axiom, restated with `Parallel`. -/
theorem parallel_unique {a b c : Ln} {P : Pt} (hP : ¬ On P a)
    (hb : On P b) (hc : On P c)
    (hba : Parallel (Pt := Pt) b a) (hca : Parallel (Pt := Pt) c a) : b = c :=
  IV a P b c hP hb hc (fun ⟨Q, hQa, hQb⟩ => hba.2 ⟨Q, hQb, hQa⟩)
    (fun ⟨Q, hQa, hQc⟩ => hca.2 ⟨Q, hQc, hQa⟩)

/-- **Transitivity of parallelism** (a consequence of the parallel axiom). -/
theorem Parallel.trans {a b c : Ln} (hab : Parallel (Pt := Pt) a b)
    (hbc : Parallel (Pt := Pt) b c) (hac : a ≠ c) : Parallel (Pt := Pt) a c := by
  refine ⟨hac, ?_⟩
  rintro ⟨P, hPa, hPc⟩
  have hPb : ¬ On P b := fun hPb => hab.2 ⟨P, hPa, hPb⟩
  exact hac (parallel_unique hPb hPa hPc hab hbc.symm)

end Theorems

end Hilbert
