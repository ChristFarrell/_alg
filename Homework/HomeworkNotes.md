# NOTES

## [Homework 1](https://github.com/ChristFarrell/_alg/tree/main/Homework/Homework%201%20090926)

This homework was getting helped by AI for help understanding.<br>

On this homework, we asked to do some comparison of four methods for calculating 2ⁿ and test the execution efficiency of each method when we put n value = 100.

| Mode | Logic | Time Complexity |
|---|---|---|
| Mode 1 | `return 2**n` | O(1) (Python's built-in large-integer exponentiation; while technically involving O(n) bitwise operations, it is treated as a constant-time operation from the user's perspective) |
| Mode 2a | `power2n(n-1) + power2n(n-1)` | O(2ⁿ): Each recursive level generates two sub-calls; the call tree grows exponentially |
| Mode 2b | `2 * power2n(n-1)` | O(n): Only one recursive call per level; the number of calls grows linearly |
| Mode 3 | Recursion + Memoization | O(n): Uses a dictionary to cache previously calculated values, avoiding redundant calculations |

1. Method 1 — 2**n
   ```
   def power2n_1(n):
        return 2 ** n
   ```
   The first method does not use recursion; instead, it utilizes Python's built-in system, which is pre-programmed and detected via (**).
   
2. Method 2a — power2n_2a(n - 1) + power2n_2a(n - 1)
   ```
   def power2n_2a(n):
    if n == 0:
        return 1
    return power2n_2a(n - 1) + power2n_2a(n - 1)
   ```
   This function calls power2n_2a(n - 1) twice, resulting in redundant computation. Every time n increases by 1, the amount of work doubles. For easy example, the recursion tree for n = 3 shows 8 calls to p(0).
   ```
                       power2n_2a(3)
                   /             \
          power2n_2a(2)         power2n_2a(2)
          /         \            /         \
   power2n_2a(1)  power2n_2a(1) power2n_2a(1) power2n_2a(1)
     /    \          /    \        /    \        /    \
   p(0)  p(0)      p(0)  p(0)    p(0)  p(0)    p(0)  p(0)
   ```

3. Method 2b — 2 * power2n(n-1)
   ```
   def power2n_2b(n):
    if n == 0:
        return 1
    return 2 * power2n_2b(n - 1)
   ```
   Each call invokes itself only once. So, for n=100, the total number of function calls is 100 (linear, O(n)). Naturally, it is fast.
   ```
   power2n_2b(100)
   -> 2 * power2n_2b(99)
        -> 2 * power2n_2b(98)
              -> ...
                    -> 2 * power2n_2b(0)  → return 1
   ```

4. Method 3 - Recursion and Memoization
   ```
   _table = {0: 1}

   def power2n_3(n):
    if n in _table:
        return _table[n]
    result = 2 * power2n_3(n - 1)
    _table[n] = result
    return result
   ```
   The logic is exactly the same as in 2b (one recursive call per step), with the addition of a check to see if `n` is in `_table`. Every calculated result is immediately stored, so the code does not need to recompute it if the same value of `n` is provided.

Result
```
============================================================
Summary of Results
============================================================
Method                                   Status         Time / Note
------------------------------------------------------------
Method 1 (2**n)                          Success        0.000006 sec
Method 2a (power2n(n-1)+power2n(n-1))    Failed/Timeout 10.000054 sec
Method 2b (2*power2n(n-1))               Success        0.000029 sec
Method 3 (recursion + memoization)       Success        0.000076 sec
```

## [Homework 2](https://github.com/ChristFarrell/_alg/tree/main/Homework/Homework%202%20160926)

This homework was getting helped by AI for help understanding.<br>

On this homework, we asked to solves and verifies four recurrence relations that commonly appear when analyzing the time complexity of recursive algorithms. There was four recurrences from this program

| # | Recurrence | Base case | Closed-form formula | Big-O |
|---|---|---|---|---|
| 1 | `T(n) = T(n-1) + 8` | `T(1) = 1` | `T(n) = 8n - 7` | O(n) |
| 2 | `T(n) = 2·T(n-1) + 9` | `T(1) = 1` | `T(n) = 10·2^(n-1) - 9` | O(2ⁿ) |
| 3 | `T(n) = 2·T(n/2) + 1` | `T(1) = 1` | `T(n) = 2n - 1` | O(n) |
| 4 | `T(n) = T(n/2) + 1` | `T(1) = 1` | `T(n) = 1 + log₂n` | O(log n) |

1. O(n)
   ```python
   def T1_recursive(n):
       if n in _memo1:
           return _memo1[n]
      result = T1_recursive(n - 1) + 8
      _memo1[n] = result
      return result
   ```
   Each call reduces `n` by 1 and adds a constant (8). Solving the recurrence by unrolling it gives `T(n) = T(1) + 8(n-1) = 8n - 7`. Growth is proportional to `n` — linear.

2. O(2ⁿ)
   ```python
   def T2_recursive(n):
       if n in _memo2:
           return _memo2[n]
      result = 2 * T2_recursive(n - 1) + 9
      _memo2[n] = result
      return result
   ```
   At each step, the task size decreases by only 1 (n-1), yet the function is called twice. Consequently, the number of branches keeps doubling as the recursion proceeds, causing the total number of calls to explode to 2ⁿ.

3. O(n)
   ```python
   def T3_recursive(n):
      if n in _memo3:
           return _memo3[n]
     result = 2 * T3_recursive(n // 2) + 1
     _memo3[n] = result
     return result
   ```
   The concept is similar to number 2, but the task is split in half (n/2) rather than simply reduced by 1. Consequently, although the process branches twofold, the size of the task in each branch is also halved.

4. O(log n)
   ```python
   def T4_recursive(n):
    if n in _memo4:
        return _memo4[n]
    result = T4_recursive(n // 2) + 1
    _memo4[n] = result
    return result
   ```
   Each call halves the problem size and adds only a constant amount of work (no doubling). Since halving `n` repeatedly takes `log₂(n)` steps to reach the base case, `T(n) = 1 + log₂(n)`

Result
The final block in `main()` prints all four recurrences' results for the same small set of `n` values (1, 2, 4, 8, 16), making the difference in growth rate directly visible. Even though `n` only grows from 1 to 16 (a 16x increase), #2's result grows to over 327,000, while #4 only grows from 1 to 5:
```
======================================================================
Side-by-side growth comparison (same n for all four)
======================================================================
     n      #1 O(n)          #2 O(2^n)      #3 O(n)    #4 O(log n)
----------------------------------------------------------------------
     1            1                  1            1              1
     2            9                 11            3              2
     4           25                 71            7              3
     8           57               1271           15              4
    16          121             327671           31              5
```
 
# [Homework 3](https://github.com/ChristFarrell/_alg/blob/main/Homework/Homework%203%20230926/SAT.py)

This homework was getting helped by AI Opencode for understanding.<br>

On this homework, we asked to solves SAT for Boolean formulas. It uses Truth Table Generation to exhaustively test all $2^n$ possible truth assignments for $n$ boolean variables and checks if at least one assignment satisfies the formula.

1. Combinations Generation
   ```python
   itertools.product([True, False], repeat=n)
   ```
   Generates the complete search space of $2^n$ combinations (0s and 1s) systematically. For 3 variables ($A, B, C$), it generates $2^3 = 8$ combinations.

2. Environment Mapping
   ```python
   env = dict(zip(variables, values))
   ```
   Maps variable names dynamically to their boolean assignment (e.g., {'A': True, 'B': False, 'C': True}).

3. Calculation of Formula
   We remember the concept rule of truth table.
   | Math Symbol | Operator Name | Formula in Python | 1 Condition |
   |---|---|---|---|
   | v | OR | A or B | It has a value of 1 if at least one of the variables has a value of 1 |
   | ^ | AND | clause1 and clause2 | Values ​​1 if ALL clauses value 1 at once |
   | ~ | NOT | not A | Inverting the value: if A=0, it becomes 1; if A=1, it becomes 0. |

4. Result
   ```
   Find solution of SAT for formula: (A v B) ^ (~A v C) ^ (~B v ~C)

   ┌───┬───┬───┬──────────┐
   │ A │ B │ C │  Result  │
   ├───┼───┼───┼──────────┤
   │ 1 │ 1 │ 1 │    0     │
   │ 1 │ 1 │ 0 │    0     │
   │ 1 │ 0 │ 1 │ 1 (SAT)  │
   │ 1 │ 0 │ 0 │    0     │
   │ 0 │ 1 │ 1 │    0     │
   │ 0 │ 1 │ 0 │ 1 (SAT)  │
   │ 0 │ 0 │ 1 │    0     │
   │ 0 │ 0 │ 0 │    0     │
   └───┴───┴───┴──────────┘

   Result: SATISFIABLE (2 solutions found)
   └─> A=1, B=0, C=1
   └─> A=0, B=1, C=0

   Find solution of SAT for formula: (A v B) ^ (~A v C) ^ (~B v C)

   ┌───┬───┬───┬──────────┐
   │ A │ B │ C │  Result  │
   ├───┼───┼───┼──────────┤
   │ 1 │ 1 │ 1 │ 1 (SAT)  │
   │ 1 │ 1 │ 0 │    0     │
   │ 1 │ 0 │ 1 │ 1 (SAT)  │
   │ 1 │ 0 │ 0 │    0     │
   │ 0 │ 1 │ 1 │ 1 (SAT)  │
   │ 0 │ 1 │ 0 │    0     │
   │ 0 │ 0 │ 1 │    0     │
   │ 0 │ 0 │ 0 │    0     │
   └───┴───┴───┴──────────┘

   Result: SATISFIABLE (3 solutions found)
   └─> A=1, B=1, C=1
   └─> A=1, B=0, C=1
   └─> A=0, B=1, C=1
   ```

# [Homework 4](https://github.com/ChristFarrell/_alg/tree/main/Homework/Homework%204%20300926)

This homework was getting helped by AI Gemini for understanding.<br>
AI Gemini: https://share.gemini.google/T74Hwf3agvLY 

On the first homework, we asked to solves iterative method. The way to solve it is by repeating the steps one by one to gradually approach the correct answer. specifically, we use the Gradient Descent algorithm on the equation $$f(x) = x^4 - 3x^3 + 2$$.
It is designed to find the local minimum of a mathematical function by iteratively moving in the direction of steepest descent.<br>

The algorithm work with some step during the code:
```python
gradient = df(x) 
new_x = x - (learning_rate * gradient)
change = abs(new_x - x)
```
1. Calculate the Gradient: At the current position $x$, calculate the slope using the derivative $f'(x)$.
2. Take a Step: Move in the opposite direction of the slope. If the slope is positive (uphill), subtract from $x$ to move left. If the slope is negative, add to $x$ to move right.
3. Check for Convergence: Measure how much $x$ changed during this step. If the change is incredibly small, the algorithm has reached the bottom of the curve and can stop.

At the end, the result of equation was printed:
```
==================================================
 ALGORITHM 1: GRADIENT DESCENT
==================================================
Iteration 01: x = 2.880000 | Change = 1.120000
Iteration 02: x = 2.670981 | Change = 0.209019
Iteration 03: x = 2.550848 | Change = 0.120134
Iteration 04: x = 2.472545 | Change = 0.078302
Iteration 05: x = 2.418124 | Change = 0.054421
Iteration 06: x = 2.378801 | Change = 0.039323
Iteration 07: x = 2.349647 | Change = 0.029154
Iteration 08: x = 2.327642 | Change = 0.022005
Iteration 09: x = 2.310816 | Change = 0.016826
Iteration 10: x = 2.297826 | Change = 0.012990
Iteration 11: x = 2.287725 | Change = 0.010101
Iteration 12: x = 2.279827 | Change = 0.007898
Iteration 13: x = 2.273626 | Change = 0.006201
Iteration 14: x = 2.268741 | Change = 0.004885
Iteration 15: x = 2.264882 | Change = 0.003858
Iteration 16: x = 2.261829 | Change = 0.003054
Iteration 17: x = 2.259408 | Change = 0.002421
Iteration 18: x = 2.257487 | Change = 0.001921
Iteration 19: x = 2.255961 | Change = 0.001526
Iteration 20: x = 2.254747 | Change = 0.001213
```

We also use the Newton's method for optimization is a second-order algorithm that aims to find the stationary point of a function by seeking the root of its first derivative ($f'(x) = 0$). We take of equation $$f''(x) = 12x^2 - 18x$$ (second derivative from main equation)
```python

for i in range(max_iterations):
    first_deriv = df(x_nt)
    second_deriv = ddf(x_nt)
    
    if second_deriv == 0:
        print("Error: Second derivative is zero, cannot divide.")
        break
        
    # Newton's method calculates its own perfect step size using the second derivative
    x_new = x_nt - (first_deriv / second_deriv)
    
    change = abs(x_new - x_nt)
    x_nt = x_new
    
    print(f"Iteration {i+1:02d}: x = {x_nt:.6f} | Change = {change:.6f}")
    
    if change < tolerance:
        print("--> Newton's Method converged!\n")
        break
```
1. The program begins the search from the point $x = 4.0$. This figure will serve as the base value for the first iteration's calculation.
2. A program to calculate the first and second derivatives.
3. Using Newton's formula, the result of dividing the first derivative by the second derivative automatically serves as the step size. The old $x$ value is reduced by this quotient to obtain the new $x$ point (x_new).
4. `change = abs(x_new - x_nt)`: The program calculates the absolute distance between the newly obtained $x$ value and the previous $x$ value. This `change` value is used to assess the significance of the shift that has occurred. 
5. `x_nt = x_new`: The value of the variable $x$ is updated to the new $x$ value so that it can be used for calculations in the next iteration.
6. Evaluation stop condition.

