import Hilbert.Incidence
import Hilbert.Plane

/-!
# A finite model: the affine plane of order 2, AG(2,2)

4 points `Fin 4`, 6 lines `Fin 6` (every pair of points is a line).
It satisfies I.1–I.3 *and* Playfair's axiom, so those axioms are consistent.
It has no betweenness at all: lines have only 2 points, so II.2 fails, which shows
that Group II does **not** follow from Groups I and IV.
All checks are by `decide` (kernel-verified, no sorry).
-/

namespace Hilbert.Models

/-- The two points of each of the 6 lines. -/
def lineEnds (l : Fin 6) : Fin 4 × Fin 4 :=
  match l.val with
  | 0 => (0, 1) | 1 => (0, 2) | 2 => (0, 3)
  | 3 => (1, 2) | 4 => (1, 3) | _ => (2, 3)

abbrev agOn (p : Fin 4) (l : Fin 6) : Prop :=
  p = (lineEnds l).1 ∨ p = (lineEnds l).2

instance : PlaneIncidence (Fin 4) (Fin 6) where
  On := agOn
  I1 := by decide
  I2 := by decide
  I3a := by decide
  I3b := by decide

/-- Playfair's axiom holds in the strong form: *exactly one* parallel through each point. -/
theorem ag22_playfair :
    ∀ (a : Fin 6) (P : Fin 4), ¬ agOn P a →
      ∃ b : Fin 6, agOn P b ∧ (∀ Q : Fin 4, ¬ (agOn Q a ∧ agOn Q b)) ∧
        ∀ c : Fin 6, agOn P c → (∀ Q : Fin 4, ¬ (agOn Q a ∧ agOn Q c)) → c = b := by
  decide

/-- Hilbert's II.2 fails: no line of AG(2,2) has three distinct points. -/
theorem ag22_no_three_points :
    ∀ l : Fin 6, ¬ ∃ A B C : Fin 4, A ≠ B ∧ B ≠ C ∧ A ≠ C ∧ agOn A l ∧ agOn B l ∧ agOn C l := by
  decide

/-- Consequently AG(2,2) cannot be made into a `HilbertPlane` on these lines:
    `line_has_three_points` (a theorem of Groups I–II) would be violated. -/
theorem ag22_not_hilbert (inst : HilbertPlane (Fin 4) (Fin 6))
    (h : inst.toPlaneIncidence = (inferInstance : PlaneIncidence (Fin 4) (Fin 6))) : False := by
  obtain ⟨A, B, C, hAB, hBC, hAC, hA, hB, hC⟩ :=
    @line_has_three_points (Fin 4) (Fin 6) inst 0
  rw [h] at hA hB hC
  exact ag22_no_three_points 0 ⟨A, B, C, hAB, hBC, hAC, hA, hB, hC⟩

end Hilbert.Models
