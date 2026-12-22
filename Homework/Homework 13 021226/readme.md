# [Homework 13](https://github.com/ChristFarrell/_alg/tree/main/Homework/Homework%2013%20021226)

This homework was getting helped by AI OpenCode for understanding.<br> 

On this homework, we demonstrate formal theorem proving in Lean 4 using the lightweight minilib library. Lean 4 is a proof assistant and programming language that verifies mathematical correctness at compile time. Instead of running code to print an output, we encode theorems as types and proofs as code, if the file compiles with zero errors, the proof is guaranteed to be logically sound.<Br>

By encoding mathematical statements across logic, algebra, calculus, geometry, and probability as compile-time assertions alongside `#print axioms` dependency audits, we verify mathematical correctness directly through compilation.

1. How to Read the Code in Homework13.lean
   Each `example` block in Lean 4 is structured like a mathematical sentence: **"Given A, B holds, proved by C."**

   ```lean
   example (parameters : Type) : Statement_To_Prove := Proof_Or_Lemma
   ```
   
   Before reading through each section, familiarize yourself with these common symbols:
   * `:` is read as **"has type"** or **"is"** (e.g., `n : Nat` means "$n$ is a natural number").
   * `→` is read as **"if ... then ..."** (implication).
   * `↔` is read as **"if and only if"** (equivalence).
   * `∀` is read as **"for all"** (universal quantifier).
   * `∃` is read as **"there exists"** (existential quantifier).
   * `¬` is read as **"not"** / negation.
   * `∧` is read as **"and"** (conjunction).
   * `∨` is read as **"or"** (disjunction).
   * `∣` is read as **"divides"** (e.g., `p ∣ a` means $p$ divides $a$).
   * `:=` is read as **"is proved by..."** (separates the goal on the left from the proof on the right).

2. Section-by-Section Explanation<br>
   Section 1: Logic (Homework13.Logic)
   | Code / Statement | Explanation |
   | :--- | :--- |
   | `example (P : Prop) : P ∨ ¬ P := em P` | Any statement is either true or false. |
   | `example : ¬ ¬ (2 + 2 = 4) → (2 + 2 = 4) := dne` | Two negatives cancel out ("not false" means "true"). |
   | `example (h : (1 : Nat) = 2 → (3 : Nat) = 4) : ¬ (3 = 4) → ¬ (1 = 2) := contraposition h` | If "A implies B" is true, then "not B implies not A" is also true. |
   <br>

   Section 2: Sets & Functions (Homework13.Sets). In Lean, sets are represented as predicates (membership conditions).
   | Code / Statement | Explanation |
   | :--- | :--- |
   | `def evens : Set Nat := fun n => n % 2 = 0` | Defines "even numbers" as any number divisible by 2 with 0 remainder. |
   | `example : 4 ∈ evens := rfl` | Proves 4 is even simply by letting Lean calculate $4 \pmod 2 = 0$. |
   | `example (f : Nat → Set Nat) : ¬ Function.Surjective f := Fn.cantor f` | Proves there are strictly more subsets of numbers than there are numbers (Cantor's theorem). |
   <br>

   Section 3: Algebra (Homework13.Algebra). This section demonstrates how to build an algebraic structure (a `Group`) from scratch with two elements (`e` and `a`), and then apply general group theorems to it.
   | Code / Statement | Explanation |
   | :--- | :--- |
   | `mul_assoc := by intro x y z; cases x <;> cases y <;> cases z <;> rfl` | Creates a tiny 2-element math system (e and a) and proves it follows basic group rules by checking every combination. |
   | `example : a * Group.inv a = e := Group.mul_right_inv a` | Uses a built-in rule to show an element times its inverse equals the identity (e). |
   <br>

   Section 4: Number Theory (`Homework13.NumberTheory`)
   | Code / Statement | Explanation |
   | :--- | :--- |
   | `example (p a : Nat) (hp : Minilib.NumberTheory.Prime p) : (p : Int) ∣ (a : Int) ^ p - a := Minilib.NumberTheory.fermat_little hp a` | If $p$ is prime, $p$ always divides $a^p - a$ evenly (Fermat's Little Theorem). |
   <br>

   Sections 5 & 6: Real Numbers, Calculus, & Series (`Real` & `Series`)
   | Code / Statement | Explanation |
   | :--- | :--- |
   | `example (a b : Real) : abs (a + b) ≤ abs a + abs b := abs_triangle a b` | The triangle inequality: adding two numbers and taking the absolute value is never larger than adding their individual absolute values. |
   | `example : ∃ L : Real, Ring.sq L = 2 := sqrt2_exists` | There exists a real number $L$ such that $L^2 = 2$ (proving $\sqrt{2}$ exists in the real numbers). |
   | `example : SeqTendsTo (fun n => Field.inv (natCast n + 1)) 0 := seq_inv_nat` | The sequence $\frac{1}{n+1}$ converges to $0$. |
   | `example : ¬ ∃ S, HasSum harm S := harmonic_diverges` | Adding $1 + \frac{1}{2} + \frac{1}{3} + \dots$ forever grows to infinity (it never settles on a finite total). |
   <br>

   Sections 7, 8, & 9: Geometry, Probability, & Complex Numbers
   | Topic | Explanation |
   | :--- | :--- |
   | **Geometry** | Proves $a^2 + b^2 = c^2$ and the Law of Cosines using 2D point coordinates. |
   | **Probability** | Proves basic probability rules: $P(\text{not } S) = 1 - P(S)$ and Bayes' theorem.
   |**Numbers** | Proves $i^2 = -1$ and that every quadratic equation has a solution using complex numbers. |
   <br>

   Sections 10: Axiom audit<br>
   An axiom is like a "fundamental rule that is accepted as true from the outset, without the need for further proof." When we use a formula in Lean (such as the Pythagorean theorem or Fermat's theorem), Lean traces it back through the formulas from which it is derived until it reaches the most basic rules—the axioms.<br>

   The `#print axioms` command at the very bottom of your file functions much like an "ingredient list" on food packaging:
   - "To prove this formula X, what fundamental rules is Lean using behind the scenes?"
   - It also serves as a safeguard against "cheating"—if someone uses the keyword `sorry` to bypass a formal proof, it will be exposed, as `sorryAx` will appear in the resulting list.
   Essentially, this point shows that every mathematical formula has a different "foundation".

   | Command in Code | Output in Side Panel | Plain-English Explanation |
   | :--- | :--- | :--- |
   | `#print axioms Minilib.em` | `[Minilib.em]` | The "True or False" rule itself is a foundational rule, so it needs no other ingredients. |
   | `#print axioms Minilib.Fn.cantor` | `[Minilib.em]` | The proof of Cantor's theorem (sets) only needs 1 foundational rule: True/False logic (`Minilib.em`). |
   | `#print axioms Minilib.NumberTheory.fermat_little` | `[propext, Classical.choice, Quot.sound]` | The proof of Fermat's Little Theorem (number theory) only needs Lean's 3 built-in rules—no extra assumptions at all. |
   | `#print axioms Minilib.RealAnalysis.IVT` | `[..., Minilib.Real, Minilib.completeness, ...]` | Because this theorem deals with real-number calculus/graphs, it automatically relies on the foundational rules defining real numbers (`Minilib.Real`). |
   | `#print axioms Minilib.Complex.quadratic_has_root` | `[..., Minilib.Real, Minilib.completeness, ...]` | Complex numbers ($a + bi$) are built from pairs of real numbers, so this also relies on the foundational rules for real numbers. |