At the end, the result of equation was printed:
```
==================================================
 ALGORITHM 2: NEWTON'S METHOD FOR OPTIMIZATION
==================================================
Iteration 01: x = 3.066667 | Change = 0.933333
Iteration 02: x = 2.533806 | Change = 0.532861
Iteration 03: x = 2.301941 | Change = 0.231865
Iteration 04: x = 2.252243 | Change = 0.049699
Iteration 05: x = 2.250004 | Change = 0.002238
Iteration 06: x = 2.250000 | Change = 0.000004
--> Newton's Method converged!
```
In conclusion, Newton's Method is far smarter and more efficient, as it can account for the graph's "curvature" to calculate the perfect step size, whereas Gradient Descent still takes a long time to reach the same point.

On the second homework, there explain more variation of iterative method. At the end it shows of sophisticated algorithms from various fields are built upon the exact same basic framework: Guess ➔ Update ➔ Check for stability (convergence) ➔ Repeat.<br>

At first, the program work in (generic_iterator). This framework requires only three things to work:
```python
def generic_iterator(transition_func, is_converged, initial_state, max_iter=1000):
    """
    通用迭代法框架
    :param transition_func: 狀態推進函數 g(state) -> next_state
    :param is_converged: 終止/收斂判定函數 is_converged(state, next_state, iteration) -> bool
    :param initial_state: 初始狀態（純量、向量、矩陣或 Tuple）
    :return: 最終狀態, 實際迭代次數
    """
    state = initial_state
    
    for iteration in range(max_iter):
        next_state = transition_func(state)
        
        if is_converged(state, next_state, iteration):
            return next_state, iteration + 1
            
        state = next_state
        
    print("  [警告] 達到最大迭代次數仍未完全收斂")
    return state, max_iter
```
- initial_state: An initial guess.
- transition_func: A formula for taking a new step (refining the guess).
- is_converged: A stopping rule (determining when the guess is considered accurate or no longer changing).

The second part of the code demonstrates that the abstract framework described above can be used to implement nine well-known algorithms with widely varying functions:
| | Algorithm Name | What it Solves (The Problem) | 
| :--- | :--- | :--- | 
| **1** | Fixed-Point Iteration | Finds a point where the input of a function exactly equals its output ($x = g(x)$). | 
| **2** | Newton's Method | Finds the roots (zeroes) of a mathematical function (e.g., finding where $x^2 - 4 = 0$). | 
| **3** | Gauss-Seidel | Solves large, complex systems of linear equations (finding variables in $Ax = b$) step-by-step. | 
| **4** | Power Iteration | Finds the dominant (largest) eigenvalue and its corresponding eigenvector of a matrix. | 
| **5** | QR Algorithm | Calculates *all* the eigenvalues of a matrix simultaneously. | 
| **6** | Runge-Kutta (RK4) | Solves Ordinary Differential Equations (ODEs) to predict how a system changes over time. | 
| **7** | PageRank | Calculates the relative importance of nodes in a network based on the links connecting them. | 
| **8** | K-Means Clustering | Groups unlabelled data points into *K* distinct clusters based on their distance from a center point. |  
| **9** | EM Algorithm| Estimates hidden or missing parameters in a statistical model (like guessing the bias of two mixed-up coins). |

1. Fixed Point Iteration
   A pure mathematical algorithm for finding a point where the input value equals the output value (a fixed point).
   ```
   --- 1. 二維不動點迭代法 (Fixed-Point Iteration) ---
   結果: [0.24138  0.896552] (耗時 23 次迭代)
   ```

2. Newton's Method
   A lightning-fast method for finding the roots of mathematical equations (where the graph intersects zero).
   ```
   --- 2. 牛頓法求根 (Newton's Method: x^2 - 4 = 0) ---
   結果: 根 x = 2.000000 (耗時 5 次迭代)
   ```

3. Gauss-Seidel
   A method computers use to solve complex systems of linear equations (such as finding the values ​​of x, y, and z across multiple equations).
   ```
   --- 3. 高斯-賽得爾法 (Gauss-Seidel Linear Solver) ---
   結果: x = [2.25 2.   3.75] (耗時 9 次迭代)
   ```

4. Power Iteration
   A linear algebra algorithm used to find the most dominant vector direction (eigenvector/eigenvalue) of a matrix.
   ```
   --- 4. 冪次迭代法 (Power Iteration: SVD / 主特徵向量) ---
   結果: 最大特徵值 = 4.721570 (耗時 17 次迭代)
   ```

5. QR Algorithm
   A more advanced version of Power Iteration used to find all eigenvalues.
   ```
   --- 5. QR 演算法 (QR Algorithm: 計算所有特徵值) ---
   結果: 所有特徵值 = [5.732051 2.267949 1.      ] (耗時 19 次迭代)
   ```

6. Runge-Kutta (RK4)
   An algorithm used in physics engines for games or weather simulations to predict movement over time (solving differential equations).
   ```
   --- 6. 龍格-庫塔法 (RK4 ODE Solver: dy/dt = y - t + 1) ---
   結果: 於 t = 2.0 時, y = 9.388889 (耗時 10 步)
   ```

7. PageRank
   The legendary algorithm that made Google wealthy; it determines the importance of a webpage based on the number of links pointing to it.
   ```
   --- 7. PageRank (Power Iteration 隨機衝浪者模型) ---
   結果: 網頁權重分佈 = [0.3246 0.2251 0.2251 0.2251] (耗時 15 次迭代)
   ```

8. K-Means
   A machine learning algorithm for clustering data (e.g., grouping customers based on their shopping habits).
   ```
   --- 8. K-Means 聚類 (Hard EM 演算法) ---
   結果: 最終分群中心 = 
   [[-2.1143 -2.128 ]
    [ 1.826   1.7977]] (耗時 4 次迭代)

   ```

9. EM Algorithm (Expectation-Maximization)
   A clever statistical algorithm for estimating probabilities when data is incomplete (for instance, estimating the probability of getting heads or tails when using two mixed-up coins).
   ```
   --- 9. EM 演算法 (Two-Coin Problem 潛在變數估計) ---
   結果: 估計硬幣機率 Theta_A = 0.7968, Theta_B = 0.5196 (耗時 16 次迭代)
   ```

# [Homework 5](https://github.com/ChristFarrell/_alg/tree/main/Homework/Homework%205%20071026)

This homework was getting helped by AI Gemini for understanding.<br>
AI Gemini: https://share.gemini.google/dEAhx6n5rP3z

On the first homework, we asked to finish The Tower of Hanoi using recursion. The rules are:<br>
1. Only one disk can be moved at a time.
2. Each move involves removing the top disc from one of the poles.
3. A larger plate cannot be placed on top of a smaller plate.

The formula for the minimum number of steps for n the disc is: $2^n - 1$

At the end, the result was printed:
```
=== Tower of Hanoi with (3 plates) ===
Move the disc from Pole A to Pole C using Pole B

Move disk 1 from A to C
Move disk 2 from A to B
Move disk 1 from C to B
Move disk 3 from A to C
Move disk 1 from B to A
Move disk 2 from B to C
Move disk 1 from A to C

Finish on 7 step recursion!
```

Now after we finishing using recursion, we now use iterative. The main program itself:
1. Which disk moves, where The disk that needs to move at step $i$ corresponds directly to the position of the lowest set bit (rightmost 1) in the binary representation of $i$.
2. Where the disk moves, each disk cycles through the pegs in a fixed direction. 
   - Odd Disks (1, 3, 5...): Always move forward along the pegs ($A \rightarrow B \rightarrow C \rightarrow A$).
   - Even Disks (2, 4, 6...): Always move backward along the pegs ($A \rightarrow C \rightarrow B \rightarrow A$).

During the code itself, It have some part of rules:
1. Total moves & Parity Adjustment
   ```python
   total_moves = (1 << n) - 1  # Equivalent to 2^n - 1

   if n % 2 == 0:
      pegs = [source, auxiliary, target]
   else:
      pegs = [source, target, auxiliary]
   ```
   - 1 << nuses bit-shifting to calculate$2^n$efficiently.
   - Parity Adjustment: If the total number of disks $n$ is even, swapping target and auxiliary in the pegs list ensures the largest disk lands on the correct target peg at the final move.

2. Tracking disk positions
   ```python
   disk_pos = [0] * (n + 1)
   ```

3. Find out which disc is moving
   ```python
   for i in range(1, total_moves + 1):
      disk = (i & -i).bit_length()
   ```
   - (i & -i): Uses bitwise AND with standard Two's Complement arithmetic to isolate the lowest set bit of $i$. For example in (Step $i$ = 2), Binary of 2 is 010. 1. The lowest bit is in the 2nd position. So, disk = 2.

4. Calculate the displacement of the pole
   ```python
   from_idx = disk_pos[disk]

   if disk % 2 == 1:
      to_idx = (from_idx + 1) % 3  
   else:
      to_idx = (from_idx + 2) % 3 

   disk_pos[disk] = to_idx
   ```
   - Initial Location (from_idx): Disc 2 is currently on the Pole 0 (Pole A).
   - Odd/Even Check: disk = 2 is Even.
   - Calculate the Goal Post (to_idx), where: `to_idx = (0 + 2) % 3 = 2` (B pole)
   - Result: Disc 2 is updated to position 2(Pole B). Output: Move disk 2 from A to B.

At the end, the result was printed:
```
=== Tower of Hanoi with (3 plates) ===
Move the disc from Pole A to Pole C using Pole B

Move disk 1 from A to C
Move disk 2 from A to B
Move disk 1 from C to B
Move disk 3 from A to C
Move disk 1 from B to A
Move disk 2 from B to C
Move disk 1 from A to C

Finish on 7 step iteration!
```

On second homework, we asked to finish symbolic differentiation. It is a computational method for automatically deriving mathematical functions by applying pure calculus rules to an Abstract Syntax Tree (AST) data structure in the form of a Tuple/List. Applied Mathematical Rules are constants, target variables, addition/subtraction, multiplication, differentiation, exponents, trigonometric functions, and the chain rule are fundamental concepts in symbolic calculus.

There are 6 Calculus Differentiation RUles Applied
1. Constant Rule<br>
$\frac{d}{dx}\left(c\right) = 0$
2. Power Rule <br>
$\frac{d}{dx}\left(u^{n}\right) = n\,u^{\,n-1}\,u'$
3. Sum & Difference Rule <br>
$(f \pm g)' = f' \pm g'$
4. Product Rule <br>
$(u \cdot v)' = u'v + uv'$
5. Quotient Rule <br>
$\left(\frac{u}{v}\right)' = \frac{u'v - uv'}{v^{2}}$
6. Chain Rule <br>
$\big(f(u)\big)' = f'(u)\cdot u',\quad \text{e.g. } \frac{d}{dx}\sin(u)=\cos(u)\,u'$

THe main component of code are:
1. sym_diff(expr, var): A primary recursive function that breaks down complex expressions into smaller sub-expressions and then applies differentiation rules based on the operators involved.

2. _smart_binop(op, u, v): An internal helper that performs real-time simplification (eliminating redundant nodes such as x * 0, 1 * x, or x + 0).

At the end, the result was printed with pure mathemathical structure:
```
f(x)   = ('+', ('**', 'x', 2), ('*', 3, 'x'))
f'(x)  = ('+', ('*', 2, 'x'), 3)
----------------------------------------
g(x)   = ('sin', ('**', 'x', 2))
g'(x)  = ('*', ('cos', ('**', 'x', 2)), ('*', 2, 'x'))
```

On third homework, we asked to replaces all conventional looping mechanisms (for / while) with Recursion (Recursive Approach). During map, filter, and reduce implementation, there are 3 main functions.

1. my_map, apply the function to the head, then combine it (+) with the result of the recursion on the tail. If the list is empty (not lst), return [].
2. my_filter, Check if the head satisfies the predicate. If True, keep the head plus the result of the recursive call on the tail; if False, take only the result of the recursive call on the tail. If the list is empty (not lst), return [].
3. my_reduce, accumulates values ​​from left to right. Passes the intermediate accumulated result `func(initial, head)` as the new `initial` for the next recursion (Tail Recursion). If the list is empty (`not lst`), returns `initial`.

ON the bubble sort, we use Inner Pass and Outer Pass
1. Inner Pass (bubble_pass)
   - Compares two adjacent elements: head (element 1) and second (element 2). 
   - If head > second, their positions are swapped, and the larger element continues to "bubble" to the right via recursion on the remainder of the list. 
   - At the end of one pass, the largest element is guaranteed to be in the rightmost position.
2. Outer Pass (bubble_sort)
   - Call `bubble_pass` $n$ times. 
   - Each time a pass is completed, the parameter $n$ is decremented by 1 ($n - 1$) until the entire list is perfectly sorted.

