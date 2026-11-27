# 18.21 My Calendar II

> **Source**: [`src/main/kotlin/tree/segment/MyCalendar_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/segment/MyCalendar_II.kt)
> **Pattern**: segment tree with lazy propagation · **Core page**

## The Problem

Design a calendar `MyCalendarTwo` that permits double-bookings while forbidding triple-bookings:

- `MyCalendarTwo()`: initializes an empty calendar.
- `book(start, end)`: attempts to add the half-open interval $[start, end)$ to the calendar. Returns `true` and commits the interval if adding it does not cause any integer timestamp to be covered by **three or more** booked intervals; otherwise returns `false` and leaves the calendar state unchanged.

- Constraints: at most $1000$ calls to `book`; timestamps satisfy $0 \le start < end \le 10^9$.

## Examples

### Example 1 (Double-Booking Allowed, Triple-Booking Rejected, Touching Boundaries Allowed)

- **Input:**
  ```
  ["MyCalendarTwo", "book", "book", "book", "book", "book", "book"]
  [[], [10, 20], [50, 60], [10, 40], [5, 15], [5, 10], [25, 55]]
  ```
- **Output:** `[null, true, true, true, false, true, true]`
- **Explanation:** `book(10, 20)` and `book(50, 60)` encounter peak overlap `0` and are added, giving overlap count `1` on `[10, 20)` and `[50, 60)`. `book(10, 40)` sees peak overlap `1` on `[10, 39]`, so it succeeds and raises `[10, 20)` to count `2` while setting `[20, 40)` to `1`. `book(5, 15)` queries `[5, 14]` and finds peak overlap `2` on `[10, 14]`, so it returns `false` without mutating state. `book(5, 10)` touches `[10, 20)` at exclusive endpoint `10` (peak `0` on `[5, 9]`), returning `true`. Finally, `book(25, 55)` sees peak `1` across `[25, 54]` (doubling `[25, 40)` and `[50, 55)` without tripling any point), returning `true`.

### Example 2 (Identical Intervals Succeed Twice and Fail on Third Attempt)

- **Input:**
  ```
  ["MyCalendarTwo", "book", "book", "book", "book"]
  [[], [20, 30], [20, 30], [20, 30], [30, 40]]
  ```
- **Output:** `[null, true, true, false, true]`
- **Explanation:** The first `book(20, 30)` sees peak `0` on `[20, 29]` and raises that range to `1`, returning `true`. The second `book(20, 30)` sees peak `1` and raises `[20, 29]` to `2`, returning `true`. The third `book(20, 30)` sees peak `2`, so adding it would create a triple-booking and it returns `false`. The adjacent interval `book(30, 40)` queries `[30, 39]`, sees peak `0`, and returns `true`.

<figure>
<img src="../figures/ch18_my_calendar_ii.svg" alt="My Calendar II diagram"/>
</figure>

## Intuition: Generalizing the Overlap Counter to a Maximum of Two

Trace the example bookings `[10, 20)`, `[50, 60)`, `[10, 40)`, and `[5, 15)`. Adding `[10, 20)` and `[50, 60)` sets overlap count `1` on those ranges. Next, `[10, 40)` sees a peak count of `1` over `[10, 39]`, so it is accepted and raises `[10, 20)` to count `2` while setting `[20, 40)` to `1`. When `[5, 15)` arrives, querying the peak over `[5, 14]` returns `2` (from the double-booked overlap `[10, 14]`), so `[5, 15)` is rejected immediately without modifying any stored range.

Unlike My Calendar I ([18.11](my-calendar.md)), accepted bookings are no longer mutually disjoint, so a `TreeMap` floor/ceiling neighbor check fails: a new interval may legally overlap one earlier booking while colliding with a double-booked sub-interval elsewhere in its span. Over $n$ bookings, scanning two lists of single and double bookings works in $O(n)$ per call, but degrades to $O(n^2)$ total time. Meanwhile, allocating a flat array-backed segment tree over the coordinate universe $[0, U]$ with $U = 10^9$ would require $4 \times 10^9$ nodes and exhaust memory immediately.

<div class="callout keyidea">
<span class="label">Key idea</span>

Model the timeline $[0, 10^9]$ as a **dynamic segment tree with lazy propagation**, where each node stores `peakBookings` (maximum overlap count in its range) and `lazyIncrement` (deferred $+1$ updates). A candidate $[start, end)$ is valid if and only if the range maximum over $[start, end - 1]$ is strictly less than $2$. Querying first and applying a $+1$ lazy range update only on success achieves $O(\log 10^9)$ time per booking while allocating nodes strictly along touched paths.

</div>

The state table below traces range-maximum queries and lazy updates across the example sequence:

| Call `[s, e)` | Closed Query `[s, e-1]` | `query` Peak Before | Accepted? | Active Overlap Profile |
|---|---|---|---|---|
| `book(10, 20)` | `[10, 19]` | `0` | `true` | `[10, 20): 1` |
| `book(50, 60)` | `[50, 59]` | `0` | `true` | `[10, 20): 1`, `[50, 60): 1` |
| `book(10, 40)` | `[10, 39]` | `1` | `true` | `[10, 20): 2`, `[20, 40): 1`, `[50, 60): 1` |
| `book(5, 15)` | `[5, 14]` | `2` (on `[10, 14]`) | `false` | Unchanged (triple-booking rejected) |
| `book(5, 10)` | `[5, 9]` | `0` | `true` | `[5, 10): 1`, `[10, 20): 2`, ... |
| `book(25, 55)` | `[25, 54]` | `1` | `true` | `[25, 40): 2`, `[40, 50): 1`, `[50, 55): 2` |

<div class="callout warn">
<span class="label">Boundary trap</span>

Convert the half-open interval $[startTime, endTime)$ to the closed integer range $[startTime, endTime - 1]$ before querying and updating the segment tree. Passing `endTime` inclusively would treat touching intervals $[5, 10)$ and $[10, 20)$ as overlapping at point `10`, triggering false triple-booking rejections.

</div>

```kotlin
fun book(startTime: Int, endTime: Int): Boolean {
    val end = endTime - 1

    return when (query(root, minTime, maxTime, startTime, end)) {
        in 2..Int.MAX_VALUE -> false      // a point already double-booked
        else -> {
            lazyUpdate(root, minTime, maxTime, startTime, end, 1)
            true
        }
    }
}
```

**Why query before updating?** Checking legality reduces to evaluating whether the maximum overlap count across $[startTime, endTime - 1]$ is strictly less than $2$, which is a standard range-maximum query. The tree mutates state via a range-addition update only after this precondition succeeds, ensuring that rejected bookings leave the data structure completely unchanged. Both primitives follow the segment tree architecture introduced in [14.8](../ch14-sorting/segment-tree-and-fenwick.md).

**Why dynamic nodes with lazy propagation?** Because timestamps reach $10^9$, allocating a static array-backed segment tree would require roughly $4 \times 10^9$ nodes, which is infeasible in memory. Dynamic node allocation materializes child nodes on demand only along paths touched by queries or updates, while lazy propagation defers child updates until a traversal descends below a fully covered interval. Consequently, each `book` call visits at most $O(\log 10^9)$ nodes.

## Approach 1: Two-Level Overlap Sweep

A simpler alternative maintains two lists: one storing all accepted bookings and a second storing all intervals that are currently double-booked. For each incoming booking $[start, end)$, the algorithm first scans the double-booked list; any intersection indicates a triple-booking and triggers an immediate rejection. Otherwise, the algorithm computes the intersection of $[start, end)$ with every existing single booking, appends any non-empty intersections to the double-booked list, and records the new booking. Although this method runs in $O(n)$ per booking ($O(n^2)$ across $n$ calls) and suffices for $n \le 1000$, the segment tree provides a much stronger asymptotic bound as the number of bookings grows.

## Approach 2: Dynamic Lazy Segment Tree (Optimal)

```kotlin
class MyCalendarTwo() {
    private class Node {
        var peakBookings = 0
        var lazyIncrement = 0
        var leftChild: Node? = null
        var rightChild: Node? = null
    }

    private val root = Node()
    private val minTime = 0
    private val maxTime = 1_000_000_000

    /**
     * @param startTime booking start
     * @param endTime   booking end (exclusive)
     * @return          true if no triple-booking results
     */
    fun book(startTime: Int, endTime: Int): Boolean {
        val end = endTime - 1

        return when (query(root, minTime, maxTime, startTime, end)) {
            in 2..Int.MAX_VALUE -> false
            else -> {
                lazyUpdate(root, minTime, maxTime, startTime, end, 1)
                true
            }
        }
    }

    private fun query(node: Node, rangeStart: Int, rangeEnd: Int,
                      queryLeft: Int, queryRight: Int): Int {
        if (queryLeft <= rangeStart && rangeEnd <= queryRight) {
            return node.peakBookings
        }

        pushDown(node)
        val mid = rangeStart + (rangeEnd - rangeStart) / 2
        var max = 0

        if (queryLeft <= mid) {
            node.leftChild?.let { max = maxOf(max, query(it, rangeStart, mid, queryLeft, queryRight)) }
        }
        if (queryRight > mid) {
            node.rightChild?.let { max = maxOf(max, query(it, mid + 1, rangeEnd, queryLeft, queryRight)) }
        }
        return max
    }

    private fun lazyUpdate(node: Node, rangeStart: Int, rangeEnd: Int,
                           queryLeft: Int, queryRight: Int, value: Int) {
        if (queryLeft <= rangeStart && rangeEnd <= queryRight) {
            node.peakBookings += value
            node.lazyIncrement += value
            return
        }

        pushDown(node)
        val mid = rangeStart + (rangeEnd - rangeStart) / 2

        if (queryLeft <= mid) {
            if (node.leftChild == null) node.leftChild = Node()
            node.leftChild?.let { lazyUpdate(it, rangeStart, mid, queryLeft, queryRight, value) }
        }
        if (queryRight > mid) {
            if (node.rightChild == null) node.rightChild = Node()
            node.rightChild?.let { lazyUpdate(it, mid + 1, rangeEnd, queryLeft, queryRight, value) }
        }

        node.peakBookings = maxOf(
            node.leftChild?.peakBookings ?: 0,
            node.rightChild?.peakBookings ?: 0
        )
    }

    private fun pushDown(node: Node) {
        if (node.lazyIncrement == 0) return

        if (node.leftChild == null) node.leftChild = Node()
        if (node.rightChild == null) node.rightChild = Node()

        node.leftChild!!.peakBookings += node.lazyIncrement
        node.leftChild!!.lazyIncrement += node.lazyIncrement
        node.rightChild!!.peakBookings += node.lazyIncrement
        node.rightChild!!.lazyIncrement += node.lazyIncrement

        node.lazyIncrement = 0
    }
}
```

```java
public class MyCalendarTwo {
    private static class Node {
        int peak = 0, lazy = 0;
        Node left, right;
    }

    private final Node root = new Node();
    private final int MIN = 0, MAX = 1_000_000_000;

    /**
     * @param startTime booking start
     * @param endTime   booking end (exclusive)
     * @return          true if no triple-booking results
     */
    public boolean book(int startTime, int endTime) {
        int end = endTime - 1;

        if (query(root, MIN, MAX, startTime, end) >= 2) return false;

        update(root, MIN, MAX, startTime, end, 1);
        return true;
    }

    private int query(Node node, int lo, int hi, int ql, int qr) {
        if (ql <= lo && hi <= qr) return node.peak;
        push(node);
        int mid = lo + (hi - lo) / 2, best = 0;
        if (ql <= mid && node.left != null) best = Math.max(best, query(node.left, lo, mid, ql, qr));
        if (qr > mid && node.right != null) best = Math.max(best, query(node.right, mid + 1, hi, ql, qr));
        return best;
    }

    private void update(Node node, int lo, int hi, int ql, int qr, int v) {
        if (ql <= lo && hi <= qr) {
            node.peak += v;
            node.lazy += v;
            return;
        }
        push(node);
        int mid = lo + (hi - lo) / 2;
        if (ql <= mid) { if (node.left == null) node.left = new Node(); update(node.left, lo, mid, ql, qr, v); }
        if (qr > mid) { if (node.right == null) node.right = new Node(); update(node.right, mid + 1, hi, ql, qr, v); }
        node.peak = Math.max(node.left == null ? 0 : node.left.peak,
                             node.right == null ? 0 : node.right.peak);
    }

    private void push(Node node) {
        if (node.lazy == 0) return;
        if (node.left == null) node.left = new Node();
        if (node.right == null) node.right = new Node();
        node.left.peak += node.lazy;  node.left.lazy += node.lazy;
        node.right.peak += node.lazy; node.right.lazy += node.lazy;
        node.lazy = 0;
    }
}
```

```cpp
class MyCalendarTwo {
    struct Node {
        int peak = 0, lazy = 0;
        Node* left = nullptr;
        Node* right = nullptr;
    };

    Node* root = new Node();
    const int MIN = 0, MAX = 1e9;

    void push(Node* node) {
        if (!node->lazy) return;
        if (!node->left) node->left = new Node();
        if (!node->right) node->right = new Node();
        node->left->peak += node->lazy;  node->left->lazy += node->lazy;
        node->right->peak += node->lazy; node->right->lazy += node->lazy;
        node->lazy = 0;
    }

    int query(Node* node, int lo, int hi, int ql, int qr) {
        if (ql <= lo && hi <= qr) return node->peak;
        push(node);
        int mid = lo + (hi - lo) / 2, best = 0;
        if (ql <= mid && node->left) best = std::max(best, query(node->left, lo, mid, ql, qr));
        if (qr > mid && node->right) best = std::max(best, query(node->right, mid + 1, hi, ql, qr));
        return best;
    }

    void update(Node* node, int lo, int hi, int ql, int qr, int v) {
        if (ql <= lo && hi <= qr) { node->peak += v; node->lazy += v; return; }
        push(node);
        int mid = lo + (hi - lo) / 2;
        if (ql <= mid) { if (!node->left) node->left = new Node(); update(node->left, lo, mid, ql, qr, v); }
        if (qr > mid) { if (!node->right) node->right = new Node(); update(node->right, mid + 1, hi, ql, qr, v); }
        node->peak = std::max(node->left ? node->left->peak : 0,
                              node->right ? node->right->peak : 0);
    }

public:
    /**
     * @param startTime booking start
     * @param endTime   booking end (exclusive)
     * @return          true if no triple-booking results
     */
    bool book(int startTime, int endTime) {
        int end = endTime - 1;
        if (query(root, MIN, MAX, startTime, end) >= 2) return false;
        update(root, MIN, MAX, startTime, end, 1);
        return true;
    }
};
```

```python
class Node:
    __slots__ = ("peak", "lazy", "left", "right")
    def __init__(self):
        self.peak = 0
        self.lazy = 0
        self.left = None
        self.right = None

class MyCalendarTwo:
    def __init__(self):
        self.root = Node()
        self.MIN, self.MAX = 0, 1_000_000_000

    def book(self, startTime: int, endTime: int) -> bool:
        end = endTime - 1

        if self._query(self.root, self.MIN, self.MAX, startTime, end) >= 2:
            return False

        self._update(self.root, self.MIN, self.MAX, startTime, end, 1)
        return True

    def _push(self, node: Node) -> None:
        if node.lazy == 0:
            return
        if not node.left:
            node.left = Node()
        if not node.right:
            node.right = Node()
        node.left.peak += node.lazy
        node.left.lazy += node.lazy
        node.right.peak += node.lazy
        node.right.lazy += node.lazy
        node.lazy = 0

    def _query(self, node: Node, lo: int, hi: int, ql: int, qr: int) -> int:
        if ql <= lo and hi <= qr:
            return node.peak
        self._push(node)
        mid = lo + (hi - lo) // 2
        best = 0
        if ql <= mid and node.left:
            best = max(best, self._query(node.left, lo, mid, ql, qr))
        if qr > mid and node.right:
            best = max(best, self._query(node.right, mid + 1, hi, ql, qr))

        return best

    def _update(self, node: Node, lo: int, hi: int, ql: int, qr: int, v: int) -> None:
        if ql <= lo and hi <= qr:
            node.peak += v
            node.lazy += v
            return
        self._push(node)
        mid = lo + (hi - lo) // 2
        if ql <= mid:
            if not node.left:
                node.left = Node()
            self._update(node.left, lo, mid, ql, qr, v)
        if qr > mid:
            if not node.right:
                node.right = Node()
            self._update(node.right, mid + 1, hi, ql, qr, v)
        node.peak = max(node.left.peak if node.left else 0,
                        node.right.peak if node.right else 0)
```

```rust
// Rust has no implicit-node segment trees in std — the two-level sweep
// (bookings list + double-booked ranges list) is the idiomatic port:

struct MyCalendarTwo {
    bookings: Vec<(i32, i32)>,
    overlaps: Vec<(i32, i32)>,
}

impl MyCalendarTwo {
    fn new() -> Self { Self { bookings: Vec::new(), overlaps: Vec::new() } }

    /// @param startTime booking start
    /// @param endTime   booking end (exclusive)
    /// @return          true if no triple-booking results
    fn book(&mut self, start: i32, end: i32) -> bool {
        for &(os, oe) in &self.overlaps {
            if start < oe && os < end { return false; }   // triple!
        }

        for &(bs, be) in &self.bookings {
            let s = start.max(bs);
            let e = end.min(be);
            if s < e { self.overlaps.push((s, e)); }      // new double-booking
        }
        self.bookings.push((start, end));
        true
    }
}
```

## Dry run

**Input:** the example.

```
book(10,20): overlaps empty -> ok.  overlaps += [10,20]? no — [10,20] is the booking itself.
  bookings: [(10,20)].  overlaps: [].
book(50,60): ok.  bookings: [(10,20),(50,60)].
book(10,40): overlaps empty -> ok.  new double range with (10,20): [10,20].
  bookings + (10,40).  overlaps: [(10,20)].
book(5,15): overlaps [(10,20)]: 5<20 && 10<15 -> TRUE -> reject → false ✓
book(5,10): overlaps [(10,20)]: 5<20 && 10<10? no -> ok.  double with (10,20): [10,10]? empty.
  double with (10,40): [10,10]? empty.  overlaps stays.  -> true.
book(25,55): overlaps [(10,20)]: no.  double with (10,40): [25,40].  with (50,60): [50,55].
  -> true.
```

The dynamic segment tree's `query >= 2` check performs the exact same validity test in $O(\log 10^9)$ time by asking whether any coordinate in $[startTime, endTime - 1]$ already has a peak count of $2$. Because `pushDown` materializes child nodes only when a partially overlapping traversal requires them, the implicit tree remains compact relative to the full coordinate universe.

## Complexity

**Time.** Each `book` operation executes one range-maximum query and at most one range-addition update, each descending at most the height of the coordinate tree over universe size $U = 10^9$:

$$
T = O(\log U)
$$

**Space.** Each booking creates at most $O(\log U)$ new internal nodes along the boundary paths of its interval:

$$
S = O(n \log U)
$$

## Variants & follow-ups

- **My Calendar ([18.11](my-calendar.md)):** The single-booking ancestor of this problem, where no overlap is permitted (equivalent to testing range-maximum against $1$ rather than $2$).
- **Segment Tree and Fenwick Tree ([14.8](../ch14-sorting/segment-tree-and-fenwick.md)):** The underlying lazy-propagation range-query engine used in Approach 2.
- **Interview follow-up:** When asked why a segment tree is preferable to the two-level sweep, the distinction lies in both scalability and generality. At $n \le 1000$ bookings, both implementations execute well within limits, yet the sweep requires $O(n)$ time per call ($O(n^2)$ total), whereas the segment tree maintains $O(\log U)$ time per call regardless of $n$. Furthermore, the segment tree generalizes directly to My Calendar III and arbitrary $k$-booking thresholds by replacing the `>= 2` threshold with `>= k`, without modifying the tree structure or update logic.
