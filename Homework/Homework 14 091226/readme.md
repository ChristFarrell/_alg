# [Homework 14](https://github.com/ChristFarrell/_alg/tree/main/Homework/Homework%2014%20091226)
This homework was getting helped by AI Claude for understanding.<br>
AI Claude: https://claude.ai/share/5e5bf498-6581-49c4-a28f-cef64de538cb

On this homework, we explain about the formalization and executable mini projects built in Lean 4 (v4.36.0) with zero external dependencies, for example: Mathlib, sorry, etc. There are two of project. Lambda-lean and Hilbert-lean.

1. Lambda-lean
   Lambda-lean work with this structure:
   - Untyped λ-calculus is a minimalist language using only variables, functions ($\lambda$), and function calls to build numbers, booleans, and recursion from scratch. Instead of variable names
   - de Bruijn indices use numbers (0, 1, ...) to count enclosing $\lambda$ binders outward, making differently named identical functions literally equal (=).
   - A normal-order evaluator simplifies the outermost expressions lazily so recursion (like Y and factorial) terminates cleanly
   - Lean's soundness proofs (step?_sound, normalize_sound) verify at build time that every evaluation step is mathematically legal.

   lake build type-checks all theorems + examples. lake exe lambda runs demo. lake build makes Lean verify every theorem and example, and a wrong one fails the build. lake exe lambda runs Main.lean, which prints the results you saw in the terminal.
   
   | File | Role |
   | :--- | :--- |
   | `Syntax` | The `Term` type, plus `shift`, `subst` and `contract` (the β-step). |
   | `Reduction` | `Step` and `Steps` (one step and many steps), `step?` and `normalize` (the evaluator), and the soundness proofs. |
   | `Church` | Booleans, numbers, arithmetic, pairs, `pred`, `Y` and factorial. This is the file I expanded. |
   | `Main` | The demo program. |

   Result output:
   ```
   succ 2 = 3   (λ.λ.(1 (1 (1 0))))
   2 + 3 = 5   (λ.λ.(1 (1 (1 (1 (1 0))))))
   4 * 5 = 20   (λ.λ.(1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 0)))))))))))))))))))))
   2 ^ 5 = 32   (λ.λ.(1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 0)))))))))))))))))))))))))))))))))
   id = λ.0
   not true = false = 0   (λ.λ.0)
   true and false = false = 0   (λ.λ.0)
   true or false = true   (λ.λ.1)
   isZero 0 = true   (λ.λ.1)
   isZero 3 = false = 0   (λ.λ.0)
   fst (1, 2) = 1   (λ.λ.(1 0))
   snd (1, 2) = 2   (λ.λ.(1 (1 0)))
   pred 5 = 4   (λ.λ.(1 (1 (1 (1 0)))))
   pred 0 = false = 0   (λ.λ.0)
   Y (λ_. 1) = 1   (λ.λ.(1 0))
   5! = 120   (λ.λ.(1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 (1 0)))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))
   omega: no normal form within fuel
   ```

2. Hilbert-lean
   On this lean, is talking about Hilbert's 1899 book rebuilt Euclidean geometry from explicit axioms. Inside of it, each group of axioms is a Lean class: if you supply points and lines that satisfy it, you get all the theorems proved from it. "No sorry" means there are no unfinished proofs.
   * Incidence.lean (Group I, axioms I.1–I.8). These axioms cover points lying on lines and planes. It proves:
      - two distinct lines meet in at most one point;
      - two planes sharing a point share a whole line (Thm 2);
      - a line plus a point off it determines a unique plane (Thm 3);
      - two intersecting lines determine a unique plane (Thm 4).

   * Plane.lean (Groups II–V). These axioms cover:
      - Group II: betweenness ("B is between A and C").
      - Group III: congruence ("same length / same angle").
      - Group IV: parallels (Playfair's axiom).
      - Group V: continuity.

   * HilbertPlane bundles the first of these. ContinuousHilbertPlane adds continuity. It proves:
      - betweenness is symmetric and exclusive;
      - every line has at least 3 points;
      - congruence is an equivalence relation;
      - Pons asinorum: the base angles of an isosceles triangle are equal;
      - Playfair's axiom implies that parallelism is transitive.

   * Models.lean. It builds the smallest example geometry, AG(2,2): 4 points, 6 lines, where every pair of points is a line. It shows:
      - Groups I and IV hold, with Playfair's axiom;
      - no line has three points, so betweenness cannot exist;
      - therefore Group II is independent of I + IV. You cannot prove II from them, because a model satisfying I + IV has no betweenness.

   Not yet proved on this program are Moore's theorem: of three collinear points, one lies between the other two, plane separation: a line splits a plane into two sides, segment ordering, SSS and ASA triangle congruence, and consequences of Archimedes' axiom.

   Result output:
   ```
   (all axioms/theorems are checked at compile time: run `lake build`)

   Model AG(2,2): 4 points, 6 lines, Playfair holds, no betweenness
   line 0: points 0, 1
   line 1: points 0, 2
   line 2: points 0, 3
   line 3: points 1, 2
   line 4: points 1, 3
   line 5: points 2, 3

   Parallel classes: {0-1 | 2-3}, {0-2 | 1-3}, {0-3 | 1-2}
   ```