At the end, the result was printed:
```
=== 1. Testing my_map, my_filter, my_reduce ===
Input List:     [1, 2, 3, 4, 5, 6]
my_map (^2):    [1, 4, 9, 16, 25, 36]
my_filter (evens): [2, 4, 6]
my_reduce (sum):   21

=== 2. Testing Bubble Sort (Loop-free) ===
Before Sort:    [64, 34, 25, 12, 22, 11, 90]
After Sort:     [11, 12, 22, 25, 34, 64, 90]
```

# [Homework 6](https://github.com/ChristFarrell/_alg/blob/main/Homework/Homework%206%20141026/LambdaCalculus.py)

This homework was getting helped by AI Gemini for understanding.<br>
AI Gemini: https://share.gemini.google/l9WfqheZCA1o

On this homework, we asked to make Lambda-Calculus program. It's complete abstract syntax Tree (AST)-based interpreter for the untyped lambda calculus. This code simulates how a function-based computing machine processes data using beta-reduction with the Normal Order Evaluation (leftmost-outer) strategy. The code component is divided into several parts.

1. AST Constructors (Syntax Tree Constructors):
   In accordance with pure λ-calculus theory, all expressions are constructed from three basic elements: 
   - Var(name) -> Simple variable (x)
   - Abs(param, body) -> Abstraction/Function (λx. E)
   - App(func, arg) -> Function application/Invocation ($E_{1}$, $E_{2}$)

2. Readable Printer
   This function converts a complex AST dictionary structure into a human-readable lambda (λ) notation string.<br>
   For example: App(Abs("x", Var("x")), Var("a")) -> ((λx. x) a)

