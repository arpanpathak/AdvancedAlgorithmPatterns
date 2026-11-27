# 1.0 Pattern Primer: The Binary Search Theorem

Every problem in this chapter is a **search problem**, which admits two primary algorithmic strategies:

1. **Exhaustive scan:** inspect every candidate in the domain. The running time scales linearly with the *size of the candidate space*.
2. **Binary search:** exploit **order structure** in the candidate space to eliminate *half* of the remaining candidates at each step. The running time scales with the *logarithm* of the candidate space size.

<figure>
<img src="../figures/ch01_pattern_primer.svg" alt="Pattern Primer: The Binary Search Theorem diagram"/>
</figure>

The structural property required for halving is **monotonicity**. This section states the underlying theorem, establishes the two standard implementation templates used throughout the chapter, and identifies the primary sources of off-by-one and overflow defects.

<div class="callout keyidea">
<span class="label">Key idea</span>

Binary search does not require a sorted array in memory. It requires only an ordered domain $D$ and a monotone predicate $P: D \to \{\text{false}, \text{true}\}$ whose truth value flips at most once. Locating that single transition boundary takes $O(\log |D|)$ predicate evaluations.

</div>

## The theorem

Consider a 10-element candidate range `0..9` where values `0` through `5` fail a test (`false`) and values `6` through `9` pass (`true`). Testing the midpoint `5` returns `false`, which immediately proves that `0` through `5` all fail and discards the entire left half in one probe. Formally, let $D$ be a finite, totally ordered set of candidates (with size $|D|$, such as array indices or an integer interval $[L, R]$ from lower bound $L$ to upper bound $R$), and let $P(x)$ be a Boolean test on candidate $x \in D$.

