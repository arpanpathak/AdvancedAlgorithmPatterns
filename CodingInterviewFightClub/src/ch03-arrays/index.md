# Chapter 3: Arrays, Two Pointers, and Matrices

<img class="plate" src="../art/ch03-plate.svg" alt="Chapter 3 cover plate">

> **Source:** `src/main/kotlin/array/`, `src/main/kotlin/sliding_window/`, `src/main/kotlin/grid/`
>
> **Core principle:** Contiguous arrays and two-dimensional grids admit linear-time algorithms when structural invariants such as sorted order, monotonicity, or layer symmetry constrain the search space. Two-pointer scans exploit order relationships, while matrix algorithms decompose grids into layers, diagonals, or marker lanes.
>
> **Prerequisites:** Standard loop invariants and asymptotic notation.

## Problems at a glance

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 3.1 | Two Sum II (Sorted) | Converging two pointers | $O(n)$ | [→](two-sum-ii.md) |
| 3.2 | Three Sum | Sorting and two pointers | $O(n^2)$ | [→](three-sum.md) |
| 3.3 | Move Zeroes | Partition with write pointer | $O(n)$ | [→](move-zeroes.md) |
| 3.4 | Merge Intervals | Sorting and linear sweep | $O(n \log n)$ | [→](merge-intervals.md) |
| 3.5 | Insert Interval | Three-phase linear sweep | $O(n)$ | [→](insert-interval.md) |
| 3.6 | Rotate Image | Transpose and row reversal | $O(n^2)$ | [→](rotate-image.md) |
| 3.7 | Spiral Matrix | Boundary contraction | $O(mn)$ | [→](spiral-matrix.md) |
| 3.8 | Trapping Rain Water | Two pointers with running maxima | $O(n)$ | [→](trapping-rain-water.md) |
| 3.9 | Container With Most Water | Converging two pointers | $O(n)$ | [→](container-with-most-water.md) |
| 3.10 | Product Of Array Except Self | Prefix and suffix products | $O(n)$ | [→](product-of-array-except-self.md) |
| 3.11 | Merge Sorted Array | Reverse two-pointer merge | $O(m+n)$ | [→](merge-sorted-array.md) |
| 3.12 | Set Matrix Zeroes | First-row and first-column markers | $O(mn)$ | [→](set-matrix-zeroes.md) |
| 3.13 | Rotate Array | Three-step reversal | $O(n)$ | [→](rotate-array.md) |
| 3.14 | Squares Of A Sorted Array | Opposite-end two pointers | $O(n)$ | [→](squares-of-a-sorted-array.md) |
| 3.15 | Find Pivot Index | Running prefix against total sum | $O(n)$ | [→](find-pivot-index.md) |
| 3.16 | Shuffle An Array | In-place Fisher–Yates shuffle | $O(n)$ | [→](shuffle-an-array.md) |
| 3.17 | Convex Hull (Erect The Fence) | Andrew's monotone chain | $O(n \log n)$ | [→](convex-hull.md) |
| 3.18 | Remove Duplicates From Sorted Array | Write-pointer deduplication | $O(n)$ | [→](remove-duplicates-from-sorted-array.md) |
| 3.19 | Pascal's Triangle | Recurrence from preceding row | $O(n^2)$ | [→](pascals-triangle.md) |
| 3.20 | Robot Bounded In Circle | Direction-state simulation | $O(n)$ | [→](robot-bounded-in-circle.md) |
| 3.21 | Increasing Triplet Subsequence | Two running minima | $O(n)$ | [→](increasing-triplet-subsequence.md) |
| 3.22 | Diagonal Traverse | Direction-alternating traversal | $O(mn)$ | [→](diagonal-traverse.md) |
| 3.23 | Find The Highest Altitude | Running prefix maximum | $O(n)$ | [→](find-the-highest-altitude.md) |
| 3.24 | Interval List Intersections | Two-pointer overlap scan | $O(n+m)$ | [→](interval-list-intersections.md) |
| 3.25 | Plus One | Right-to-left carry propagation | $O(n)$ | [→](plus-one.md) |
| 3.26 | Reverse Integer | Pre-multiplication overflow guard | $O(\log x)$ | [→](reverse-integer.md) |
| 3.27 | Toeplitz Matrix | Top-left diagonal check | $O(mn)$ | [→](toeplitz-matrix.md) |
| 3.28 | Transpose Matrix | Coordinate transposition | $O(mn)$ | [→](transpose-matrix.md) |
| 3.29 | Missing Ranges | Sequential gap scanning | $O(n)$ | [→](missing-ranges.md) |
| 3.30 | Rectangle Area | Inclusion-exclusion principle | $O(1)$ | [→](rectangle-area.md) |
| 3.31 | Rectangle Overlap | Axis-separation test | $O(1)$ | [→](rectangle-overlap.md) |
| 3.32 | Zero Array Transformation | Difference array accumulation | $O(n+q)$ | [→](zero-array-transformation.md) |
| 3.33 | Rectangle Area II | Coordinate compression sweep | $O(r^2 \log r)$ | [→](rectangle-area-ii.md) |
| 3.34 | Spiral Matrix II | Boundary-filling traversal | $O(n^2)$ | [→](spiral-matrix-ii.md) |
| 3.35 | Remove Duplicates II | Write pointer with run bound | $O(n)$ | [→](remove-duplicates-from-sorted-array-ii.md) |
| 3.36 | Remove Element | Write-pointer compaction | $O(n)$ | [→](remove-element.md) |
| 3.37 | 4Sum | Recursive $k$-sum reduction | $O(n^3)$ | [→](4-sum.md) |
| 3.38 | Three Sum Closest | Converging closest-sum search | $O(n^2)$ | [→](three-sum-closest.md) |
| 3.39 | Sign Of The Product | Parity of negative elements | $O(n)$ | [→](sign-of-the-product-of-an-array.md) |
| 3.41 | Longest Mountain In Array | Local peak expansion | $O(n)$ | [→](longest-mountain-in-array.md) |
| 3.42 | Check If Array Is Sorted And Rotated | Cyclic descent counting | $O(n)$ | [→](check-if-array-is-sorted-and-rotated.md) |
| 3.43 | Degree Of An Array | First, last, and frequency maps | $O(n)$ | [→](degree-of-an-array.md) |
| 3.44 | Find Difference Of Two Arrays | Set difference | $O(n+m)$ | [→](find-difference-of-two-arrays.md) |
| 3.45 | Number Of Good Pairs | Running frequency accumulation | $O(n)$ | [→](number-of-good-pairs.md) |
| 3.46 | Unique Number Of Occurrences | Frequency uniqueness set | $O(n)$ | [→](unique-number-of-occurrences.md) |
| 3.47 | Divide Array Into Equal Pairs | Even-frequency verification | $O(n)$ | [→](divide-array-into-equal-pairs.md) |
| 3.48 | Maximum Distance In Arrays | Running global extrema | $O(k)$ | [→](maximum-distance-in-arrays.md) |
| 3.49 | K Items With Maximum Sum | Greedy value-ordered selection | $O(1)$ | [→](k-items-with-maximum-sum.md) |
| 3.50 | Minimum Operations To Move All Balls | Two-pass prefix and suffix cost | $O(n)$ | [→](minimum-operations-to-move-all-balls.md) |
| 3.51 | Maximum Population Year | Difference-array sweep | $O(1)$ | [→](maximum-population-year.md) |
| 3.52 | Number of Arithmetic Triplets | hash set lookup / three-pointer scan | $O(n)$ | [→](number-of-arithmetic-triplets.md) |
| 3.53 | Second Greatest Number | descending sort and rightmost adjacent swap | $O(n \log n)$ | [→](second-greatest-number.md) |
| 3.54 | Minimum Moves to Equal Array Elements | relative-difference invariance | $O(1)$ | [→](minimum-moves-to-equal-array-elements.md) |
| 3.55 | Check If Two Line Segments Intersect | cross-product orientation test and bounding-box check | $O(1)$ | [→](check-if-two-lines-intersect.md) |
| 3.56 | Count Number of Trapezoids I | combinatorial prefix-sum accumulation by y-coordinate | $O(n)$ | [→](count-number-of-trapezoids.md) |
| 3.57 | Finding the Number of Visible Mountains | 2D-to-1D interval projection and sweep-line sorting | $O(n)$ | [→](finding-number-of-visible-mountains.md) |

## Additional problems in the repository

The [`src/main/kotlin/array/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/array/) directory contains more than one hundred additional implementations organized by algorithmic family:

- `twopointer/`: Two Sum II, 4Sum, Trapping Rain Water, Remove Duplicates, Rotate Array, Longest Mountain, and related scans.
- `hashtable/`: First Missing Positive, Longest Consecutive Sequence, Valid Sudoku, Degree of an Array, and frequency-based reductions.
- `dp/`: House Robber, Kadane's algorithm, Coin Change, Maximal Square, and Stone Game (see [Chapter 2](../ch02-dynamic-programming/index.md)).
- `greedy/`: Split Array Largest Sum, Minimum Number of Taps, and interval-selection problems.
- `prefixsum/`, `sweepline/`, `sorting/`, `random/`, and `backtracking/` (see [Chapter 12](../ch12-backtracking/index.md)).
- Top-level matrix implementations: Spiral Matrix, Diagonal Traverse, Set Matrix Zeroes, Toeplitz Matrix, and Transpose Matrix.

Additional sections extend this chapter from the summary table above.