3. Variable Scoping & Capture-Avoiding Substitution
   - free_vars(term): Finds free variables (variables not bound by a lambda declaration)<br>
      Var: The variable itself, Abs: The free variable within the body minus the function parameter, App: The combination of the function's free variables and the arguments.
   - substitute(term, var_name, replacement): Replaces the variable var_name with the expression replacement<br>
      To avoid text collisions, the code automatically modifies the parameter by adding a prime symbol ('), for example, changing x to x'.

4. Evaluator (step_eval & run_interpreter)
   - Primary Reduction ($\beta$-reduction): When it encounters the pattern App(Abs(param, body), arg), it immediately replaces the parameter inside the body with arg using substitute
   - Leftmost-Outer Search: If no reduction has occurred yet, it evaluates the left side (func) first
   - Proceed to the Right: Once the left side is in its simplest form (Normal Form), it then evaluates the right side (arg)
   - Body Simplification: If there are no outer function applications, it steps inside the abstraction body (abs)
   The process will be looping until reaching the normal form that can't be to simplified anymore.

Result Explanation
1. Identity Function
   ```
   === Identity Function ===
   Input : ((λx. x) a)
   Step 1: a
   Status: Normal Form (Evaluation Complete)
   ```
   - Process: The function λx. x receives a as its argument.
   - Execution: Substitution $x \mapsto a$ is performed on the body $x$.
   - Final Result: a (Normal Form achieved in 1 step).

2. Church Logic
   ```
   === Church Logic: AND TRUE FALSE ===
   Input : (((λp. (λq. ((p q) p))) (λx. (λy. x))) (λx. (λy. y)))
   Step 1: ((λq. (((λx. (λy. x)) q) (λx. (λy. x)))) (λx. (λy. y)))
   Step 2: (((λx. (λy. x)) (λx. (λy. y))) (λx. (λy. x)))
   Step 3: ((λy. (λx. (λy. y))) (λx. (λy. x)))
   Step 4: (λx. (λy. y))
   Status: Normal Form (Evaluation Complete)
   ```
   The definitions: $\text{TRUE} = \lambda x. \lambda y. x \qquad \text{FALSE} = \lambda x. \lambda y. y \qquad \text{AND} = \lambda p. \lambda q. p \ q \ p$
   
   - ((λp. (λq. ((p q) p))) (λx. (λy. x))) is evaluated $\to$ $p$ is replaced by TRUE.
   - The second argument FALSE is passed into $q$.
   - The evaluation proceeds to TRUE FALSE TRUE $\to$ ((λx. (λy. x)) FALSE) TRUE.
   - TRUE selects its first argument, which is FALSE.
   - Final result is TRUE.

3. Church Arithmetic
   ```
   === Church Arithmetic: SUCC ONE ===
   Input : ((λn. (λf. (λx. (f ((n f) x))))) (λf. (λx. (f x))))
   Step 1: (λf. (λx. (f (((λf. (λx. (f x))) f) x))))
   Step 2: (λf. (λx. (f ((λx. (f x)) x))))
   Step 3: (λf. (λx. (f (f x))))
   Status: Normal Form (Evaluation Complete)
   ```
   The definitions: $\text{ONE} = \lambda f. \lambda x. f \ x \qquad \text{SUCC} = \lambda n. \lambda f. \lambda x. f \ (n \ f \ x)$
   
   - SUCC receives ONE as the argument $n$.
   - Parameter $n$ inside the body of SUCC is replaced by ONE.
   - Evaluation continues until the expression forms two applications of function $f$: $f(f(x))$.
   - Final Result: (λf. (λx. (f (f x)))), which represents the number 2 in Church Numerals.

# [Homework 7](https://github.com/ChristFarrell/_alg/blob/main/Homework/Homework%207%20211026/blast.py)

This homework was getting helped by AI Claude for understanding.<br>
AI Claude: https://claude.ai/share/49e18198-3697-4d05-b585-7d76a608a929

On this homework, we asked to make comparison program from dynamic progamming and non-dynamic progamming. At first, we do dynamic progamming, by using Smith-Waterman Algorithm. Smith-Waterman is an exact method that finds the best possible local alignment between two sequences by calculating every single cell in a grid. It works by some step:
1. Matrix Initialization: A table $H$ of size $(N+1) \times (M+1)$ is initialized with zeros, where $N$ is the query length and $M$ is the database length.

2. Matrix Filling (Recurrence Relation):
   Every cell $H[i][j]$ is calculated based on its three immediate neighbors, Setting negative values to 0 allows local alignments to start anywhere without penalty from bad preceding sequences:

$$
H[i][j] = \max \begin{cases} 
0 \\ 
H[i-1][j-1] + \text{score}(a_i, b_j) & \text{(Match / Mismatch)} \\ 
H[i-1][j] + \text{gap} & \text{(Deletion)} \\ 
H[i][j-1] + \text{gap} & \text{(Insertion)} 
\end{cases}
$$

3. Tracking the Maximum: As the table fills, the code keeps track of the absolute highest score ($best$) and its location $(bi, bj)$.

4. Traceback: Starting from $(bi, bj)$, the algorithm works backward to reconstruct the exact alignment path until it hits a cell with a value of 0.

Second, we do non-dynamic progamming, by using Seed-and-Extend Algorithm. Seed-and-extend is a fast, shortcut method (like BLAST). Instead of checking everything, it looks for short exact matches (seeds) first and only extends those. It works by some step:
1. Indexing (Step 1): The database sequence is split into overlapping words of length k (k-mers) and indexed in a hash table (dictionary) mapping each $k$-mer to its positions in the database.

2. Seed Matching (Step 2): The query sequence is scanned for $k$-mers. When a match is found in the database index, a "seed" is formed.

3. Diagonal Clustering (Step 3): Hits are grouped by diagonal index, calculated as: 

$$
\text{diagonal} = \text{database position} - \text{query position}
$$

   Real alignments yield multiple hits aligned on the same diagonal, whereas random hits scatter across different diagonals.

4. X-Drop Extension (Step 4): Each seed is extended left and right along its diagonal base-by-base:
   - Score improves: Keep extending and update the best score.
   - Score drops: If the score drops below best - xdrop, extension stops early (X-drop termination). This saves massive amounts of computation on unpromising alignment branches.

At the end, the result shown up as this with explanation:
Dynamic Progamming
```
========================================================================
PART A - small example
========================================================================
database d = TTGACCGATCGGATTACAGCTA   # Small Example Analysis
query    q = GATCGGATAACAG            # database include 22 bases and query indluce 13 bases

[DP] Table size = 13 x 22 = 286 cells (ALL of them will be computed)  # DP Result
[DP] row   1/13 done   best score so far = 2 at cell (1,3)
[DP] row   2/13 done   best score so far = 4 at cell (2,4)
[DP] row   3/13 done   best score so far = 6 at cell (3,9)
[DP] row   4/13 done   best score so far = 8 at cell (4,10)
[DP] row   5/13 done   best score so far = 10 at cell (5,11)
[DP] row   6/13 done   best score so far = 12 at cell (6,12)
[DP] row   7/13 done   best score so far = 14 at cell (7,13)
[DP] row   8/13 done   best score so far = 16 at cell (8,14)
[DP] row   9/13 done   best score so far = 16 at cell (8,14)
[DP] row  10/13 done   best score so far = 17 at cell (10,16)
[DP] row  11/13 done   best score so far = 19 at cell (11,17)
[DP] row  12/13 done   best score so far = 21 at cell (12,18)
[DP] row  13/13 done   best score so far = 23 at cell (13,19)
[DP] New-best events during filling: 12 (last 5: [(8, 14, 16), (10, 16, 17), (11, 17, 19), (12, 18, 21), (13, 19, 23)])

[DP] Score table H:
             T   T   G   A   C   C   G   A   T   C   G   G   A   T   T   A   C   A   G   C   T   A
       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
  G    0   0   0   2   0   0   0   2   0   0   0   2   2   0   0   0   0   0   0   2   0   0   0
  A    0   0   0   0   4   2   0   0   4   2   0   0   1   4   2   0   2   0   2   0   1   0   2
  T    0   2   2   0   2   3   1   0   2   6   4   2   0   2   6   4   2   1   0   1   0   3   1
  C    0   0   1   1   0   4   5   3   1   4   8   6   4   2   4   5   3   4   2   0   3   1   2
  G    0   0   0   3   1   2   3   7   5   3   6  10   8   6   4   3   4   2   3   4   2   2   0
  G    0   0   0   2   2   0   1   5   6   4   4   8  12  10   8   6   4   3   1   5   3   1   1
  A    0   0   0   0   4   2   0   3   7   5   3   6  10  14  12  10   8   6   5   3   4   2   3
  T    0   2   2   0   2   3   1   1   5   9   7   5   8  12  16  14  12  10   8   6   4   6   4
  A    0   0   1   1   2   1   2   0   3   7   8   6   6  10  14  15  16  14  12  10   8   6   8
  A    0   0   0   0   3   1   0   1   2   5   6   7   5   8  12  13  17  15  16  14  12  10   8
  C    0   0   0   0   1   5   3   1   0   3   7   5   6   6  10  11  15  19  17  15  16  14  12
  A    0   0   0   0   2   3   4   2   3   1   5   6   4   8   8   9  13  17  21  19  17  15  16
  G    0   0   0   2   0   1   2   6   4   2   3   7   8   6   7   7  11  15  19  23  21  19  17

[DP] Traceback from best cell (13,19), H=23, until H = 0:
   (13,   19) match    G/G  H=23
   (12,   18) match    A/A  H=21
   (11,   17) match    C/C  H=19
   (10,   16) match    A/A  H=17
   ( 9,   15) MISMATCH A/T  H=15
   ( 8,   14) match    T/T  H=16
   ( 7,   13) match    A/A  H=14
   ( 6,   12) match    G/G  H=12
   ( 5,   11) match    G/G  H=10
   ( 4,   10) match    C/C  H=8
   ( 3,    9) match    T/T  H=6
   ( 2,    8) match    A/A  H=4
   ( 1,    7) match    G/G  H=2

[DP] Alignment (query starts at q[0], database starts at d[6]):
   q: GATCGGATAACAG
       ||||||||x||||
   d: GATCGGATTACAG

# DP checked all 286 cells sequentially, accumulated matching scores (+2), subtracted gaps (-2), and traced back from the highest scoring cell down to 0.

[SE] Step 1 - index: 19 k-mers -> 19 distinct 4-mers (0.0000s)
[SE] Step 2 - seeds: looked up 10 query 4-mers -> 6 seed hits
[SE] Step 3 - hits per diagonal (d-q). A real alignment = many seeds on ONE diagonal:
        diagonal      6:   6 seeds, best extended score = 23
        (0 other diagonals have just 1 hit = random noise)

[SE] Step 4 - extension in detail for seed q[0] <-> d[6] (diagonal 6):
      extend right:
        q[4]=G d[10]=G +2  cur=2 best=2 new best
        q[5]=G d[11]=G +2  cur=4 best=4 new best
        q[6]=A d[12]=A +2  cur=6 best=6 new best
        q[7]=T d[13]=T +2  cur=8 best=8 new best
        q[8]=A d[14]=T -1  cur=7 best=8 
        q[9]=A d[15]=A +2  cur=9 best=9 new best
        q[10]=C d[16]=C +2  cur=11 best=11 new best
        q[11]=A d[17]=A +2  cur=13 best=13 new best
        q[12]=G d[18]=G +2  cur=15 best=15 new best
      extend left:
      total = seed 8 + right 15 + left 0 = 23
[SE] Total extension steps = 54   (compare with DP cells)
```

Non-Dynamic Progamming
```
========================================================================
PART B - original program: 20,000-base database
========================================================================
query = d[12000:12060] with 3 mutations at q[10], q[30], q[50]  

------------------------------ DP ------------------------------
[DP] Table size = 60 x 20000 = 1,200,000 cells (ALL of them will be computed)
[DP] row  10/60 done   best score so far = 20 at cell (10,12010)
[DP] row  20/60 done   best score so far = 37 at cell (20,12020)
[DP] row  30/60 done   best score so far = 57 at cell (30,12030)
[DP] row  40/60 done   best score so far = 74 at cell (40,12040)
[DP] row  50/60 done   best score so far = 94 at cell (50,12050)
[DP] row  60/60 done   best score so far = 111 at cell (60,12060)
[DP] New-best events during filling: 61 (last 5: [(56, 12056, 103), (57, 12057, 105), (58, 12058, 107), (59, 12059, 109), (60, 12060, 111)])

[DP] Traceback from best cell (60,12060), H=111, until H = 0:
   (60,12060) match    T/T  H=111
   (59,12059) match    T/T  H=109
   (58,12058) match    G/G  H=107
   ...                                    # continue program until small H
   ( 1,12001) match    G/G  H=2

[DP] Alignment (query starts at q[0], database starts at d[12000]):
   q: GACAACGGCACTATATCGACCAAACATAGCCAGTCCTAGCGGCAATCGAAAGGGGGCGTT
       ||||||||||x|||||||||||||||||||x|||||||||||||||||||x|||||||||
   d: GACAACGGCAATATATCGACCAAACATAGCAAGTCCTAGCGGCAATCGAAGGGGGGCGTT

------------------------ Seed-and-extend ------------------------
[SE] Step 1 - index: 19,996 k-mers -> 1024 distinct 5-mers (0.0072s)
[SE] Step 2 - seeds: looked up 56 query 5-mers -> 1,142 seed hits
[SE] Step 3 - hits per diagonal (d-q). A real alignment = many seeds on ONE diagonal:
        diagonal  12000:  41 seeds, best extended score = 111
        diagonal   8240:   5 seeds, best extended score = 27
        diagonal  16484:   5 seeds, best extended score = 16
        diagonal   6215:   5 seeds, best extended score = 18
        diagonal  16629:   4 seeds, best extended score = 22
        (562 other diagonals have just 1 hit = random noise)

[SE] Step 4 - extension in detail for seed q[0] <-> d[12000] (diagonal 12000):
      extend right:
        q[5]=C d[12005]=C +2  cur=2 best=2 new best
        q[6]=G d[12006]=G +2  cur=4 best=4 new best
        q[7]=G d[12007]=G +2  cur=6 best=6 new best
        q[8]=C d[12008]=C +2  cur=8 best=8 new best
        q[9]=A d[12009]=A +2  cur=10 best=10 new best
        ...                              # continue program until last q
        q[59]=T d[12059]=T +2  cur=101 best=101 new best
      extend left:
      total = seed 10 + right 101 + left 0 = 111

[SE] Noise check: 1,101 hits off the true diagonal, best noise score = 31  (they die quickly by X-drop)
[SE] Total extension steps = 28,281   (compare with DP cells)
```

At the end, the final result will be printed as:
```
Smith-Waterman : score=111  position in d=12000  time=0.941s
Seed-extend    : score=111  position in d=12000  time=0.0378s
Speedup        : 25x
```
| Metric | Smith-Waterman (DP) | Seed-and-Extend |
| :--- | :--- | :--- |
| **Method Type** | Exact | Heuristic |
| **Alignment Score** | 111 | 111 |
| **Position in Database ($d$)** | 12000 | 12000 |
| **Execution Time** | 0.941s | 0.0378s |
| **Speedup Factor** | Baseline ($1\times$) | **$25\times$ faster** |

Non-DP (Seed-and-Extend) methods are significantly faster because they utilize an indexing system (k-mer) to focus the search directly on sequence regions with high potential, while also employing an "X-drop" mechanism to terminate evaluation prematurely if alignment scores decline. In contrast to Dynamic Programming (Smith-Waterman), which uses a brute-force approach to calculate all 1,200,000 matrix cells uniformly, including irrelevant, random regions—Seed-and-Extend prunes the vast majority of the search space. It processes only the areas surrounding matching seeds, thereby delivering identical accuracy (a score of 111 at position 12,000) while achieving an execution speed 25 times faster.

# [Homework 8](https://github.com/ChristFarrell/_alg/blob/main/Homework/Homework%208%20281026/Algorithms.py)

This homework was getting helped by AI Claude for understanding.<br>
AI Claude: https://claude.ai/share/676fff04-50e2-4f08-b49e-cc6b02dcc46f

On this homework, given a set of $n$ cities and a symmetric distance matrix $D \in \mathbb{R}^{n \times n}$, where $D_{i,j}$ represents the Euclidean distance between city $i$ and city $j$, the goal of the Traveling Salesman Problem is to find a permutation tour $\pi = (\pi_1, \pi_2, \dots, \pi_n)$ that minimizes the total tour length $L(\pi)$:

1. Improved Method (2-opt)
   The 2-opt local search algorithm is an improvement method that iteratively eliminates crossing edges in a planar graph by swapping edge pairs.
   Step by step:
   - Select two pairs of paths—for example, the paths from city $a \to b$ and $c \to d$
   - The formula for the change in distance ($\Delta$) is: 

$$
\Delta = (D_{a,c} + D_{b,d}) - (D_{a,b} + D_{c,d})
$$

      In other words: the distance of the new paths minus the distance of the original paths
   - Decision (If-Else): <br>
      a. If $\Delta < 0$ (meaning the new route is shorter), reverse the order of the cities between $b$ and $c$.<br>
      b. If $\Delta \ge 0$, take no action. Repeat this process (sweep) until no further instances of $\Delta < 0$ remain.
   - Repeat this process (sweep) until no further instances of $\Delta < 0$ remain.

   Result:
   ```
   ==============================================================================
   2-opt (Improvement)
   ==============================================================================
   [     0] Random start tour 7-8-1-5-6-2-4-9-3-10-11-0  length 6.420
   [     1] Sweep 1: swap edges (7,8)+(1,5) -> (7,1)+(8,5), delta=-0.658 (after 0 rejected tries). Length 5.762
   [     2] Sweep 1: swap edges (7,1)+(3,10) -> (7,3)+(1,10), delta=-0.178 (after 5 rejected tries). Length 5.584
   [     3] Sweep 1: swap edges (3,9)+(2,6) -> (3,2)+(9,6), delta=-0.180 (after 3 rejected tries). Length 5.404
   [     4] Sweep 1: swap edges (3,2)+(8,1) -> (3,8)+(2,1), delta=-0.302 (after 2 rejected tries). Length 5.102
   [     5] Sweep 1: swap edges (3,8)+(1,10) -> (3,1)+(8,10), delta=-0.158 (after 0 rejected tries). Length 4.944
   [     6] Sweep 1: swap edges (3,1)+(0,7) -> (3,0)+(1,7), delta=-0.265 (after 2 rejected tries). Length 4.680
   [     7] Sweep 1: swap edges (0,11)+(8,5) -> (0,8)+(11,5), delta=-0.156 (after 1 rejected tries). Length 4.523
   [     8] Sweep 1: swap edges (0,8)+(6,9) -> (0,6)+(8,9), delta=-0.092 (after 1 rejected tries). Length 4.432
   [     9] Sweep 1: swap edges (0,6)+(9,4) -> (0,9)+(6,4), delta=-0.616 (after 0 rejected tries). Length 3.816
   [    10] Sweep 1: swap edges (8,10)+(5,6) -> (8,5)+(10,6), delta=-0.809 (after 11 rejected tries). Length 3.007
   [    11] Sweep 1: swap edges (11,10)+(6,4) -> (11,6)+(10,4), delta=-0.008 (after 9 rejected tries). Length 2.999
   [    11] End of sweep 1: found improvements, scan again
   [    12] Sweep 2: swap edges (3,0)+(5,11) -> (3,5)+(0,11), delta=-0.310 (after 11 rejected tries). Length 2.689
   [    13] Sweep 2: swap edges (5,8)+(0,11) -> (5,0)+(8,11), delta=-0.010 (after 7 rejected tries). Length 2.680
   [    14] Sweep 2: swap edges (5,0)+(11,6) -> (5,11)+(0,6), delta=-0.140 (after 0 rejected tries). Length 2.540
   [    15] Sweep 2: swap edges (11,8)+(0,6) -> (11,0)+(8,6), delta=-0.102 (after 6 rejected tries). Length 2.437
   [    16] Sweep 2: swap edges (0,9)+(8,6) -> (0,8)+(9,6), delta=-0.033 (after 5 rejected tries). Length 2.404
   [    16] End of sweep 2: found improvements, scan again
   [    16] End of sweep 3: no improving move
   [    17] Local optimum for 2-opt. Final length 2.404
   ```

2. Hill Climbing
   Hill Climbing is a greedy local search strategy that evaluates the immediate neighborhood $N(\pi)$ of the current tour $\pi$ and transitions strictly to the neighbor offering the steepest reduction in total cost. 
   Step by step:
   - Try swapping the positions of two random cities, $i$ and $j$, within the route.
   - Calculate the distance of the new route, $L_{\text{new}}$.
   - Evaluate all possible neighboring swaps, then choose the swap that results in the shortest distance: 
      
$$
\text{Best Route} = \arg\min (L_{\text{new}})
$$

   - Decision (If-Else): <br>
      a. If $L_{\text{new}} < L_{\text{old}}$, move to the new route. <br>
      b. f no neighboring configuration is better, the program terminates (stuck at a local optimum).
   Result:
   ```
   ==============================================================================
   Hill Climbing
   ==============================================================================
   [     0] Random start tour 8-0-1-6-10-4-3-2-9-11-5-7  length 4.540
   [     1] Iter 1: 66 neighbours checked, 20 better. Best = swap cities 9<->7 (positions 8,11): 4.540 -> 3.793
   [     2] Iter 2: 66 neighbours checked, 14 better. Best = swap cities 1<->11 (positions 2,9): 3.793 -> 3.383
   [     3] Iter 3: 66 neighbours checked, 9 better. Best = swap cities 3<->1 (positions 6,9): 3.383 -> 2.844
   [     4] Iter 4: 66 neighbours checked, 5 better. Best = swap cities 1<->2 (positions 6,7): 2.844 -> 2.707
   [     5] Iter 5: 66 neighbours checked, 3 better. Best = swap cities 11<->9 (positions 2,11): 2.707 -> 2.631
   [     6] Iter 6: 66 neighbours checked, 2 better. Best = swap cities 8<->0 (positions 0,1): 2.631 -> 2.404
   [     7] Checked all 66 neighbours: none is better -> stuck on a peak (local optimum). Final length 2.404
   ```

3. Simulated Annealing
   Simulated Annealing models physical cooling dynamics to escape local minimum traps by probabilistically accepting inferior candidate moves based on a decreasing temperature parameter $T$.  
   Step by step:
   - Generate a new route proposal using the 2-opt method, and calculate the difference in distance: $\Delta = L_{\text{new}} - L_{\text{old}}$.
   - Metropolis Probability Formula ($P$): If the new route is worse ($\Delta > 0$), calculate the probability of accepting this inferior route: 
      
$$
P = e^{-\frac{\Delta}{T}}
$$

      Where $T$ is the current temperature.
   - Decision (If-Else):<br>
      a. If $\Delta < 0$ $\to$ ACCEPT immediately.<br> 
      b. If $\Delta > 0$ $\to$ Generate a random number $r \in [0, 1]$. If $r < P$, ACCEPT it anyway, even though it is worse!
   - Cooling Formula: 

$$
T = T \times \alpha \quad (\text{e.g., } \alpha = 0.995)
$$

      As the temperature $T$ decreases, the value of $P$ approaches 0, making it increasingly rare to accept an inferior route.
   Result:
   ```
   ==============================================================================
   Simulated Annealing
   ==============================================================================
   [     0] Random start length 4.489. Start temperature T=0.4489, cooling x0.995 per stage, 100 proposals per stage.
   [     1] T=0.4489 reverse segment [1..4]: better (-0.180) -> ACCEPT. Current 4.309, best 4.309
   [     2] T=0.4489 reverse segment [4..8]: worse (+0.005), p=exp(-d/T)=0.990 > rand 0.707 -> ACCEPT anyway. Current 4.314, best 4.309
   [     3] T=0.4489 reverse segment [5..8]: better (-0.017) -> ACCEPT. Current 4.297, best 4.297
   [     4] T=0.4489 reverse segment [3..8]: better (-0.238) -> ACCEPT. Current 4.059, best 4.059
   [     5] T=0.4489 reverse segment [8..9]: worse (+0.263), p=0.556 < rand 0.588 -> reject. Current 4.059, best 4.059
   [     6] T=0.4489 reverse segment [1..7]: worse (+0.554), p=0.291 < rand 0.596 -> reject. Current 4.059, best 4.059
   [     7] T=0.4489 reverse segment [5..6]: worse (+0.616), p=0.254 < rand 0.576 -> reject. Current 4.059, best 4.059
   [     8] T=0.4489 reverse segment [2..4]: better (-0.422) -> ACCEPT. Current 3.636, best 3.636
   [     9] T=0.4489 reverse segment [2..3]: worse (+0.091), p=exp(-d/T)=0.816 > rand 0.033 -> ACCEPT anyway. Current 3.728, best 3.636
   [    10] T=0.4489 reverse segment [4..10]: worse (+0.479), p=0.344 < rand 0.477 -> reject. Current 3.728, best 3.636
   [     1] Stage 1: T=0.4489  improved 24, accepted-worse 30, rejected 46  | current 5.343  best 3.090
   [    50] Stage 50: T=0.3511  improved 21, accepted-worse 29, rejected 50  | current 3.513  best 2.575
   [   100] Stage 100: T=0.2733  improved 28, accepted-worse 27, rejected 45  | current 4.132  best 2.560
   [   150] Stage 150: T=0.2127  improved 26, accepted-worse 33, rejected 41  | current 4.921  best 2.437
   [   200] Stage 200: T=0.1656  improved 12, accepted-worse 17, rejected 71  | current 3.171  best 2.404
   [   250] Stage 250: T=0.1289  improved 6, accepted-worse 15, rejected 79  | current 3.020  best 2.404
   [   300] Stage 300: T=0.1003  improved 10, accepted-worse 8, rejected 82  | current 2.540  best 2.404
   [   350] Stage 350: T=0.0781  improved 2, accepted-worse 12, rejected 86  | current 2.710  best 2.404
   [   400] Stage 400: T=0.0608  improved 3, accepted-worse 4, rejected 93  | current 2.560  best 2.404
   [   450] Stage 450: T=0.0473  improved 2, accepted-worse 7, rejected 91  | current 2.459  best 2.404
   [   500] Stage 500: T=0.0368  improved 2, accepted-worse 6, rejected 92  | current 2.541  best 2.404
   [   550] Stage 550: T=0.0286  improved 2, accepted-worse 6, rejected 92  | current 2.404  best 2.404
   [   600] Stage 600: T=0.0223  improved 1, accepted-worse 6, rejected 93  | current 2.423  best 2.404
   [   650] Stage 650: T=0.0174  improved 1, accepted-worse 1, rejected 98  | current 2.404  best 2.404
   [   700] Stage 700: T=0.0135  improved 2, accepted-worse 5, rejected 93  | current 2.404  best 2.404
   [   750] Stage 750: T=0.0105  improved 0, accepted-worse 4, rejected 96  | current 2.423  best 2.404
   [   800] Stage 800: T=0.0082  improved 1, accepted-worse 3, rejected 96  | current 2.404  best 2.404
   [   850] Stage 850: T=0.0064  improved 2, accepted-worse 2, rejected 96  | current 2.404  best 2.404
   [   900] Stage 900: T=0.0050  improved 0, accepted-worse 7, rejected 93  | current 2.404  best 2.404
   [   950] Stage 950: T=0.0039  improved 0, accepted-worse 1, rejected 99  | current 2.404  best 2.404
   [  1000] Stage 1000: T=0.0030  improved 4, accepted-worse 5, rejected 91  | current 2.404  best 2.404
   [  1050] Stage 1050: T=0.0023  improved 2, accepted-worse 8, rejected 90  | current 2.404  best 2.404
   [  1100] Stage 1100: T=0.0018  improved 1, accepted-worse 2, rejected 97  | current 2.404  best 2.404
   [  1150] Stage 1150: T=0.0014  improved 0, accepted-worse 5, rejected 95  | current 2.404  best 2.404
   [  1200] Stage 1200: T=0.0011  improved 2, accepted-worse 5, rejected 93  | current 2.404  best 2.404
   [121901] Frozen (T<0.001). Best tour found: length 2.404
   ```

4. Gradient Descent via Continuous Relaxation
   Because standard TSP is discrete and non-differentiable, continuous relaxation techniques relax the discrete permutation vector into a doubly stochastic matrix $P \in \mathbb{R}^{n \times n}$ via log-domain Sinkhorn normalization.
   Step by step:
   - An $N \times N$ matrix containing probability values ​​(e.g., $P_{i,k}$ = the probability that city $i$ is visited at position $k$).
   - Transforms a matrix of arbitrary values ​​($\Theta$) into a doubly stochastic matrix (where the sum of each row and each column is always 1)
   - Gradient Update Formula: 
   
$$
\Theta_{\text{new}} = \Theta_{\text{old}} - \text{learning rate} \times \nabla L
$$

      Adjusts the values ​​in $\Theta$ in a direction that minimizes the total route distance.
   - Converts the relaxed probability matrix back into a definitive (discrete) sequence of city visits.
   Result:
   ```
   ==============================================================================
   Gradient Descent
   ==============================================================================
   [     0] Random logits -> P is ~uniform (every city equally likely at every position). lr=0.5, tau=0.3
   [     1] Step 1: expected length 4.963, |grad|=9.982, confidence(mean max P)=0.13, rounded tour 4.161, best 4.161
   [    50] Step 50: expected length 2.246, |grad|=10.706, confidence(mean max P)=0.61, rounded tour 3.495, best 2.404
   [   100] Step 100: expected length 2.217, |grad|=10.602, confidence(mean max P)=0.67, rounded tour 3.260, best 2.404
   [   150] Step 150: expected length 2.219, |grad|=10.605, confidence(mean max P)=0.66, rounded tour 3.260, best 2.404
   [   200] Step 200: expected length 2.214, |grad|=10.601, confidence(mean max P)=0.66, rounded tour 3.260, best 2.404
   [   250] Step 250: expected length 2.213, |grad|=10.601, confidence(mean max P)=0.66, rounded tour 3.633, best 2.404
   [   300] Step 300: expected length 2.213, |grad|=10.604, confidence(mean max P)=0.66, rounded tour 3.633, best 2.404
   [   350] Step 350: expected length 2.207, |grad|=10.602, confidence(mean max P)=0.65, rounded tour 3.633, best 2.404
   [   400] Step 400: expected length 2.198, |grad|=10.597, confidence(mean max P)=0.63, rounded tour 3.417, best 2.404
   [   450] Step 450: expected length 2.191, |grad|=10.597, confidence(mean max P)=0.62, rounded tour 3.417, best 2.404
   [   500] Step 500: expected length 2.192, |grad|=10.599, confidence(mean max P)=0.62, rounded tour 3.417, best 2.404
   [   550] Step 550: expected length 2.202, |grad|=10.617, confidence(mean max P)=0.63, rounded tour 3.417, best 2.404
   [   600] Step 600: expected length 2.208, |grad|=10.693, confidence(mean max P)=0.65, rounded tour 3.678, best 2.404
   [   601] Projected back to a valid permutation. Best rounded tour length 2.404
   ```

5. Greedy Method: Nearest Neighbor
   The Nearest Neighbor algorithm builds a valid tour construction sequentially by making greedy local decisions: picking the closest unvisited city at every step.
   Step by step:
   - Currently at city ($cur$).
   - Find the destination city $j$ from the list of unvisited cities ($U$) that has the smallest distance $D_{cur, j}$: 

$$
\text{Next City} = \arg\min_{j \in U} D_{cur, j}
$$

   - Move to city $j$, remove $j$ from the list $U$, and repeat the process until all cities have been visited. 
   - Return to the starting city to close the route loop.
   Result:
   ```
   ==============================================================================
   Nearest Neighbor (Greedy)
   ==============================================================================
   [     0] Start at city 0. Rule: always go to the closest unvisited city.
   [     1] At city 0. Closest unvisited: 11(d=0.092), 9(d=0.148), 8(d=0.234) ... -> go to 11. Path length so far 0.092
   [     2] At city 11. Closest unvisited: 5(d=0.180), 9(d=0.235), 8(d=0.299) ... -> go to 5. Path length so far 0.271
   [     3] At city 5. Closest unvisited: 3(d=0.237), 7(d=0.385), 2(d=0.409) ... -> go to 3. Path length so far 0.508
   [     4] At city 3. Closest unvisited: 7(d=0.174), 2(d=0.291), 1(d=0.366) ... -> go to 7. Path length so far 0.682
   [     5] At city 7. Closest unvisited: 2(d=0.188), 1(d=0.198), 4(d=0.362) ... -> go to 2. Path length so far 0.870
   [     6] At city 2. Closest unvisited: 1(d=0.172), 4(d=0.182), 10(d=0.382) ... -> go to 1. Path length so far 1.041
   [     7] At city 1. Closest unvisited: 4(d=0.329), 10(d=0.484), 6(d=0.516) ... -> go to 4. Path length so far 1.371
   [     8] At city 4. Closest unvisited: 10(d=0.222), 6(d=0.260), 9(d=0.461) ... -> go to 10. Path length so far 1.592
   [     9] At city 10. Closest unvisited: 6(d=0.038), 9(d=0.529), 8(d=0.651) -> go to 6. Path length so far 1.631
   [    10] At city 6. Closest unvisited: 9(d=0.548), 8(d=0.668) -> go to 9. Path length so far 2.179
   [    11] At city 9. Closest unvisited: 8(d=0.128) -> go to 8. Path length so far 2.307
   [    12] All cities visited. Close the loop 8 -> 0 (+0.234). Final length 2.541

   ==============================================================================
   ```

At the end, only the Nearest Neighbor that taking the greedy length to finish the algorithm, compare to other 4 algorithm
```
==============================================================================
SUMMARY (shorter is better)
==============================================================================
Simulated Annealing          length = 2.4039   tour = 2-4-10-6-9-8-0-11-5-3-7-1
Gradient Descent             length = 2.4039   tour = 4-10-6-9-8-0-11-5-3-7-1-2
2-opt (Improvement)          length = 2.4039   tour = 7-3-5-11-0-8-9-6-10-4-2-1
Hill Climbing                length = 2.4039   tour = 0-8-9-6-10-4-2-1-7-3-5-11
Nearest Neighbor (Greedy)    length = 2.5414   tour = 0-11-5-3-7-2-1-4-10-6-9-8`
```

# [Homework 9](https://github.com/ChristFarrell/_alg/tree/main/Homework/Homework%209%20041126)

This homework was getting helped by AI Claude for understanding.<br>
AI Claude: https://claude.ai/share/3ec24a74-e8f6-41ad-abc5-c7994082fe68

On this homework, it is a collection of classic computer science puzzles and pathfinding problems, solved using various "search algorithms."<br>

1. Mouse in a Maze (DFS)
   The computer acts like a mouse trying to find a way out ('E') from a starting point ('S') within a maze. It uses an algorithm called "Depth-First Search" (DFS), which means it travels as far as possible along one path until it hits a dead end, then backtracks to try a different route. The program for solving a maze via DFS utilizes a stack implemented as a list to explore the maze cells one by one using the Depth-First Search method.
   ```py
   def solve_maze_dfs(maze, on_step=None):
    """Iterative DFS. '#' wall, 'S' start, 'E' exit. Returns (path, visited)."""
    rows, cols = len(maze), len(maze[0])
    for r in range(rows):
        for c in range(cols):
            if maze[r][c] == "S":
                start = (r, c)
            elif maze[r][c] == "E":
                end = (r, c)

    stack = [(start, None)]
    parent, visited = {}, set()
    while stack:
        cur, par = stack.pop()
        if cur in visited:
            continue
        visited.add(cur)
        parent[cur] = par
        if on_step:
            on_step(cur, visited, {p for p, _ in stack})
        if cur == end:
            path, node = [], end
            while node is not None:
                path.append(node)
                node = parent[node]
            return path[::-1], visited
        r, c = cur
        for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1)):        # U R D L
            nr, nc = r + dr, c + dc
            if (0 <= nr < rows and 0 <= nc < cols
                    and maze[nr][nc] != "#" and (nr, nc) not in visited):
                stack.append(((nr, nc), cur))
    return None, visited
    ```

   In the result, program managed to find a way out in 22 steps.
   <img src="Homework%209%20041126/gifs/1_maze_dfs.gif" width="1500" alt="Alt text describing the GIF">

2. Wolf, Goat, and Cabbage (BFS)
   This solves a puzzle in which a farmer must transport three items across a river without letting the wolf eat the goat, or the goat eat the cabbage, when left unattended. The computer uses a "Breadth-First Search" (BFS) algorithm to determine the minimum number of safe trips required. The program implements a FIFO (First-In, First-Out) queue system to ensure that route searching is conducted breadth-wise, or level by level. As long as the queue is not empty, the program continuously retrieves and examines the route at the front of the queue (using `popleft()`). If a new, safe branch is discovered from that route, it is added to the back of the queue (using `append()`).
   ```py
   def safe(s):
        f, w, g, c = s
        return not (w == g != f or g == c != f)

    start, goal = (0, 0, 0, 0), (1, 1, 1, 1)
    queue = deque([start])
    parent = {start: (None, None)}
    explored = 0
    while queue:
        s = queue.popleft()
        explored += 1
        if s == goal:
            break
        f = s[0]
        for i in range(4):                       # i = 0: alone, else carry item i
            if i != 0 and s[i] != f:
                continue
            ns = list(s)
            ns[0] = 1 - f
            if i:
                ns[i] = 1 - f
            ns = tuple(ns)
            if safe(ns) and ns not in parent:
                parent[ns] = (s, i)
                queue.append(ns)

    steps, s = [], goal
    while parent[s][0] is not None:
        prev, i = parent[s]
        steps.append((prev, i, s))
        s = prev
    return steps[::-1], explored
   ```
   In the result, program takes exactly 7 crossings for everyone to reach the other side of the river safely.
   <img src="Homework%209%20041126/gifs/2_wolf_goat_cabbage_bfs.gif" width="1500" alt="Alt text describing the GIF">

3. Eight Queens (DFS / Backtracking)
   The goal is to place 8 chess queens on a board so that none of them can attack each other. The program places them one by one, and if it makes a mistake (queens threaten each other), it goes back (backtracks) and tries a different spot. The program attempts to place queens row by row using `dfs(row)`. Whenever it finds a column position that is safe from attack (`if not attacked`), it places a queen (`board.append(c)`) and proceeds to explore the next row (`dfs(row + 1)`). However, if it reaches a dead end in a subsequent row—meaning no column is safe—the program backtracks by removing the most recently placed queen (`board.pop()`) and then shifts to try a different column in that same row.
   ```python
   def solve_n_queens(n=8, on_event=None, stop_at_first=False):
    """DFS row by row. on_event(board, kind) is called on 'place' and 'back'."""
    solutions, board = [], []

    def dfs(row):
        if row == n:
            solutions.append(board[:])
            return stop_at_first
        for c in range(n):
            if attacked(board, row, c):
                continue
            board.append(c)
            if on_event:
                on_event(board, "place")
            if dfs(row + 1):
                return True
            board.pop()
            if on_event:
                on_event(board, "back")
        return False

    dfs(0)
    return solutions
   ```

   In the result, program found a safe layout and noted that there are a total of 92 possible solutions.
   <img src="Homework%209%20041126/gifs/3_eight_queens_dfs.gif" width="1500" alt="Alt text describing the GIF">

4. NPC Chasing a Player (A Algorithm)
   Mimicking classic game mechanics, the computer employs the "A* (A-Star) algorithm" a highly intelligent and efficient method for calculating the shortest path to a target. During the search, whenever a branch path (nb) is encountered, the program calculates its score and adds it to a priority queue using `heapq.heappush()`. The command `heapq.heappop(heap)` then ensures that the program always selects and prioritizes the route with the lowest total score—the most promising one—first.
   ```python
   def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


   def astar_grid(grid, start, goal, on_step=None):
    """A* on a 4-connected grid, Manhattan heuristic. Returns (path, expanded)."""
    rows, cols = len(grid), len(grid[0])
    heap = [(manhattan(start, goal), 0, start)]
    g_cost, parent, closed = {start: 0}, {start: None}, set()
    while heap:
        _, g, cur = heapq.heappop(heap)
        if cur in closed:
            continue
        closed.add(cur)
        if on_step:
            on_step(cur, closed, set(g_cost) - closed)
        if cur == goal:
            path = []
            while cur is not None:
                path.append(cur)
                cur = parent[cur]
            return path[::-1], len(closed)
        r, c = cur
        for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1)):
            nb = (r + dr, c + dc)
            if not (0 <= nb[0] < rows and 0 <= nb[1] < cols) or grid[nb[0]][nb[1]] == "#":
                continue
            ng = g + 1
            if ng < g_cost.get(nb, float("inf")):
                g_cost[nb] = ng
                parent[nb] = cur
                heapq.heappush(heap, (ng + manhattan(nb, goal), ng, nb))
    return None, len(closed)
   ```

   In the result, the terminal displays the NPC recalculating its route as the player moves, ultimately managing to intercept the player on the 20th step.
   <img src="Homework%209%20041126/gifs/4_npc_chase_astar.gif" width="1500" alt="Alt text describing the GIF">


5. IC Circuit Routing
   This simulates the connection of small wires (nets) on a computer chip. The computer must connect corresponding points (such as pin A to pin A, pin B to pin B) across two different layers, without the wires colliding with one another or running into obstacles. We use the Lee algorithm, a wave expansion technique, from the starting point (S) to the destination point (T).<Br>
   
   The program begins its search from a starting point, S, and spreads gradually into all available empty spaces—much like ripples expanding in water (as illustrated by the distance values ​​1, 2, etc., radiating from S in the diagram). This expansion is managed using a deque (double-ended queue) to ensure it progresses uniformly, distance by distance (via `q.popleft()` and `q.append()`). <Br>
   
   Crucially, in addition to checking the adjacent cells—up, down, left, and right—the search also considers the possibility of transitioning to the opposite layer (represented as `(1 - l, r, c)`), which may provide a shortcut to bypass obstacles. Once this wave of distance values ​​reaches the target point, T, the program ceases its expansion and performs a "back-trace"—retracing the path by following the decreasing distance values ​​back toward S—to map out the shortest possible route for the cable.

   In the result, the terminal successfully connected 4 cable lines with a total cable length of 72.
   <img src="Homework%209%20041126/gifs/5_ic_routing.gif" width="1500" alt="Alt text describing the GIF">

# [Homework 11](https://github.com/ChristFarrell/_alg/blob/main/Homework/Homework%2011%20181126/NumMorteCalculus.py)

This homework was getting helped by AI Claude for understanding.<br>
AI Claude: https://claude.ai/share/0dab51b5-dfd6-4cf2-9261-20a0a7ce8449

On this homework, we compares two approaches in numerical calculus (for derivatives and integrals): 
- Deterministic Methods (Grid/Finite Difference) divide the space into regular segments. They are highly accurate in low dimensions (1D) but become unfeasible in high dimensions due to an exponential explosion in the number of points (the "curse of dimensionality"). 
- Monte Carlo methods, by contrast, use random sampling of points to estimate results; while slightly less precise in 1D, they remain fast and efficient even in 10 dimensions.

Case for 1D with the result of code:
```
ID: f = sin(x), f'(1) = cos(1), integral over [0, pi] = 2
```
Function: $f(x) = \sin(x)$   
Exact derivative at $x = 1$: $f'(1) = \cos(1) \approx 0.5403023058681398$   
Exact integral over $[0, \pi]$: $\int_0^\pi \sin(x)\,dx = [-\cos(x)]_0^\pi = 2$ 

1. [1] derivative (Deterministic - Central Difference): 
   - This code uses a numerical approximation of the limit-based definition of a derivative in calculus. However, since computers cannot compute the abstract concept of "approaching zero," we set the limit using $h = 10^{-5}$.
   
$$
f'(x) \approx \frac{f(x + h) - f(x - h)}{2h}
$$

   - Result: 0.5403023058569989 vs exact 0.5403023058681398 (accurate to 10 decimal places).

2. [1] Simpson & [1] Trapezoid (Deterministic — Numerical Integration): 
   - This code divides the interval $[0, \pi]$ into $n = 1000$ equally spaced segments. `integrate_simpson` employs a parabolic curve approximation (with weights 1, 4, 2, ..., 1), while `integrate_trapezoid` uses a linear trapezoidal approximation. 
   - Results: Simpson: 2.0000000000010827 (highly precise, error $10^{-12}$) and Trapezoid: 1.9999983550656624 (error $10^{-6}$).

3. [2] Monte Carlo (mc_integrate_1d)
   ```py
   x = rng.uniform(a, b, n)  # n = 100.000 random points in [0, pi]
   y = f(x) * (b - a)  # height of the function multiplied by the width of the base
   return y.mean(), y.std(ddof=1) / np.sqrt(n)
   ```
   From the code itself, the result shown as 
   - np.float64(2.001853853869716) is an integral estimate (close to `2`)
   - np.float64(0.0030598745539530056) is the *standard error*

Case for 3D with the result of code:
```
n-D: f = sum(x_i^2) on [0,1]^n, grad = 2x, integral = n/3
```
Function for $n=3$: $f(x_1, x_2, x_3) = x_1^2 + x_2^2 + x_3^2$ on a unit cube $[0, 1]^3$<br>
Exact gradient at a point $p = [0.5, 1.0, 2.0]$: $\nabla f(x) = [2x_1, 2x_2, 2x_3] = [1.0, 2.0, 4.0]$<br>
Exact integral over $[0, 1]^3$: $\iiint_{[0,1]^3} (x_1^2 + x_2^2 + x_3^2)\,dV = \frac{n}{3} = \frac{3}{3} = 1.0$<br>

1. [3] Gradient (Deterministic - Partial Derivatives): 
   - It shifts each axis $i$ by $\pm h$ using unit vectors $e[i] = h$ to calculate the partial derivatives one by one. 
   - Result: [1, 2, 4] vs. exact [1, 2, 4] (The result showing exact same result).

2. [3] grid integ (integrate_nd_grid - Deterministic Grid): 
   - It divides each axis into $m = 20$ midpoints (midpoint rule) and combines all axes using `itertools.product(*axes)`. The total number of points calculated is $m^n = 20^3 = 8,000$. 
   - Result: 0.9993750000000041 vs. the exact value of 1.0.

3. [4] Monte Carlo (mc_integrate_nd)
   ```py
   pts = rng.uniform(lower, upper, size=(n, lower.size))  # 200.000 3D points
   vol = np.prod(upper - lower)  # Volume of a space [0,1]^3 = 1
   y = f(pts) * vol
   return y.mean(), y.std(ddof=1) / np.sqrt(n)
   ```
   From the code itself, the result shown as 
   - np.float64(1.0003739846301933) is an integral estimate (close to `1`)
   - np.float64(0.001155793356015826) is the *standard error* 

Case for 10D with the result of code:
```
High dimension: grid is infeasible (20^10 points)
```
Function: $f(x_1, \dots, x_{10}) = \sum_{i=1}^{10} x_i^2$ on a hypercube $[0, 1]^{10}$<br>
Exact integral: $\frac{n}{3} = \frac{10}{3} \approx 3.3333333333333335$<br>

On this code, the grid can't be used properly because there are trillion points to be calculated and will taking many times. So we better use the Monte Carlo methods. It showing effective way and the error is only around 0.0015.
From the code itself, the result shown as 
- np.float64(3.334854891073146) is an integral estimate (close to `3.333...`)
- np.float64(0.002107491092276841) is the *standard error*

Now lets take explanation of the number 5 and 6. The concept still same but now we compare  Monte Carlo and Riemann sum.
```
f = lambda X: np.sum(X**2, axis=1)  # x1^2 + ... + xn^2
grid_m = {1: 1000, 2: 1000, 5: 20, 100: 2}  # points per axis for Riemann
# Integral of f = sum x_i^2 on [0,1]^n, exact = n/3
```
The function being integrated: $f(x_1, x_2, \dots, x_n) = x_1^2 + x_2^2 + \dots + x_n^2$ on a hypercube $[0, 1]^n$.<br>
Dimensions tested ($n$): $1\text{D}$, $2\text{D}$, $5\text{D}$, and $100\text{D}$.
Exact results: $\frac{n}{3}$   
- $n = 1 \rightarrow \frac{1}{3} \approx 0.333333$
- $n = 2 \rightarrow \frac{2}{3} \approx 0.666667$
- $n = 5 \rightarrow \frac{5}{3} \approx 1.666667$
- $n = 100 \rightarrow \frac{100}{3} \approx 33.333333$

Take a look on the Riemann sum result
```
=== 5. Riemann sum (f = sum x_i^2, [0,1]^n, exact = n/3) ===
n=  1  Riemann = 0.333333  exact = 0.333333
n=  2  Riemann = 0.666667  exact = 0.666667
n=  5  Riemann = 1.665625  exact = 1.666667
n=100  Riemann failed: grid needs 2^100 evaluations: infeasible
```
The Riemann Sum with an evaluation limit (integral) is a deterministic integration method that divides each dimensional axis into $m$ midpoints, incorporating a safety threshold of 50 million evaluation points to prevent the program from hanging. The Riemann sum can performs in low dimensions ($n = 1, 2, 5$), but fails completely at dimension $n = 100$.<br>

Now Monte Carlo result
```
=== 6. Monte Carlo (N = 1,000,000) ===
n=  1  MC = 0.333561 +/- 0.000298  exact = 0.333333
n=  2  MC = 0.666971 +/- 0.000422  exact = 0.666667
n=  5  MC = 1.666219 +/- 0.000666  exact = 1.666667
n=100  MC = 33.331593 +/- 0.002980  exact = 33.333333
```

The Monte Carlo implement different way. Instead of creating 1 million 100-dimensional points all at once in a single large array, this code processes them in chunks of 100,000 samples over 10 iterations. The sum (s) and the sum of squares (s2) are accumulated incrementally, allowing for the calculation of the mean and the standard error (np.sqrt(var / n_samples)) at the end.
```py
while done < n_samples:
     k = min(chunk, n_samples - done)
     y = f(rng.uniform(low, high, size=(k, low.size))) * vol
     s += y.sum()
     s2 += (y**2).sum()
     done += k
