# 14.8 Range Query Structures: Segment Tree & Fenwick Tree

> **Sources:** [`src/main/kotlin/tree/segment/SegmentTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/segment/SegmentTree.kt) · `tree/segment/IterativeSegmentTree.kt` · `DynamicSegmentTree.kt` · `tree/fenwick/FenwickTree.kt` · `tree/fenwick/RangeSumQueryMutable.kt` · `RangeSumQuery2dMutable.kt`
> **Pattern:** the O(log n) range-sum engines · **Core page**

## The Problem

Support **point updates** and **range-sum queries** on a mutable integer array `nums` of length `n` in $O(\log n)$ time per operation:

- **Point update:** modify a single entry (adding `delta` at 1-based index `index` in a Fenwick tree, or assigning `value` at 0-based index `idx` in a Segment Tree).
- **Range-sum query:** compute the sum of all elements across an inclusive interval `[l, r]` (evaluated in a Fenwick tree as `query(r) - query(l - 1)` over 1-based prefix sums, and in a Segment Tree via `query(0, n - 1, 0, ql, qr)` over 0-based indices).
- Constraints: $1 \le n \le 10^5$; up to $10^5$ interleaved updates and queries; 64-bit accumulators (`Long`) prevent overflow when summing 32-bit integers.

These two structures form the computational backbone for order-statistics counting in [14.9](count-of-smaller-numbers-after-self.md), sweep-line intervals related to [7.8](../ch07-heaps/the-skyline-problem.md), and dynamic range-aggregation problems in general.

## Examples

```
Input:  nums = [1, 3, 5] (1-based indices 1..3)
        operations = [query(3), rangeSum(2, 3), update(2, +4), rangeSum(2, 3)]
Output: [9, 8, 12]
Explanation:
  - Initial array is [1, 3, 5].
  - query(3) sums indices 1..3: 1 + 3 + 5 = 9.
  - rangeSum(2, 3) = query(3) - query(1) = 9 - 1 = 8 (elements 3 + 5).
  - update(2, +4) adds 4 to index 2, changing the array to [1, 7, 5].
  - rangeSum(2, 3) = query(3) - query(1) = (1 + 7 + 5) - 1 = 12 (elements 7 + 5).
```

```
Input:  arr = [2, 4, 5, 7, 8, 9] (0-based indices 0..5)
        operations = [query(1, 4), update(idx = 2, value = 10), query(1, 4)]
Output: [24, 29]
Explanation:
  - query(1, 4) sums arr[1..4] = 4 + 5 + 7 + 8 = 24.
  - update(2, 10) replaces arr[2] = 5 with 10, yielding [2, 4, 10, 7, 8, 9].
  - query(1, 4) now sums arr[1..4] = 4 + 10 + 7 + 8 = 29.
```

<figure>
<img src="../figures/ch14_segment_tree_and_fenwick.svg" alt="Range Query Structures: Segment Tree & Fenwick Tree diagram"/>
</figure>

## Intuition: Hierarchical Interval Decomposition

Consider an 8-element array indexed `1..8`. Summing the prefix `1..7` in a plain array visits 7 entries, whereas caching power-of-two blocks `[1..4]`, `[5..6]`, and `[7..7]` answers the same prefix query by adding only three numbers (`tree[7] + tree[6] + tree[4]`). Likewise, updating index `3` touches only the three cached blocks that cover position `3` (`tree[3]`, `tree[4]`, and `tree[8]`), leaving all other entries untouched.

Formally, for an array of length $n$ under a mixed workload of $q$ updates and queries, a plain array supports $O(1)$ point updates but requires $O(n)$ range-sum queries, while a static prefix-sum array supports $O(1)$ range queries but requires $O(n)$ time to rebuild suffixes after any point update. Both baselines therefore degrade to $O(q \cdot n)$.

Hierarchical range structures resolve this tension by caching partial aggregates over **dyadic (power-of-two) or recursively halved intervals** so that every element belongs to only $O(\log n)$ cached intervals and every query decomposes into at most $O(\log n)$ disjoint intervals:

- **Fenwick Tree (Binary Indexed Tree):** Stores a 1-based array where each index `i` covers the half-open suffix `(i - lsb(i), i]`. Here `lsb(i) = i & -i` is the value of the lowest set bit of `i` in two's-complement binary (for instance, `6` is `0110₂`, so `lsb(6) = 2` and `tree[6]` sums `[5..6]`). Updating index `i` climbs to covering ancestors via `i += i & -i` (jumping to the next wider block that also contains `i`), while querying prefix `[1..i]` strips disjoint blocks via `i -= i & -i` (peeling off the current block to land on the immediately preceding prefix block).
- **Segment Tree:** Explicitly partitions `[0..n - 1]` into a binary tree where each `node` caches the aggregate of `[left, right]` and splits into `[left, mid]` and `[mid + 1, right]`. Any query `[ql, qr]` resolves through three cases: disjoint (return identity `0` and prune the subtree), fully covered (return `tree[node]` without descending), or partial overlap (recurse on both children).

<div class="callout keyidea">
<span class="label">Key idea</span>

Both structures balance update fan-out and query fan-in at $O(\log n)$ by representing intervals hierarchically. The Fenwick tree encodes that hierarchy implicitly inside the binary representation of 1-based indices for invertible operations (addition, XOR), whereas the segment tree materializes the full interval tree to support arbitrary associative operations (min, max) and lazy range updates.

</div>

<figure>
<img src="../figures/ch14_segment_tree_and_fenwick_trace.svg" alt="Fenwick Tree Bitwise Responsibility Spans and O(log n) Jumps"/>
</figure>

For an 8-element Fenwick tree, each index's lowest set bit determines its covered interval and traversal hops:

| 1-Based Index `i` | Binary | `lsb = i & -i` | Covered Span `(i - lsb, i]` | Next Update (`i + lsb`) | Next Query (`i - lsb`) |
|-------------------|--------|----------------|-----------------------------|-------------------------|------------------------|
| `1` | `0001` | `1` | `[1..1]` | `2` | `0` (stop) |
| `2` | `0010` | `2` | `[1..2]` | `4` | `0` (stop) |
| `3` | `0011` | `1` | `[3..3]` | `4` | `2` |
| `4` | `0100` | `4` | `[1..4]` | `8` | `0` (stop) |
| `6` | `0110` | `2` | `[5..6]` | `8` | `4` |
| `7` | `0111` | `1` | `[7..7]` | `8` | `6` |

<div class="callout warn">
<span class="label">Indexing and array-sizing traps</span>

A Fenwick tree **must be 1-indexed**: calling `update(0, delta)` triggers an infinite loop because `0 & -0 == 0` never advances `i`. For a recursive Segment Tree over arbitrary $n$ (not necessarily a power of two), indexing children at `2 * node + 1` and `2 * node + 2` can reach indices above $2n$; always allocate `4 * n` slots to avoid out-of-bounds writes.

</div>

## Structural Comparison

| Property | Segment Tree | Fenwick Tree (BIT) |
|---|---|---|
| Core representation | Binary tree over intervals; each node stores an interval aggregate | Binary-indexed array; `i += i & -i` traverses covering ancestors |
| Build time | $O(n)$ | $O(n)$ (or $O(n \log n)$ via repeated updates) |
| Range query | $O(\log n)$ (arbitrary interval $[l, r]$) | $O(\log n)$ prefix sum; range $[l, r] = \text{prefix}(r) - \text{prefix}(l - 1)$ |
| Point update | $O(\log n)$ | $O(\log n)$ |
| Implementation size | Roughly 40 lines (about 60 with lazy propagation) | Roughly 15 lines |
| Primary use case | Range *updates* (lazy propagation), min/max, non-invertible operations | Point updates with invertible prefix queries |

## Fenwick Tree (Repository `FenwickTree.kt`)

```kotlin
class FenwickTree(private val size: Int) {
    private val tree = IntArray(size + 1)

    fun update(index: Int, delta: Int) {          // 1-based index
        var i = index
        while (i <= size) {
            tree[i] += delta
            i += i and -i                          // next ancestor
        }
    }

    fun query(index: Int): Int {                   // prefix sum [1..index]
        var i = index
        var sum = 0
        while (i > 0) {
            sum += tree[i]
            i -= i and -i                          // parent
        }
        return sum
    }
}
```

**Bitwise mechanics of `i and -i`.** In two's-complement arithmetic, `i & -i` isolates the lowest set bit of `i`, which determines the length of the contiguous interval covered by `tree[i]`. Adding `i & -i` advances to the next ancestor whose interval covers index `i` during an update, whereas subtracting `i & -i` strips the covered block to move toward the next disjoint prefix segment during a query.

## Segment Tree (Repository `SegmentTree.kt`)

```kotlin
class SegmentTree(private val arr: IntArray) {
    private val n = arr.size
    private val tree = LongArray(4 * n) { 0L }
    private val lazy = LongArray(4 * n) { 0L }

    init { build(0, n - 1, 0) }

    private fun build(left: Int, right: Int, node: Int) {
        if (left == right) {
            tree[node] = arr[left].toLong()
            return
        }
        val mid = (left + right) / 2
        build(left, mid, 2 * node + 1)
        build(mid + 1, right, 2 * node + 2)
        tree[node] = tree[2 * node + 1] + tree[2 * node + 2]
    }

    fun update(left: Int, right: Int, node: Int, idx: Int, value: Long) {
        if (left == right) { tree[node] = value; return }
        val mid = (left + right) / 2
        if (idx <= mid) update(left, mid, 2 * node + 1, idx, value)
        else update(mid + 1, right, 2 * node + 2, idx, value)
        tree[node] = tree[2 * node + 1] + tree[2 * node + 2]
    }

    fun query(left: Int, right: Int, node: Int, ql: Int, qr: Int): Long {
        if (qr < left || right < ql) return 0L          // no overlap
        if (ql <= left && right <= qr) return tree[node] // full cover
        val mid = (left + right) / 2
        return query(left, mid, 2 * node + 1, ql, qr) +
               query(mid + 1, right, 2 * node + 2, ql, qr)
    }
}
```

**Array sizing (`4n` nodes).** For an arbitrary input length $n$ (including non-powers of two), rounding the leaf layer up to the next power of two $2^{\lceil \log_2 n \rceil}$ produces a complete binary tree with $2 \cdot 2^{\lceil \log_2 n \rceil} - 1 < 4n$ slots in the worst case. Sizing the backing array to `4 * n` ensures child index calculations `2 * node + 1` and `2 * node + 2` never write out of bounds even at the deepest split of a non-power-of-two array.

**Lazy propagation and 2-D extensions.** The full `SegmentTree.kt` implementation uses the `lazy` array to support **range updates** in $O(\log n)$: a pending delta is recorded at an internal node and pushed down to its children only when a subsequent traversal visits that subtree. The two-dimensional variant (`RangeSumQuery2dMutable.kt`) nests Fenwick or segment trees across rows and columns to answer mutable submatrix queries.

## Complexity

| Operation | Segment Tree | Fenwick Tree |
|---|---|---|
| Build | $O(n)$ | $O(n)$ |
| Point update | $O(\log n)$ | $O(\log n)$ |
| Range query | $O(\log n)$ | $O(\log n)$ (two prefix sums) |
| Range update | $O(\log n)$ (with lazy propagation) | Not directly supported (requires a dual-BIT formulation) |
| Space | $O(n)$ | $O(n)$ |

## Additional Implementations (Python and Rust)

```python
class FenwickTree:
    def __init__(self, size: int):
        self.tree = [0] * (size + 1)

    def update(self, index: int, delta: int) -> None:
        i = index

        while i < len(self.tree):
            self.tree[i] += delta
            i += i & -i                    # next ancestor

    def query(self, index: int) -> int:
        total = 0
        i = index

        while i > 0:
            total += self.tree[i]
            i -= i & -i                    # parent

        return total

class SegmentTree:
    def __init__(self, arr: list[int]):
        self.n = len(arr)
        self.tree = [0] * (4 * self.n)
        self._build(arr, 0, self.n - 1, 0)

    def _build(self, arr, left, right, node):
        if left == right:
            self.tree[node] = arr[left]
            return
        mid = (left + right) // 2
        self._build(arr, left, mid, 2 * node + 1)
        self._build(arr, mid + 1, right, 2 * node + 2)
        self.tree[node] = self.tree[2 * node + 1] + self.tree[2 * node + 2]

    def query(self, ql: int, qr: int, left: int = 0, right: int = None, node: int = 0) -> int:
        if right is None:
            right = self.n - 1
        if qr < left or right < ql:
            return 0                        # no overlap
        if ql <= left and right <= qr:
            return self.tree[node]          # full cover
        mid = (left + right) // 2
        return (self.query(ql, qr, left, mid, 2 * node + 1) +
                self.query(ql, qr, mid + 1, right, 2 * node + 2))
```

```rust
struct FenwickTree {
    tree: Vec<i64>,
}

impl FenwickTree {
    fn new(size: usize) -> Self { Self { tree: vec![0; size + 1] } }

    fn update(&mut self, mut index: usize, delta: i64) {
        while index < self.tree.len() {
            self.tree[index] += delta;
            index += index & index.wrapping_neg();      // next ancestor
        }
    }

    fn query(&self, mut index: usize) -> i64 {
        let mut total = 0;

        while index > 0 {
            total += self.tree[index];
            index -= index & index.wrapping_neg();      // parent
        }

        total
    }
}

// Segment tree: same shape as the Kotlin version (4n array, recursive build/query).
// The query's three cases: no overlap (0), full cover (tree[node]),
// and partial overlap (recurse both children) form the entire design.
```

## Dry Run (Fenwick Tree)

**Input:** `nums = [1,3,5]`, constructed via updates `update(1,1)`, `update(2,3)`, and `update(3,5)`.

```
tree after updates:
  update(1,1): i=1: tree[1]+=1; i=2: tree[2]+=1; i=4: tree[4]+=1.  (n=3 stops at 4)
  update(2,3): i=2: tree[2]+=3 (=4); i=4: tree[4]+=3 (=4)
  update(3,5): i=3: tree[3]+=5; i=4: tree[4]+=5 (=9)

query(3) [sum of 1..3]: i=3: total += tree[3] = 5.  i=2: total += tree[2] = 9.  i=0 stop.  -> 9 ✓
query(2) [sum of 1..2]: i=2: tree[2] = 4.  -> 4 ✓
range [2..3] = query(3) - query(1) = 9 - 1 = 8 ✓   (3 + 5)
```

In this trace, `tree[2]` aggregates indices $1$ through $2$ (since its lowest set bit is $2$), `tree[3]` aggregates index $3$ alone, and `tree[4]` would aggregate indices $1$ through $4$. Prefix queries sum along the disjoint covering chain, while arbitrary range sums subtract two prefix queries. By contrast, a segment tree evaluates `query(2, 3)` directly in $O(\log n)$ through its three interval-overlap cases (disjoint, full cover, and partial split).

## Variants and Follow-Ups

- **Count Of Smaller Numbers After Self** ([14.9](count-of-smaller-numbers-after-self.md)): Applies the Fenwick tree as a dynamic order-statistics counter over compressed ranks.
- **Rectangle Area II** (`RectangleArea_II_SegmentTree.kt`): Uses a segment tree inside a sweep-line algorithm (related to the skyline family in [7.8](../ch07-heaps/the-skyline-problem.md)).
- **Range Sum Query Mutable / 2-D** (`tree/fenwick/RangeSumQueryMutable.kt`, `RangeSumQuery2dMutable.kt`): Repository implementations of one-dimensional and two-dimensional mutable range sums.
- **Follow-up question 1:** *How should one choose between a Fenwick tree and a segment tree?* A Fenwick tree is preferable when the binary operation is invertible (such as addition or bitwise XOR) and queries decompose into prefixes, offering concise code and smaller constant factors. A segment tree is required for non-invertible operations (such as range minimum or maximum), dynamic sparse coordinate spaces, or $O(\log n)$ range updates.
- **Follow-up question 2:** *When is the segment tree's `lazy` array necessary?* Whenever updates modify an entire interval $[l, r]$ (such as adding a constant $v$ to every element in $[l, r]$), eagerly updating each leaf degrades to $O(n)$ per operation. Lazy propagation defers pending deltas at internal nodes until a subsequent query or update descends into their children, preserving $O(\log n)$ complexity for both range updates and range queries. This deferred-work principle also appears in lazy heap deletion ([7.3](../ch07-heaps/sliding-window-median.md)) and lazy iterator advancement ([18.3](../ch18-design-caches/peeking-iterator.md)).