> **Binary Search Theorem.** Let $P(x)$ be a predicate defined on a finite, totally ordered domain $D$ (such as an array index range or an integer interval $[L, R]$). If $P$ is *monotone* (that is, $P(x) \Rightarrow P(x')$ for all $x' \ge x$), then either $P$ is identically false on $D$, or there exists a unique **boundary** $b^{\star} = \min\{x \in D : P(x)\}$ that can be found by interval halving in $O(\log |D|)$ predicate evaluations.

Equivalently, a monotone predicate partitions the domain into a false prefix followed by a true suffix:

```
P(x):   F F F F F T T T T T T
              ^
              b* = first true
```

In algorithmic terms, this single flip point $b^{\star}$ means that every probe at `mid` eliminates either `[left, mid]` or `(mid, right)` without ever discarding the answer. The symmetric form (an anti-monotone predicate, where $P(x) \Rightarrow P(x')$ for all $x' \le x$) behaves identically: the search locates the **last true** element rather than the first true element. Both orientations occur in this chapter.

**Proof of termination and correctness.** Let $n = |D|$ denote the number of initial candidates. Binary search maintains the loop invariant that all indices strictly less than `left` satisfy $\neg P(x)$ while `right` satisfies $P(\text{right})$ (or lies just past the domain if no element satisfies $P$). Each iteration evaluates $P(\text{mid})$. If $P(\text{mid})$ is false, the boundary must lie strictly to the right of `mid`, so `left` advances to `mid + 1`. If $P(\text{mid})$ is true, the boundary lies at or to the left of `mid`, so `right` contracts to `mid`. In either case the interval $[left, right)$ strictly halves. Let $k$ be the number of halving iterations; by the identity $2^k \ge n \iff k \ge \log_2 n$, after at most $\lceil \log_2 n \rceil$ iterations the interval length drops to `1` and collapses to the single point $b^{\star}$. See [Reference §2](../reference/complexity.md) for the recurrence derivation.

The table below traces how the half-open interval `[left, right)` contracts on a 10-element domain where the predicate flips from `false` to `true` at index `6`:

| Iteration | `left` | `right` | Active interval `[left, right)` | `mid` | $P(\text{mid})$ | Update rule | Eliminated half |
|---|---|---|---|---|---|---|---|
| 1 | `0` | `10` | `[0, 10)` (10 candidates) | `5` | `false` | `left = mid + 1 = 6` | `[0, 5]` (all `false`) |
| 2 | `6` | `10` | `[6, 10)` (4 candidates) | `8` | `true` | `right = mid = 8` | `(8, 10)` (redundant `true`) |
| 3 | `6` | `8` | `[6, 8)` (2 candidates) | `7` | `true` | `right = mid = 7` | `(7, 8)` (redundant `true`) |
| 4 | `6` | `7` | `[6, 7)` (1 candidate) | `6` | `true` | `right = mid = 6` | terminates: `left == right == 6` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

When <code>right - left == 1</code>, floor division sets <code>mid = left</code>. If the false branch assigned <code>left = mid</code> instead of <code>left = mid + 1</code>, the interval would never shrink and the loop would diverge. Conversely, when searching for the <em>last true</em> element on an inclusive range <code>[left, right]</code>, the midpoint must bias upward (<code>left + (right - left + 1) / 2</code>) so that <code>left = mid</code> always makes strict progress.

</div>

## Template A: Lower-bound ("first true") search

Template A serves as the foundation for Koko Eating Bananas, Capacity To Ship Packages, First Bad Version, House Robber IV, Search Insert Position, and the rotated-array problems:

```kotlin
// Find the smallest x in [lo, hi) such that predicate(x) is true.
// Invariant: predicate(lo) == false (or lo is "too small"), predicate(hi) == true (or hi is "big enough").
fun lowerBound(lo: Int, hi: Int, predicate: (Int) -> Boolean): Int {
    var left = lo
    var right = hi            // right is EXCLUSIVE: candidate space is [left, right)
    while (left < right) {    // stop when the interval has exactly one element
        val mid = left + (right - left) / 2   // overflow-safe midpoint
        if (predicate(mid)) right = mid       // mid is true  -> boundary is at or left of mid
        else                left = mid + 1    // mid is false -> boundary is strictly right of mid
    }
    return left               // left == right == b*
}
```

Three design details are essential to this template:

- **Half-open interval `[left, right)`.** Setting `right = hi` guarantees that `right` always bounds the candidate answer, and the termination condition `left < right` stops at the exact moment `left == right`. Using an inclusive upper bound `right = hi - 1` requires `left <= right` and introduces additional boundary conditions.
- **Asymmetric update (`left = mid + 1` vs. `right = mid`).** Because integer division truncates toward zero, `mid` can equal `left` when `right - left == 1`, whereas `mid` is strictly less than `right`. Advancing `left` to `mid + 1` ensures strict progress on every iteration; assigning `left = mid` would cause an infinite loop whenever `predicate(mid)` is false and `right - left == 1`.
- **Overflow-safe midpoint.** Computing `(left + right) / 2` can overflow 32-bit signed integers when `left + right > Int.MAX_VALUE`. Writing `left + (right - left) / 2` avoids signed overflow for all non-negative bounds.

## Template B: Exact-match search

When the objective is to locate an *exact* value rather than a monotone transition boundary, a three-way comparison over a closed interval `[left, right]` applies:

```kotlin
fun exactMatch(arr: IntArray, target: Int): Int {
    var left = 0
    var right = arr.lastIndex          // INCLUSIVE here
    while (left <= right) {
        val mid = left + (right - left) / 2
        when {
            arr[mid] == target -> return mid
            arr[mid] < target  -> left = mid + 1
            else               -> right = mid - 1
        }
    }
    return -1                          // not found
}
```

Template B terminates because every branch either returns immediately or excludes `mid` from the remaining interval. Because both endpoints are inclusive, the singleton interval `left == right` must still be tested, which requires the loop condition `left <= right`.

### Comparing Template A and Template B

Choosing the wrong interval convention is the primary source of off-by-one defects in binary search implementations. The table below summarizes the structural invariants that distinguish the two templates:

| Property | Template A (Lower Bound) | Template B (Exact Match) |
|---|---|---|
| Interval convention | Half-open `[left, right)` | Closed `[left, right]` |
| Initial `right` | `n` (or exclusive upper sentinel) | `n - 1` (last valid index) |
| Loop condition | `left < right` | `left <= right` |
| Midpoint inclusion | `right = mid`, `left = mid + 1` | `right = mid - 1`, `left = mid + 1` |
| Termination state | `left == right == b*` | Early return on hit, or `left > right` (absent) |
| Primary use cases | First/last boundary, answer-space optimization | Exact key lookup, ternary oracle |

## Binary search on the answer space

Standard binary search operates on an explicit array in memory. By contrast, Sections 1.1, 1.2, and 1.10 search an implicit **range of integer answers** $[L, R]$. This technique applies whenever three conditions hold:

1. The optimal answer is a scalar value within a bounded interval (for example, eating speed in $[1, \max(\text{piles})]$, shipping capacity in $[\max(\text{weights}), \sum \text{weights}]$, or robbery capability in $[\min(\text{nums}), \max(\text{nums})]$).
2. Feasibility is *monotone* in the candidate answer: if value $x$ is feasible, every value $x' > x$ is also feasible.
3. A decision procedure $P(x)$ can test feasibility in polynomial (typically linear) time.

Under these conditions, the minimum feasible answer is $\min\{x \in [L, R] : P(x)\}$, which matches Template A directly: `left` starts at the lowest candidate $L$, `right` starts at the highest candidate $R$, and each midpoint check discards half the remaining integer answers. If a single feasibility check costs $O(f)$ operations, then performing $\lceil \log_2(R - L + 1) \rceil$ halving steps yields a total running time of $O(f \cdot \log(R - L))$ (see [Reference §6](../reference/complexity.md)).

## Taxonomy of binary search techniques in this chapter

| Technique | Canonical problem form | Sections |
|---|---|---|
| Search over an answer range | Minimize $X$ subject to $\text{feasible}(X)$ | 1.1, 1.2, 1.10 |
| Lower-bound / first-true search | Leftmost occurrence, insertion index, first defective version | 1.3, 1.8, 1.11, 1.18 |
| Rotated-array search | Sorted sequence cyclically shifted at an unknown pivot | 1.5, 1.16, 1.17 |
| Slope descent | Local maximum (peak) or local minimum (valley) | 1.6, 1.7, 1.13, 1.20 |
| Search over a derived structure | Prefix sums, dual-array partitions, 2D index unrolling | 1.4, 1.12, 1.14, 1.15, 1.21, 1.22 |

Each subsequent section in this chapter instantiates one of these five techniques under a specific set of problem constraints.