```

So in conlusion:
- 1D: The deterministic method (Simpson’s rule) is far more accurate than Monte Carlo. 
- 3D: Both remain fast and accurate, even though the grid now requires $20^3 = 8,000$ evaluations. 
- 10D: The grid-based method becomes infeasible ($20^{10}$ points), whereas Monte Carlo continues to perform efficiently using the same number of samples ($200,000$ points).
- Riemann sums work accurately in low dimensions offering high precision in 1D and 2D but, much like grid-based approaches, they fail to provide solutions in high dimensions. In contrast, Monte Carlo methods, when utilizing a chunking technique, remain effective even in dimensions as high as 100.

Result all
```
== 1D ==
[1] derivative : 0.5403023058569989 | exact 0.5403023058681398
[1] Simpson    : 2.0000000000010827 | exact 2
[1] Trapezoid  : 1.9999983550656624
[2] Monte Carlo: (np.float64(2.001853853869716), np.float64(0.0030598745539530056))

== 3-D ==
[3] gradient   : [1. 2. 4.] | exact [1. 2. 4.]
[3] grid integ : 0.9993750000000041 | exact 1.0
[4] Monte Carlo: (np.float64(1.0003739846301933), np.float64(0.001155793356015826))

== 10-D Monte Carlo ==
[4] (np.float64(3.334854891073146), np.float64(0.002107491092276841)) | exact 3.3333333333333335

