# Hilbert (Lean 4 mini project, v2)

Hilbert's *Grundlagen der Geometrie*: axioms as type classes + theorems proved from them.
No Mathlib, no `sorry`. Lean v4.36.0.

    lake build        # kernel-checks every theorem
    lake exe hilbert  # prints the AG(2,2) model

| File | Content |
|---|---|
| `Hilbert/Incidence.lean` | Group I (I.1–I.8). Theorems: lines meet ≤ once, two planes share a line (Thm 2), line+point → unique plane (Thm 3), two intersecting lines → unique plane (Thm 4) |
| `Hilbert/Plane.lean` | Groups II–V as `HilbertPlane` / `ContinuousHilbertPlane`. Theorems: betweenness symmetry/exclusion, every line has ≥3 points, congruence is an equivalence, **Pons asinorum**, Playfair ⇒ parallelism is transitive |
| `Hilbert/Models.lean` | AG(2,2) model: I + IV consistent, and II is independent of I + IV |

Not yet proved (next steps): "of three collinear points one lies between" (Moore), plane separation,
segment ordering, SSS/ASA, Archimedes ⇒ results.
Deviation from Hilbert: symmetry/transitivity of angle congruence (`III4sym`, `III4trans`) are assumed.
