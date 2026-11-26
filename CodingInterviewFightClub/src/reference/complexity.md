# Reference: Asymptotic Complexity and Mathematical Foundations

Asymptotic analysis provides a machine-independent framework for characterizing algorithmic resource consumption as input size $n \to \infty$.

## 1. Asymptotic Notation

Given non-negative functions $f(n)$ and $g(n)$:

- **Upper Bound ($O$):** $f(n) = O(g(n))$ if there exist positive constants $c > 0$ and $n_0 \ge 0$ such that $f(n) \le c \cdot g(n)$ for all $n \ge n_0$.
- **Lower Bound ($\Omega$):** $f(n) = \Omega(g(n))$ if there exist $c > 0$ and $n_0 \ge 0$ such that $f(n) \ge c \cdot g(n)$ for all $n \ge n_0$.
- **Tight Bound ($\Theta$):** $f(n) = \Theta(g(n))$ if and only if $f(n) = O(g(n))$ and $f(n) = \Omega(g(n))$.
- **Strict Upper Bound ($o$):** $f(n) = o(g(n))$ if $\lim_{n \to \infty} f(n)/g(n) = 0$.

By the change-of-base identity $\log_a n = \log_b n / \log_b a$, logarithm bases differ only by a constant factor and are omitted inside asymptotic notation.

## 2. Logarithmic Halving Identity

Binary search and balanced tree operations rely on the inverse relationship between exponentiation and logarithms:

$$
\log_2 n = k \iff 2^k = n
$$

Halving a search domain of cardinality $n$ requires $\lceil \log_2 n \rceil$ iterations to reach a singleton interval. For $n = 10^9$, $\lceil \log_2(10^9) \rceil = 30$, compared to $10^9$ steps for a linear scan.

## 3. Core Summations

**Arithmetic Series** (nested triangular loops over $0 \le i < j < n$):

$$
\sum_{i=1}^{n} i = \frac{n(n+1)}{2} = \Theta(n^2)
$$

**Geometric Series** (repeated doubling or halving with ratio $r \ne 1$):

$$
\sum_{i=0}^{k} 2^i = 2^{k+1} - 1, \qquad \sum_{i=0}^{\infty} r^i = \frac{1}{1 - r} \quad (|r| < 1)
$$

**Harmonic Series** (divisor enumeration and sieve-style loops):

$$
H_n = \sum_{i=1}^{n} \frac{1}{i} = \ln n + O(1) = \Theta(\log n)
$$

## 4. Recurrences and the Master Theorem

For a divide-and-conquer recurrence of the form

$$
T(n) = a\,T\!\left(\frac{n}{b}\right) + f(n) \qquad (a \ge 1,\; b > 1)
$$

compare $f(n)$ asymptotically against the watershed function $n^{\log_b a}$:

| Case | Condition | Asymptotic Solution |
|---|---|---|
| 1 | $f(n) = O\!\left(n^{\log_b a - \varepsilon}\right)$ for some $\varepsilon > 0$ | $T(n) = \Theta\!\left(n^{\log_b a}\right)$ |
| 2 | $f(n) = \Theta\!\left(n^{\log_b a} \log^k n\right)$ for $k \ge 0$ | $T(n) = \Theta\!\left(n^{\log_b a} \log^{k+1} n\right)$ |
| 3 | $f(n) = \Omega\!\left(n^{\log_b a + \varepsilon}\right)$ and $a f(n/b) \le c f(n)$ for $c < 1$ | $T(n) = \Theta(f(n))$ |

Examples appearing throughout this monograph:

- **Binary Search:** $T(n) = T(n/2) + O(1)$ gives $a=1, b=2, n^{\log_2 1} = 1$, matching Case 2 ($k=0$): $T(n) = \Theta(\log n)$.
- **Merge Sort:** $T(n) = 2T(n/2) + \Theta(n)$ gives $a=2, b=2, n^{\log_2 2} = n$, matching Case 2 ($k=0$): $T(n) = \Theta(n \log n)$.
- **Binary Search on an Answer Domain $[L, R]$:** Evaluating a feasibility predicate of cost $O(f(n))$ at each of $\lceil \log_2(R - L + 1) \rceil$ probes yields $T(n) = O(f(n) \log(R - L))$.

## 5. Growth Rate Reference Table

| Complexity Class | Classification | Representative Mechanism | Practical Bound ($10^8$ ops/s) |
|---|---|---|---|
| $O(1)$ | Constant | Hash lookup, bitwise arithmetic | Arbitrary |
| $O(\log n)$ | Logarithmic | Binary search, balanced BST | $n \le 10^{18}$ |
| $O(\sqrt{n})$ | Sublinear | Trial division, square-root decomposition | $n \le 10^{12}$ |
| $O(n)$ | Linear | Two pointers, sliding window, linear DP | $n \le 10^7$ |
| $O(n \log n)$ | Linearithmic | Comparison sort, segment tree batch | $n \le 10^6$ |
| $O(n^2)$ | Quadratic | 2D table DP, all-pairs comparison | $n \le 5 \times 10^3$ |
| $O(2^n)$ | Exponential | Subset enumeration, bitmask DP | $n \le 22$ |
| $O(n!)$ | Factorial | Permutation backtracking | $n \le 11$ |

## 6. Auxiliary Space and Amortized Analysis

- **Auxiliary Space:** Memory allocated beyond the input and required output, including recursion call-stack frames ($O(h)$ for a tree of height $h$). Rolling arrays reduce an $m \times n$ DP table to $O(\min(m, n))$ auxiliary space when row $i$ depends solely on row $i - 1$.
- **Amortized Cost:** When a sequence of $n$ operations incurs occasional expensive work (such as doubling a dynamic array at capacities $1, 2, 4, \dots, 2^k$), the geometric series bounds total copying work by $2^{k+1} - 1 < 2n$, yielding $O(1)$ amortized cost per operation. The same potential argument governs monotonic stacks, monotonic deques, and union-find with path compression.