=== 5. Riemann sum (f = sum x_i^2, [0,1]^n, exact = n/3) ===
n=  1  Riemann = 0.333333  exact = 0.333333
n=  2  Riemann = 0.666667  exact = 0.666667
n=  5  Riemann = 1.665625  exact = 1.666667
n=100  Riemann failed: grid needs 2^100 evaluations: infeasible

=== 6. Monte Carlo (N = 1,000,000) ===
n=  1  MC = 0.333561 +/- 0.000298  exact = 0.333333
n=  2  MC = 0.666971 +/- 0.000422  exact = 0.666667
n=  5  MC = 1.666219 +/- 0.000666  exact = 1.666667
n=100  MC = 33.331593 +/- 0.002980  exact = 33.333333
```

# [Homework 12](https://github.com/ChristFarrell/_alg/blob/main/Homework/Homework%2012%20251126/)

This homework was getting helped by AI Claude for understanding.<br>
AI Claude: https://claude.ai/share/e91ca98f-1f6c-4f7c-85a1-b8e0136f63f8

On this homework, we explain about the foundational pillars of computer science and mathematical logic through executable Python demonstrations and theoretical notes, arranged sequentially from mechanical proof systems to computational complexity.

1. Hilbert’s Dream: Mechanical Proof (`01Hilbert_inference_engine.py`)
David Hilbert asked whether mathematical theorem proving could be completely automated and whether a single formal system could prove every true statement (completeness).

* **Forward-Chaining Inference:** Implements a mechanical prover using **Modus Ponens** ($P$ and $P \Rightarrow Q$ yields $Q$) to deduce new facts from knowledge bases. The engine loops repeatedly until no new facts can be derived:
  ```python
  for premises, conclusions in rules:
      if all(p in facts for p in premises):          # Modus Ponens
          for c in conclusions:
              if c not in facts:
                  facts.add(c)
                  new_found = True
  ```
* **Tautologies as Theorems:** Evaluates truth tables across every possible Boolean assignment (`itertools.product`) to verify propositional axioms and laws like De Morgan's Law:
  ```python
  def is_tautology(formula, names):
      return all(formula(**dict(zip(names, vals)))
                 for vals in product([False, True], repeat=len(names)))
  ```
* **Limitations:** While forward chaining derives specific facts (such as deriving `ostrich` from `flies`, `lays_eggs`, and `long_legs`), it cannot automatically generate general algebraic laws, and Hilbert's dream of complete formal arithmetic is ultimately disproven by Gödel.

As the result, it printed as this:
```
05 - Hilbert's Dream: Mechanical Proof (Chapter 1)
==================================================
Hilbert asked: can theorem proving be automated, and can it prove EVERYTHING
that is true (completeness)?  Here is the simplest mechanical prover: forward
chaining with Modus Ponens
        P,  P => Q
        ----------
             Q
