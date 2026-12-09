import LambdaCalculus.Syntax

namespace LC
open Term

/-- One-step β-reduction as a relation (anywhere in the term). -/
inductive Step : Term → Term → Prop where
  | beta (b a : Term) : Step (app (lam b) a) (contract b a)
  | appL {f f' : Term} (a : Term) : Step f f' → Step (app f a) (app f' a)
  | appR (f : Term) {a a' : Term} : Step a a' → Step (app f a) (app f a')
  | lam {b b' : Term} : Step b b' → Step (lam b) (lam b')

/-- Many steps (reflexive-transitive closure). -/
inductive Steps : Term → Term → Prop where
  | refl (t : Term) : Steps t t
  | head {a b c : Term} : Step a b → Steps b c → Steps a c

theorem Steps.trans {a b c : Term} (h₁ : Steps a b) (h₂ : Steps b c) : Steps a c := by
  induction h₁ with
  | refl _ => exact h₂
  | head s _ ih => exact Steps.head s (ih h₂)

/-- Normal-order (leftmost-outermost) single step, as a function. -/
def step? : Term → Option Term
  | var _ => none
  | lam b => (step? b).map lam
  | app (lam b) a => some (contract b a)
  | app (var k) a => (step? a).map (app (var k))
  | app (app f g) a =>
      match step? (app f g) with
      | some f' => some (app f' a)
      | none => (step? a).map (app (app f g))

/-- The evaluator is sound w.r.t. the `Step` relation. -/
theorem step?_sound : ∀ (t t' : Term), step? t = some t' → Step t t'
  | var _, _, h => by simp [step?] at h
  | lam b, t', h => by
      cases hb : step? b with
      | none => simp [step?, hb] at h
      | some b' =>
          simp [step?, hb] at h
          subst h
          exact Step.lam (step?_sound b b' hb)
  | app (lam b) a, t', h => by
      simp [step?] at h
      subst h
      exact Step.beta b a
  | app (var k) a, t', h => by
      cases ha : step? a with
      | none => simp [step?, ha] at h
      | some a' =>
          simp [step?, ha] at h
          subst h
          exact Step.appR _ (step?_sound a a' ha)
  | app (app f g) a, t', h => by
      cases hf : step? (app f g) with
      | some f' =>
          simp [step?, hf] at h
          subst h
          exact Step.appL _ (step?_sound _ f' hf)
      | none =>
          cases ha : step? a with
          | none => simp [step?, hf, ha] at h
          | some a' =>
              simp [step?, hf, ha] at h
              subst h
              exact Step.appR _ (step?_sound a a' ha)

/-- Fuel-bounded normalisation: `none` = out of fuel (maybe diverges). -/
def normalize : Nat → Term → Option Term
  | 0, t => if (step? t).isNone then some t else none
  | n + 1, t =>
      match step? t with
      | none => some t
      | some t' => normalize n t'

/-- If `normalize` returns `t'`, then `t ⟶* t'`. -/
theorem normalize_sound : ∀ (n : Nat) (t t' : Term),
    normalize n t = some t' → Steps t t'
  | 0, t, t', h => by
      simp only [normalize] at h
      split at h
      · cases h; exact Steps.refl _
      · cases h
  | n + 1, t, t', h => by
      simp only [normalize] at h
      cases hs : step? t with
      | none => simp [hs] at h; subst h; exact Steps.refl _
      | some s =>
          simp [hs] at h
          exact Steps.head (step?_sound t s hs) (normalize_sound n s t' h)

end LC
