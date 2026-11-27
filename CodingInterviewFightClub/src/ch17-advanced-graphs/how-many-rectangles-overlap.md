# 17.19 How Many Rectangles Overlap (Sweep Line)

> **Source:** [`src/main/kotlin/math/geometry/HowManyRectanglesOverlapSweepLine.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/geometry/HowManyRectanglesOverlapSweepLine.kt) · [`src/main/kotlin/math/geometry/interval/HowManyRectangleOverlapsIntervalTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/geometry/interval/HowManyRectangleOverlapsIntervalTree.kt) · [`src/main/kotlin/math/geometry/interval/RectangeOverlapCountTreeSet.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/geometry/interval/RectangeOverlapCountTreeSet.kt)
> **Pattern:** sweep line + BST range query · **Core page**

## The Problem

Given `n` axis-aligned rectangles, each specified by `[bottomX, bottomY, topX, topY]` with `bottomX < topX` and `bottomY < topY`, return the number of unordered **pairs of rectangles that overlap with positive area**. Two rectangles overlap with positive area if and only if both their open x-intervals `(bottomX, topX)` and open y-intervals `(bottomY, topY)` intersect; shared edges or corners do not count.

- Constraints: integer coordinates; $n \le 10^5$, making an $O(n^2)$ all-pairs check infeasible.

## Examples

```
Input:  rectangles = [
          A = [0, 5, 5, 10],
          B = [3, 3, 7, 7],
          C = [6, 2, 10, 6],
          D = [15, 10, 20, 15]
        ]
Output: 2
Explanation: A and B overlap on x in (3, 5) and y in (5, 7) (area 2 * 2 = 4).
             B and C overlap on x in (6, 7) and y in (3, 6) (area 1 * 3 = 3).
             A and C are separated in x (5 < 6), and D is disjoint from A, B, and C.
             Thus exactly 2 pairs overlap: (A, B) and (B, C).

Input:  rectangles = [[0, 0, 2, 2], [2, 0, 4, 2], [0, 2, 2, 4]]
Output: 0
Explanation: Rectangle 0 and rectangle 1 share only the boundary segment x = 2, and
             rectangle 0 and rectangle 2 share only y = 2. No pair shares a region of
             positive area, so the overlapping pair count is 0.
```

<figure>
<img src="../figures/ch17_how_many_rectangles_overlap.svg" alt="How Many Rectangles Overlap diagram"/>
</figure>

## Intuition: Reducing 2D Overlap to 1D Sweep-Line Intervals

Slide a vertical scanner from left to right across the example rectangles `A = [0, 5, 5, 10]`, `B = [3, 3, 7, 7]`, `C = [6, 2, 10, 6]`, and `D = [15, 10, 20, 15]`. At `x = 0`, `A` enters the active set (`y`-span `[5, 10]`). At `x = 3`, `B` enters (`y`-span `[3, 7]`); because `A` is currently active and `[5, 10]` overlaps `[3, 7]`, pair `A ∩ B` is counted (`count = 1`). At `x = 5`, `A` exits the active set, so when `C` enters at `x = 6` (`y`-span `[2, 6]`), `A` is already gone and `C` is tested only against `B`, finding `B ∩ C` (`count = 2`). By tracking which rectangles currently straddle the vertical line, 2D overlap reduces to a 1D vertical interval test among active rectangles.

### Why the Baseline Fails

Checking all $\binom{n}{2}$ pairs among $n$ rectangles via the 2D axis-separation test from [Section 3.31](../ch03-arrays/rectangle-overlap.md) requires $\Theta(n^2)$ comparisons. At $n = 10^5$, this reaches $5 \times 10^9$ checks even when most rectangles are horizontally disjoint.

### The Structural Invariant

Applying the vertical sweep-line technique from [Section 7.8](../ch07-heaps/the-skyline-problem.md) eliminates the $x$-dimension by sorting events along the $x$-axis. Each rectangle contributes a `START` event at `bottomX` and an `END` event at `topX`. A rectangle is **active** while the sweep line lies strictly between its left and right edges. Two rectangles `r1` and `r2` overlap with positive area **if and only if** at the moment the later rectangle enters (`START`), the earlier rectangle is active and their vertical $y$-intervals intersect (`r1.bottomY < r2.topY && r2.bottomY < r1.topY`).

Maintaining the active set in a balanced binary search tree (`TreeSet` sorted by `bottomY`) allows `headSet` to prune every active rectangle whose `bottomY >= currentRect.topY` without inspecting it, reducing runtime to $O(n \log n + k)$ where $n$ is the number of rectangles and $k$ is the number of inspected vertical candidates (reported overlaps when using an interval tree). Physically in the sweep loop, each `START` event queries `activeRects.headSet(...)` to count intersections and inserts `currentRect`, while each `END` event removes `event.rect` so horizontally disjoint rectangles never meet.

<div class="callout keyidea">
<span class="label">Key idea</span>

Counting intersections exclusively upon `START` events guarantees that every overlapping pair is counted once: the earlier-starting rectangle is already in the active set when the later-starting rectangle arrives, and neither rectangle is paired again upon departure.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Pay close attention to boundary tie-breaking when one rectangle ends at the exact $x$-coordinate where another starts (`topX == bottomX`). Because touching edges have zero area, `END` events at coordinate `x` must be evicted before `START` events at `x` are counted (or `isYOverlap` must be paired with strict $x$-interval separation). Also ensure the `TreeSet` comparator breaks ties on `bottomY` using unique coordinates or object identity so distinct rectangles sharing the same `bottomY` do not overwrite each other.

</div>

### Intermediate State Progression (`A=[0,5,5,10]`, `B=[3,3,7,7]`, `C=[6,2,10,6]`, `D=[15,10,20,15]`)

| Sweep `x` | Event | Active Set Before | Y-Overlap Checks | Pairs Added | Active Set After |
|-----------|-------|-------------------|------------------|-------------|------------------|
| `0` | `START(A)` | `{}` | none | `0` | `{A[5..10]}` |
| `3` | `START(B)` | `{A[5..10]}` | `A[5..10]` vs `B[3..7]` -> overlap | `+1` (`A∩B`) | `{B[3..7], A[5..10]}` |
| `5` | `END(A)` | `{B, A}` | remove `A` | `0` | `{B[3..7]}` |
| `6` | `START(C)` | `{B[3..7]}` | `B[3..7]` vs `C[2..6]` -> overlap | `+1` (`B∩C`) | `{C[2..6], B[3..7]}` |
| `7` | `END(B)` | `{C, B}` | remove `B` | `0` | `{C[2..6]}` |
| `10` | `END(C)` | `{C}` | remove `C` | `0` | `{}` |
| `15` | `START(D)` | `{}` | none | `0` | `{D[10..15]}` |

## Approach 1: All-Pairs Axis-Separation Check ($O(n^2)$)

Testing every pair using the axis-separation condition from [Section 3.31](../ch03-arrays/rectangle-overlap.md) (`aX1 < bX2 && bX1 < aX2 && aY1 < bY2 && bY1 < aY2`) requires $\binom{n}{2}$ comparisons, which reaches $5 \times 10^9$ operations at $n = 10^5$.

## Approach 2: Sweep Line with a BST Active Set (Optimal)

```kotlin
data class Rectangle(
    val bottomX: Int,
    val bottomY: Int,
    val topX: Int,
    val topY: Int
)

enum class EventType(val value: Int) {
    START(1),   // sweep line enters a rectangle
    END(-1)     // sweep line exits a rectangle
}

data class SweepEvent(
    val x: Int,
    val rect: Rectangle,
    val type: EventType
) : Comparable<SweepEvent> {
    override fun compareTo(other: SweepEvent): Int {
        if (this.x != other.x) return this.x.compareTo(other.x)
        return other.type.value.compareTo(this.type.value)   // START before END at same x
    }
}

private fun isYOverlap(r1: Rectangle, r2: Rectangle): Boolean {
    // Non-overlap in Y: one is entirely below/above the other
    val isNonOverlappingY = (r1.topY <= r2.bottomY || r1.bottomY >= r2.topY)
    return !isNonOverlappingY
}

fun countOverlappingPairsSweepLine(rectangles: List<Rectangle>): Int {
    if (rectangles.size < 2) return 0

    // Timeline: each rectangle contributes a START (left edge) and END (right edge)
    val events = rectangles.flatMap { rect ->
        listOf(
            SweepEvent(rect.bottomX, rect, EventType.START),
            SweepEvent(rect.topX, rect, EventType.END)
        )
    }.sorted()

    var overlapCount = 0

    // Active rectangles sorted by bottomY — supports range queries
    val activeRects = sortedSetOf<Rectangle>(compareBy { it.bottomY })

    for (event in events) {
        when (event.type) {
            EventType.START -> {
                val currentRect = event.rect

                // Range query: only rectangles with bottomY < currentRect.topY
                // can possibly overlap from below
                val potentialFromBelow = activeRects.headSet(
                    Rectangle(0, currentRect.topY, 0, 0)   // dummy for comparison
                )

                overlapCount += potentialFromBelow.count { activeRect ->
                    activeRect.topY > currentRect.bottomY &&
                            isYOverlap(currentRect, activeRect)
                }

                activeRects.add(currentRect)
            }
            EventType.END -> {
                activeRects.remove(event.rect)
            }
        }
    }
    return overlapCount
}
```

```python
from bisect import insort
from dataclasses import dataclass

@dataclass
class Rectangle:
    bottomX: int; bottomY: int; topX: int; topY: int

def count_overlapping_pairs_sweep_line(rects):
    # events: (x, type, rect) with type START before END on equal x
    events = []

    for r in rects:
        events.append((r.bottomX, 1, r))   # START
        events.append((r.topX, -1, r))     # END
    events.sort(key=lambda e: (e[0], -e[1]))

    def y_overlap(r1, r2):
        return not (r1.topY <= r2.bottomY or r1.bottomY >= r2.topY)

    active = []   # sorted by bottomY (kept with insort)
    count = 0

    for x, typ, r in events:
        if typ == 1:
            # candidates: active rects with bottomY < r.topY
            for a in active:
                if a.bottomY >= r.topY:
                    break
                if a.topY > r.bottomY and y_overlap(r, a):
                    count += 1
            insort(active, r, key=lambda a: a.bottomY)
        else:
            active.remove(r)

    return count
```

```java
import java.util.*;

class CountOverlappingPairs {
    record Rect(int bx, int by, int tx, int ty) {}

    private boolean yOverlap(Rect a, Rect b) {
        return !(a.ty() <= b.by() || a.by() >= b.ty());
    }

    /**
     * @param rectangles axis-aligned rects [bottomX, bottomY, topX, topY]
     * @return           number of positive-area overlapping pairs
     */
    public int countOverlappingPairs(int[][] rectangles) {
        List<int[]> events = new ArrayList<>();   // {x, type, bx, by, tx, ty}

        for (int[] r : rectangles) {
            events.add(new int[]{r[0], 1, r[0], r[1], r[2], r[3]});   // START
            events.add(new int[]{r[2], -1, r[0], r[1], r[2], r[3]});  // END
        }
        events.sort((a, b) -> a[0] != b[0] ? a[0] - b[0] : b[1] - a[1]);

        TreeSet<int[]> active = new TreeSet<>((a, b) -> a[1] != b[1] ? a[1] - b[1]
                : (a[3] != b[3] ? a[3] - b[3] : a[2] - b[2]));
        int count = 0;

        for (int[] e : events) {
            if (e[1] == 1) {   // START
                Rect cur = new Rect(e[2], e[3], e[4], e[5]);

                for (int[] a : active.headSet(new int[]{0, cur.ty(), 0, 0, 0, 0}, false)) {
                    Rect ar = new Rect(a[2], a[3], a[4], a[5]);
                    if (ar.ty() > cur.by() && yOverlap(cur, ar)) count++;
                }
                active.add(e);
            } else {           // END
                active.remove(e);
            }
        }

        return count;
    }
}
```

## Implementation Walkthrough

1. **Event generation and ordering:** Each rectangle emits a `START` event at `bottomX` and an `END` event at `topX`. Events are sorted primarily by `x`. At equal `x`, `START` precedes `END` (`other.type.value.compareTo(this.type.value)` with `START = 1` and `END = -1`); note that for strict positive-area overlap, ordering `END` before `START` at equal `x` also avoids comparing touching rectangles, while `isYOverlap` and strict bounds ensure touching vertical edges are excluded.
2. **Counting at `START`:** `activeRects.headSet(dummy)` performs a BST range query in $O(\log n + k)$ time, returning all active rectangles with `bottomY < currentRect.topY`. Filtering by `activeRect.topY > currentRect.bottomY` and `isYOverlap` identifies every positive-area intersection.
3. **Activation:** `activeRects.add(currentRect)` inserts the entering rectangle into the active set for subsequent events.
4. **Deactivation at `END`:** Removing `event.rect` from `activeRects` performs no counting, preserving the single-counting invariant.
5. **Sentinel object:** `Rectangle(0, currentRect.topY, 0, 0)` supplies the threshold key required by `headSet`, which compares objects strictly by `bottomY`.

**Correctness of vertical pruning:** Any active rectangle with `bottomY >= currentRect.topY` lies entirely above the entering rectangle and cannot overlap it with positive area. Every rectangle below that threshold is inspected and confirmed via `topY > bottomY` and `isYOverlap`. The repository's interval-tree and `TreeSet` variants implement the same sweep-line architecture with alternative range-query structures.

## Dry Run

**Input:** rectangles `A = [0,5,5,10]`, `B = [3,3,7,7]`, `C = [6,2,10,6]`, `D = [15,10,20,15]`.

```
Events sorted by x (START before END at equal x):
  x=0  START A
  x=3  START B
  x=5  END A
  x=6  START C
  x=7  END B
  x=10 END C
  x=15 START D
  x=20 END D

x=0  START A: active empty -> 0.                add A.
x=3  START B: headSet(topY=7) = {A}.  A.topY=10 > 3 and yOverlap(A,B)? [5,10] vs [3,7] -> yes.  count=1.  add B.
x=5  END A: remove A.
x=6  START C: headSet(topY=6) = {B}.  B.topY=7 > 2 and yOverlap(B,C)? [3,7] vs [2,6] -> yes.  count=2.  add C.
x=7  END B / x=10 END C / x=15 START D: D's headSet is empty (active empty).
Output: 2 ✓
```

Rectangles `A` and `C` are never simultaneously active: `A` exits at `x = 5` before `C` enters at `x = 6`, so the sweep avoids unnecessary comparison.

## Complexity

**Time.** Sorting $2n$ events takes $O(n \log n)$ time; each event performs $O(\log n)$ BST work plus candidate verification over the $k$ returned vertical candidates:

$$
T(n) = O(n \log n + \text{pairs})
$$

**Space.** The event list and active BST:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Rectangle Area II** ([3.33](../ch03-arrays/rectangle-area-ii.md)): Uses the same vertical sweep line to compute union area by tracking active $y$-intervals with a segment tree.
- **The Skyline Problem** ([7.8](../ch07-heaps/the-skyline-problem.md)): Applies the same event-sorting sweep-line framework to building heights.
- **1D Interval Overlap Counting:** Applies the sweep to a single axis by sorting interval endpoints and maintaining an active counter.
- **Alternative range-query structures:** `HowManyRectangleOverlapsIntervalTree.kt` (interval tree) and `RectangeOverlapCountTreeSet.kt` (ordered set) implement the same sweep-line logic using different vertical query structures.
- **Follow-up question:** *Why does the algorithm avoid double-counting overlapping pairs?* Every overlapping pair $\{X, Y\}$ has intersecting $x$-intervals, so the earlier rectangle remains active when the later rectangle's `START` event arrives. Counting strictly at `START` events and never at `END` events guarantees each pair is counted exactly once.