and a truth-table check showing what a logical "theorem" (tautology) is.

Run:  python 05_inference_engine.py

Knowledge base 1: facts A, B
  --- round 1 ---
  A  and  rule  =>  E
  B  and  rule  =>  F
  --- round 2 ---
  E & F  and  rule  =>  H
  --- round 3 ---
  nothing new: done.
  derived H? True

Knowledge base 2: animals  (flies, lays_eggs, long_legs)
  --- round 1 ---
  flies & lays_eggs  and  rule  =>  bird
  bird & long_legs  and  rule  =>  ostrich
  --- round 2 ---
  nothing new: done.
  derived ostrich? True

The Hilbert-style axioms of propositional logic are tautologies:
  p -> (q -> p)                                 tautology: True
  (p -> (q -> r)) -> ((p -> q) -> (p -> r))     tautology: True
  (~p -> ~q) -> (q -> p)                        tautology: True

A law such as De Morgan's is a theorem too:
  ~(p & q) == (~p | ~q)   tautology: True

Limits
------
The engine only derives single facts (like 'H'), not general LAWS such as
De Morgan's - that needs axioms plus richer rules.  And Goedel (next file)
showed that for arithmetic, NO fixed set of axioms and rules can derive
every true statement.  Hilbert's completeness hope fails.0000s
```
2. Russell, Peano, and Gödel (`02Godel_incompleteness.py`)
This module traces the crisis in the foundations of mathematics and Kurt Gödel's 1931 Incompleteness Theorem.

* **Russell's Paradox:** Models sets as membership predicates ($R = \{x \mid x \notin x\}$), demonstrating that evaluating $R(R)$ causes infinite recursion ($\neg R(R)$), proving naive set theory is inconsistent:
  ```python
  def russell():
      R = lambda x: not x(x)
      sys.setrecursionlimit(200)
      try:
          return R(R)
      except RecursionError:
          return "no answer: R(R) = not R(R) never settles"
  ```
* **Peano Arithmetic:** Constructs natural numbers, addition, and multiplication purely from `ZERO` and a successor wrapper `S(x)` using recursive axioms ($x + 0 = x$ and $x + S(y) = S(x + y)$):
  ```python
  ZERO = Nat()
  S = lambda x: Nat(x)

  def add(x, y):
      return x if y.pred is None else S(add(x, y.pred))       # axioms 3, 4

  def mul(x, y):
      return ZERO if y.pred is None else add(mul(x, y.pred), x)  # axioms 5, 6
  ```
* **Gödel Numbering & Self-Reference:** Encodes logical formulas into unique integers using prime factorization ($2^{c_1} \cdot 3^{c_2} \cdot 5^{c_3} \dots$) so arithmetic can talk about formulas. By substituting a template's own Gödel number `g` into itself, the code constructs a statement $G$ that mathematically asserts, *"The formula with my own Gödel number is not provable"*:
  ```python
  def build_goedel_sentence():
      template = "not Provable(sub(x,x))"       # T(x): "sub(x,x) is not provable"
      g = enc(template)                         # the REAL number of the template
      G = template.replace("x", str(g))         # G = T(g)
      return template, g, G
  ```
  Because $G$ cannot be false without making the system inconsistent, $G$ must be true yet unprovable.

As the result, it printed as this:
```
06 - Russell, Peano and Goedel (Chapter 2)
==========================================
Three ideas, each with a small demo:
  1. Russell's paradox  - naive set theory is inconsistent.
  2. Peano arithmetic   - numbers defined only from 0 and successor S.
  3. Goedel numbering + self-reference - the trick behind incompleteness.

Run:  python 06_godel_incompleteness.py

1. Russell's paradox
  R = {x | x not in x};  evaluating 'R in R' -> no answer: R(R) = not R(R) never settles
  barber consistent if he shaves himself? False
  barber consistent if he does not?       False
  -> both assumptions fail: naive set theory needs repair (ZFC).

2. Peano arithmetic from 0 and S only
  3 + 4 = 7    3 * 4 = 12
  axiom 1: 0 is never a successor -> True
  axiom 3: x + 0 = x for x in 0..5 -> True
  axiom 4: x + S(y) = S(x+y) for x,y in 0..5 -> True

3. Goedel numbering: statements about formulas become statements about numbers
  '0=0'      -> 12717347482564861054... (78 digits)
  'Ax x=x'   -> 62872582070253478854... (398 digits)
  (decoding recovers the formula, so a number can 'talk about' a formula)

  template T(x) = not Provable(sub(x,x))
  g = godel number of T  = 413187...5177  (53 digits)
  G = T(g)               = not Provable(sub(413187...5177,413187...5177))
  the number inside G's claim, sub(g,g)  = 118332...8937
  the godel number of G itself            = 118332...8937
  equal? -> True
  So G literally says: 'the formula with MY OWN number is not provable'.

Why that matters (Goedel 1931)
------------------------------
(The code above checks the self-reference. The next paragraph is the theorem
itself, which cannot be run - it is a statement about every consistent system.)

If the system proves G, then it proves something false (G says it is unprovable),
so the system would be inconsistent.  If it is consistent, G is true but
unprovable.  Hence any consistent system containing Peano arithmetic has true
statements it cannot prove.  Compare: Turing's halting proof uses the same
diagonal self-reference (see 04_turing_machine.py).

Note: Goedel's COMPLETENESS theorem (1929) is about first-order logic alone and
is not contradicted - adding Peano arithmetic is what makes proving
'Provable' expressible.
```

3. Lambda Calculus (`03Calculus_lambda_calculus.py`)
Developed by Alonzo Church, Lambda Calculus defines computation purely through anonymous functions ($\lambda x. M$) and $\beta$-reduction (function application) without built-in numbers, booleans, or loops.

* **Church Encodings:** Booleans are functions that select between two arguments, and natural numbers represent applying a function $f$ to $x$ a total of $n$ times:
  ```python
  TRUE  = lambda t: lambda f: t
  FALSE = lambda t: lambda f: f

  ZERO  = lambda f: lambda x: x
  SUCC  = lambda n: lambda f: lambda x: f(n(f)(x))
  ADD   = lambda m: lambda n: n(SUCC)(m)
  MUL   = lambda m: lambda n: lambda f: m(n(f))
  ```
* **Recursion via the Y Combinator:** Because lambda functions have no names, the strict-evaluation fixed-point combinator (`Y`) passes a function to itself to enable recursion for factorials (`FACT`) and Fibonacci numbers (`FIB`):
  ```python
  Y = lambda f: (lambda x: f(lambda v: x(x)(v)))(lambda x: f(lambda v: x(x)(v)))

  FACT = Y(lambda self: lambda n:
           IF(IS_ZERO(n))
             (lambda _: SUCC(ZERO))                       # 0! = 1
             (lambda _: MUL(n)(self(PRED(n))))            # n! = n * (n-1)!
             (NIL))
  ```
* **Undecidability:** Highlights Church's 1936 result that no general algorithm can determine whether two lambda expressions are equivalent—the functional counterpart to Turing's Halting Problem.

As the result, it printed like this:
```
03 - Lambda Calculus (Alonzo Church)
====================================
The whole language has only two ingredients:
    (lambda x. M)     an anonymous function
    (M N)             applying M to N
and one computation rule, beta-reduction:   (lambda x. M) N  ->  M[x := N]

There are NO built-in booleans, numbers, or lists.  Everything is encoded
with functions.  Python lambdas are close enough to run these encodings.

Run:  python 03_lambda_calculus.py

Booleans
  IF TRUE  'yes' 'no' = yes
  IF FALSE 'yes' 'no' = no
  AND(T,F) = False   OR(T,F) = True   NOT(T) = False

Arithmetic on Church numerals
  2 + 3  = 5
  2 * 3  = 6
  2 ^ 3  = 8
  3 - 2  = 1
  is 0 zero? True    is 3 zero? False

Pairs and lists
  FIRST(pair) = left   SECOND(pair) = right
  list [1,2,3] -> [1, 2, 3]

Recursion via the Y combinator (no function has a name!)
  5!      = 120
  fib(10) = 55

Church's negative result (1936)
-------------------------------
There is no algorithm that decides whether two lambda terms are
beta-convertible (equal).  Deciding whether two functions behave the same
is impossible in general - a sibling of Turing's halting problem.
```

4. Finite State Machines, Turing Machines & The Halting Problem (`04FSM_turing_machine.py`)
This script bridges hardware-like state machines with the theoretical limits of computation.

* **Deterministic Finite Automata (DFA):** Recognizes regular languages (such as strings with an even number of `0`s) using fixed states and zero external memory:
  ```python
  even_zeros = DFA("even", ["even"], {
      ("even", "0"): "odd",  ("even", "1"): "even",
      ("odd",  "0"): "even", ("odd",  "1"): "odd",
  })
  ```
  Using the Myhill-Nerode theorem (`distinct_prefix_classes`), the script proves why DFAs cannot recognize context-free languages like $a^n b^n$: the number of required states grows infinitely with input length.
* **Turing Machines:** Extends a DFA with an infinite read/write tape and bidirectional movement (`L`, `R`, `-`). The `ANBNCN` machine recognizes $a^n b^n c^n$ by repeatedly crossing out one `a` as `X`, one `b` as `Y`, and one `c` as `Z` across passes:
  ```python
  new_state, write, move = self.delta[(state, symbol)]
  tape[head] = write
  head += {"L": -1, "R": 1, "-": 0}[move]
  ```
* **The Halting Problem:** Uses diagonalization (`make_paradox`) to feed any candidate halting-detector `halts` into an adversarial program that does the exact opposite of what `halts` predicts—proving no Turing machine can decide halting for all programs:
  ```python
  def make_paradox(halts):
      def paradox(program):
          if halts(program, program):
              while True:           # predicted to halt  -> loop forever
                  yield
          else:
              return                # predicted to loop  -> halt at once
              yield
      return paradox
  ```

As the result, it printed like this:
```
04 - Finite State Machine  ->  Turing Machine  ->  Halting Problem
===================================================================
Part 1  A finite state machine (DFA) has states but no memory.  It recognises
        REGULAR languages only (Chomsky Type 3).
Part 2  Add an unbounded tape the machine can read AND write, and you get a
        Turing machine:  Turing machine = finite state machine + tape.
        Formally (Q, Sigma, Gamma, delta, q0, q_accept, q_reject) with
            delta : Q x Gamma -> Q x Gamma x {L, R, -}
        The tape is memory, so it can recognise a^n b^n c^n and, by the
        Church-Turing thesis, anything computable.
Part 3  Even so, some questions no Turing machine can answer: the halting problem.

Run:  python 04_fsm_and_turing_machine.py

======================================================================
PART 1 - Finite state machines
======================================================================

Even number of 0s
  ''           -> True   (matches regex too)
  '1'          -> True   (matches regex too)
  '0'          -> False   (matches regex too)
  '010'        -> True   (matches regex too)
  '1001'       -> True   (matches regex too)
  '10100'      -> False   (matches regex too)

a*
  ''           -> True   (matches regex too)
  'a'          -> True   (matches regex too)
  'aaaa'       -> True   (matches regex too)
  'ab'         -> False   (matches regex too)

a+ b+
  'ab'         -> True   (matches regex too)
  'aabbb'      -> True   (matches regex too)
  'a'          -> False   (matches regex too)
  'ba'         -> False   (matches regex too)
  'abab'       -> False   (matches regex too)

Trace of even_zeros on '1001':
    even --1--> even
    even --0--> odd
    odd --0--> even
    even --1--> even

Why a DFA cannot recognise a^n b^n  (computed, Myhill-Nerode)
  Two prefixes are 'different' if some suffix accepts one but not the other.
  A DFA needs at least one state per mutually-different prefix.
    N=1  a^n b^n needs >=  3 states   |   even-0s needs >= 2
    N=2  a^n b^n needs >=  5 states   |   even-0s needs >= 2
    N=3  a^n b^n needs >=  7 states   |   even-0s needs >= 2
    N=4  a^n b^n needs >=  9 states   |   even-0s needs >= 2
    N=5  a^n b^n needs >= 11 states   |   even-0s needs >= 2
    N=6  a^n b^n needs >= 13 states   |   even-0s needs >= 2
  The a^n b^n bound grows without limit; even-0s stays at 2 (our 2-state DFA).

======================================================================
PART 2 - From FSM to Turing machine
======================================================================
  even_zeros rebuilt as a Turing machine, compared on 511 strings: identical = True
  (An FSM is a Turing machine that never writes and only moves right.)

  With writing and moving left, we can do what no FSM can: a^n b^n c^n
    ''             -> accept
    'abc'          -> accept
    'aabbcc'       -> accept
    'aaabbbccc'    -> accept
    'ab'           -> reject
    'aabbc'        -> reject
    'abcabc'       -> reject
    'abcc'         -> reject
    'cba'          -> reject

  Trace on 'abc':
    step   0  state=q0      head= 0  tape=abc
    step   1  state=q1      head= 1  tape=Xbc
    step   2  state=q2      head= 2  tape=XYc
    step   3  state=q3      head= 1  tape=XYZ
    step   4  state=q3      head= 0  tape=XYZ
    step   5  state=q0      head= 1  tape=XYZ
    step   6  state=q4      head= 2  tape=XYZ
    step   7  state=q4      head= 3  tape=XYZ

======================================================================
PART 3 - What no Turing machine can do
======================================================================
A Turing machine that never halts on 'a':
  running with a 1000-step limit -> timeout

Candidate halting-deciders, each attacked by its own paradox program:
  always answers True          predicts halts | paradox(paradox) really loops forever | wrong: True
  always answers False         predicts loops | paradox(paradox) really halts         | wrong: True
  simulate 1000 steps          -> crashed (RecursionError): it cannot even answer for paradox

Why a step budget cannot work: 'slow' halts, 'forever' does not.
  budget      1,000:  slow -> running   forever -> running
  budget    100,000:  slow -> running   forever -> running
  budget 10,000,000:  slow -> halted    forever -> running
  At small budgets the two look identical; no fixed budget works for all programs.
```

5. Formal Grammars and the Chomsky Hierarchy (`05Chomsky_grammar.py`)
Noam Chomsky classified formal languages into four nested levels based on the structure of their symbol-rewriting rules (`UPPERCASE` non-terminals expand into `lowercase` terminals).

* **Type 3 (Regular) & Type 2 (Context-Free):** Type 3 uses right-linear rules ($A \to aB \mid a$) matched by Finite Automata, while Type 2 expands single non-terminals ($A \to \gamma$) to handle nested structures like $a^n b^n$ and English syntax trees:
  ```python
  regular = G({"S": ["A"], "A": ["a A", "B"], "B": ["b B", "b"]})
  context_free = G({"S": ["a S b", "a b"]})
  ```
* **Type 1 (Context-Sensitive) & Type 0 (Unrestricted):** Type 1 allows rules with surrounding context ($\alpha A \beta \to \alpha \gamma \beta$). By adding a symbol-swapping rule (`"C B": ["B C"]`), the grammar reorders symbols to generate $a^n b^n c^n$, which no context-free grammar can produce:
  ```python
  context_sensitive = G({
      "S":   ["a B C", "a S B C"],
      "C B": ["B C"],
      "a B": ["a b"], "b B": ["b b"], "b C": ["b c"], "c C": ["c c"],
  })
  ```
  Type 0 removes all restrictions on production rules ($\alpha \to \beta$), matching the full power of a Turing Machine.

As the result, it printed like this:
```
02 - Formal Grammars and the Chomsky Hierarchy
==============================================
A grammar generates a language by repeatedly rewriting symbols using rules.

  Type 3  Regular            A -> aB | a            machine: finite automaton   e.g. a^n b^m
  Type 2  Context-free       A -> gamma             machine: pushdown automaton e.g. a^n b^n
  Type 1  Context-sensitive  aAb -> a gamma b       machine: linear-bounded TM  e.g. a^n b^n c^n
  Type 0  Unrestricted       alpha -> beta          machine: Turing machine

Convention used here: UPPERCASE symbols are non-terminals (they must be rewritten),
lowercase symbols are terminals (the final output).

Run:  python 02_grammar.py

English sentences (context-free):
   a dog eats the cat
   the dog chases a dog
   a cat chases the dog

One derivation, step by step (a^n b^n):
    S
    a S b
    a a S b b
    a a a S b b b
    a a a a b b b b

One derivation of a^n b^n c^n (watch the C B -> B C swaps):
    S
    a S B C
    a a S B C B C
    a a S B B C C
    a a a S B C B B C C
    a a a S B B C B C C
    a a a a S B C B B C B C C
    a a a a a B C B C B B C B C C
    a a a a a B C B C B B B C C C
    a a a a a b C B C B B B C C C
    a a a a a b C B B C B B C C C
    a a a a a b C B B B C B C C C
    a a a a a b B C B B C B C C C
    a a a a a b B C B B B C C C C
    a a a a a b B B C B B C C C C
    a a a a a b b B C B B C C C C
    a a a a a b b b C B B C C C C
    a a a a a b b b B C B C C C C
    a a a a a b b b B B C C C C C
    a a a a a b b b b B C C C C C
    a a a a a b b b b b C C C C C
    a a a a a b b b b b c C C C C
    a a a a a b b b b b c c C C C
    a a a a a b b b b b c c c C C
    a a a a a b b b b b c c c c C
    a a a a a b b b b b c c c c c

Checking generated strings against recognisers:
  a^n b^m      ['b', 'aabbbbbbbb', 'ab', 'abbbb', 'aaaaabb']  all valid: True
  a^n b^n      ['ab', 'ab', 'ab', 'aaabbb', 'ab']  all valid: True
  a^n b^n c^n  ['aaabbbccc', 'abc', 'abc', 'abc', 'aabbcc']  all valid: True
```

6. Cook’s Theorem, SAT, and P vs NP (`06Cook_sat_np.py` & `06-庫克的證明.md`)
The final section examines computational complexity—specifically the boundary between problems that are easy to verify and problems that are easy to solve.

* **P vs NP:** **P** consists of problems solvable in polynomial time by a deterministic Turing machine, while **NP** consists of problems whose candidate solutions ("certificates") can be verified in polynomial time (or solved in polynomial time by a Nondeterministic Turing Machine). For SAT, checking an assignment takes one linear pass (`check`), whereas brute-force solving requires $2^n$ attempts (`brute_force_sat`):
  ```python
  def check(cnf, assignment):
      """Verify a certificate: polynomial time (one pass over the formula)."""
      return all(any(assignment[abs(l)] == (l > 0) for l in clause) for clause in cnf)
  ```
* **Reductions:** Demonstrates how to solve problem $A$ by translating its input into problem $B$, running $B$'s solver, and converting the output back (`oa = b2a(b(a2b(ia)))`). Both `06-庫克的證明.md` (using Mixed Integer Programming) and `06Cook_sat_np.py` (using a DPLL SAT solver) solve the **n-queens puzzle** by encoding row, column, and diagonal attacks as constraints:
  ```python
  # No two queens on the same row, column, or diagonal (queens_to_sat)
  if (r1, c1) < (r2, c2) and (r1 == r2 or c1 == c2 or abs(r1 - r2) == abs(c1 - c2)):
      cnf.append([-var(r1, c1), -var(r2, c2)])
  ```
* **The Cook-Levin Theorem:** Proves that **Boolean Satisfiability (SAT)** is **NP-complete** by showing that *any* Nondeterministic Turing Machine computation over $K$ steps and $L$ tape cells can be encoded into a polynomial-sized Conjunctive Normal Form (CNF) formula using three families of Boolean variables:
  ```python
  T = lambda i, j, k: var("T", i, j, k)      # cell i holds symbol j at step k
  H = lambda i, k:    var("H", i, k)         # head at cell i at step k
  Q = lambda q, k:    var("Q", q, k)         # machine in state q at step k
  ```
  Because finding a satisfying assignment simulates an accepting computation path of any NP machine, a polynomial-time SAT solver would immediately solve every problem in NP ($\text{P} = \text{NP}$).
  
As the result, it printed like this:
```
07 - Cook, SAT, P vs NP and Reductions (Chapter 6)
==================================================
P   : problems a deterministic machine SOLVES in polynomial time.
NP  : problems whose answer can be CHECKED in polynomial time
        (equivalently, solved by a nondeterministic machine in poly time).
Cook (1971): SAT is NP-complete - every NP problem reduces to SAT.
So a fast SAT solver would give a fast solver for ALL of NP (P = NP).

Run:  python 07_cook_sat_np.py

1. Checking vs solving: (x or y) and (x or not z)
  assignment (0, 1, 1) -> False   (instant to verify)
  assignment (0, 1, 0) -> True   (instant to verify)
  brute-force solution: {1: False, 2: True, 3: False}

  Brute force time vs number of variables (hard formula, no solution):
    n=10    0.006s
    n=14    0.077s
    n=18    1.044s
    n=20    4.364s
  measured speed: about 240,275 assignments/second
  growth per +1 variable (n=18 -> 20): x2.04
  1024 variables = 2^1024 (a 309-digit number) tries
  at this speed: about 10^295 years (the universe is ~1.4 x 10^10 years old)

2. Reduction: solve 6-queens by turning it into SAT
  6-queens became a SAT formula with 36 variables and 296 clauses
  . Q . . . . 
  . . . Q . . 
  . . . . . Q 
  Q . . . . . 
  . . Q . . . 
  . . . . Q . 
  independently verified (6 queens, no shared row/col/diagonal): True
  The solver knows nothing about chess - the reduction did the translation.

3. Subset sum: a certificate is checked instantly
  numbers=[3, 34, 4, 12, 5, 2] target=9 -> pick [4, 5]
  verify: True

4. Cook-Levin on a real nondeterministic machine (accepts strings containing '11')
  input 0110: formula has 298 vars, 998 clauses -> SAT=True   machine accepts=True   agree: True
  accepting computation recovered from the satisfying assignment:
    step 0: state=q0  head=0  tape=0110_
    step 1: state=q0  head=1  tape=0110_
    step 2: state=q1  head=2  tape=0110_
    step 3: state=qa  head=2  tape=0110_
    step 4: state=qa  head=2  tape=0110_
    step 5: state=qa  head=2  tape=0110_
  input 1011: formula has 298 vars, 998 clauses -> SAT=True   machine accepts=True   agree: True
  input 1010: formula has 298 vars, 998 clauses -> SAT=False   machine accepts=False   agree: True
  input 0101: formula has 298 vars, 998 clauses -> SAT=False   machine accepts=False   agree: True

  Formula size as the computation grows (K steps, L cells), measured:
    K=L= 4:    195 variables,     634 clauses
    K=L= 8:    739 variables,    2636 clauses
    K=L=16:   2883 variables,   11536 clauses
    K=L=32:  11395 variables,   54296 clauses
  clause growth per doubling of K and L: x4.2, x4.4, x4.7
  The factor drifts toward 8 (= 2^3): the size is cubic, dominated by the K*L^2
  pairwise 'at most one head position' clauses.  A polynomial has a fixed factor like
  this per doubling; an exponential formula would square its size instead.

What the code shows vs. what it cannot show
-------------------------------------------
Shown by running: the formula grows polynomially with K and L, and it is
satisfiable exactly when the machine accepts, so a SAT solver "runs" the
nondeterministic machine.  Cook's theorem is the claim that this works for
EVERY NP machine and input; that general proof is mathematics, not a program.
Whether SAT can be solved in polynomial time (P = NP) is still open.
```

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