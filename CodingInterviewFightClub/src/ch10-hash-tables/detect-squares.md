# 10.26 Detect Squares

> **Source:** [`src/main/kotlin/math/DetectSquares.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/DetectSquares.kt)
> **Pattern:** diagonal-completion counting · **Core page**

## The Problem

Design a data structure on the 2-D integer plane supporting two operations:

- `add(point)`: adds a point `[x, y]` to the structure (duplicate points are permitted and counted distinctly).
- `count(point)`: returns the number of axis-aligned squares of positive area that have `point` as one corner and three previously added points as the remaining corners.

- Constraints: at most $3000$ operations; coordinates lie in $[0, 1000]$.

## Examples

```
Example 1
Input:  ["DetectSquares", "add", "add", "add", "count", "count", "add", "count"]
        [[], [[3,10]], [[11,2]], [[3,2]], [[11,10]], [[14,8]], [[11,2]], [[11,10]]]
Output: [null, null, null, null, 1, 0, null, 2]
Explanation:
  add([3,10]), add([11,2]), add([3,2]) store three points with multiplicity 1 each.
  count([11,10]) -> 1: diagonal partner (3,2) has |11-3| == |10-2| == 8, and both
    remaining corners (11,2) and (3,10) exist with count 1, yielding 1 * 1 * 1 = 1 square.
  count([14,8]) -> 0: no stored point forms an equal-side axis-aligned diagonal with (14,8).
  add([11,2]) increases the multiplicity of (11,2) from 1 to 2.
  count([11,10]) -> 2: (3,2) again pairs with (11,10), contributing 1 * 2 * 1 = 2 squares
    because the two duplicate points at (11,2) are counted distinctly.

Example 2
Input:  ["DetectSquares", "add", "add", "add", "add", "count"]
        [[], [[0,0]], [[0,2]], [[3,0]], [[3,2]], [[0,0]]]
Output: [null, null, null, null, null, 0]
Explanation:
  The stored points form a 3 x 2 axis-aligned rectangle, not a square (|3-0| != |2-0|).
  Querying count([0,0]) also ignores the stored point at (0,0) itself because
  zero-area squares are disallowed, returning 0.
```

<figure>
<img src="../figures/ch10_detect_squares.svg" alt="Detect Squares diagram"/>
</figure>

## Intuition: Fixing a Diagonal Partner Uniquely Determines the Other Two Corners

Suppose the points `(3, 10)`, `(11, 2)`, and `(3, 2)` have been added, and a query asks for axis-aligned squares using `(11, 10)` as one corner. Among the stored points, `(3, 2)` sits diagonally opposite `(11, 10)` because the horizontal gap `|11 - 3| = 8` equals the vertical gap `|10 - 2| = 8`. Once those two opposite corners are fixed, the remaining two corners are forced to be `(11, 2)` and `(3, 10)`; checking whether both exist in the frequency map immediately counts the completed square.

Storing added points in a list and testing every triple of previously added points alongside the query corner `p = (x, y)` examines $\binom{n}{3} = \Theta(n^3)$ candidates per `count` call. With up to $3000$ operations, $\Theta(n^3)$ exceeds $10^9$ evaluations per query. As in [Section 10.9](count-rectangles-formed-by-points.md), choosing all three remaining corners independently ignores the rigid geometric constraints of an axis-aligned square.

Let the query corner be $(x, y)$ and let a candidate stored point be $(p_x, p_y)$. Selecting $(p_x, p_y)$ as the **diagonal partner** of $(x, y)$ uniquely determines both the side length and the remaining two vertices. Specifically, $(p_x, p_y)$ forms a valid positive-area axis-aligned square diagonal with $(x, y)$ if and only if both coordinates differ and the horizontal and vertical distances are equal:

$$
x \ne p_x, \qquad y \ne p_y, \qquad |x - p_x| = |y - p_y| > 0
$$

In the algorithm, every stored entry $(p_x, p_y)$ passing this test immediately pins the two missing vertices to `(x, py)` and `(px, y)`, replacing a nested search with two $O(1)$ hash-map lookups. Because duplicate points at identical coordinates are counted as distinct vertices, maintaining a coordinate frequency map `pointCount[(px, py)] = c` lets each valid diagonal partner contribute the Cartesian product of the three stored multiplicities: `c * pointCount[(x, py)] * pointCount[(px, y)]`. Each `count` call therefore makes a single $O(n)$ pass over distinct stored points with $O(1)$ expected-time lookups.

<div class="callout keyidea">
<span class="label">Key idea</span>

With query corner $(x, y)$ fixed, any stored point $(p_x, p_y)$ satisfying $x \ne p_x$, $y \ne p_y$, and $|x - p_x| = |y - p_y|$ uniquely fixes the remaining two corners at $(x, p_y)$ and $(p_x, y)$. Summing $\text{freq}(p_x, p_y) \cdot \text{freq}(x, p_y) \cdot \text{freq}(p_x, y)$ over all valid diagonal partners counts all positive-area squares with multiplicity in $O(n)$ time per query.

</div>

<div class="callout warn">
<span class="label">Zero-area squares and map mutation during iteration</span>

Two subtleties require care. First, omitting `x != px && y != py` allows a stored point identical to the query `(x, y)` to satisfy `|x - px| == |y - py| == 0`, erroneously counting degenerate zero-area squares. Second, in languages where subscript indexing inserts missing keys with a default value of `0` (such as C++ `std::map::operator[]` or Python `defaultdict`), reading `counts[{x, py}]` inside an iteration over `counts` mutates the map during traversal; safe production code should use read-only lookups (`find` or `.get(key, 0)`) to avoid iterator invalidation or runtime `Dictionary changed size during iteration` errors.

</div>

**State progression on `count((11, 10))` after `add((3,10))`, `add((11,2))`, `add((3,2))`, `add((11,2))`:**

| Stored `(px, py)` | Multiplicity `c` | `|11 - px|` vs `|10 - py|` | Valid diagonal? | `freq(11, py)` | `freq(px, 10)` | Contribution | Running `squareCount` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `(3, 10)` | `1` | `8` vs `0` | no (`y == py`) | N/A | N/A | `0` | `0` |
| `(11, 2)` | `2` | `0` vs `8` | no (`x == px`) | N/A | N/A | `0` | `0` |
| `(3, 2)` | `1` | `8` vs `8` | yes | `freq(11, 2) = 2` | `freq(3, 10) = 1` | `1 * 2 * 1 = 2` | `2` |

```kotlin
fun count(point: IntArray): Int {
    val (x, y) = point
    var squareCount = 0

    pointCount.forEach { (p, count) ->
        val (px, py) = p
        if (x != px && y != py) {
            val d1 = abs(x - px)
            val d2 = abs(y - py)
            if (d1 == d2) {     // a diagonal partner
                squareCount += count *
                    (pointCount[x to py] ?: 0) *
                    (pointCount[px to y] ?: 0)
            }
        }
    }
    return squareCount
}
```

## Approach 1: Exhaustive Triple Enumeration

Test every triple of stored points together with the query point. This requires $O(n^3)$ time per `count` call and is prohibitively slow.

## Approach 2: Diagonal Pairing with Frequency Map (Optimal)

```kotlin
class DetectSquares() {
    private val pointCount = mutableMapOf<Pair<Int, Int>, Int>()

    /**
     * @param point point to add
     */
    fun add(point: IntArray) {
        val key = point[0] to point[1]
        pointCount[key] = pointCount.getOrDefault(key, 0) + 1
    }

    /**
     * @param point query corner
     * @return      number of squares with this corner
     */
    fun count(point: IntArray): Int {
        val (x, y) = point
        var squareCount = 0

        pointCount.forEach { (p, count) ->
            val (px, py) = p
            if (x != px && y != py) {
                val d1 = abs(x - px)
                val d2 = abs(y - py)

                if (d1 == d2) {
                    squareCount += count *
                        (pointCount[x to py] ?: 0) *
                        (pointCount[px to y] ?: 0)
                }
            }
        }
        return squareCount
    }
}
```

```java
import java.util.*;

public class DetectSquares {
    private final Map<String, Integer> counts = new HashMap<>();

    private String key(int x, int y) { return x + "," + y; }

    /**
     * @param point point to add
     */
    public void add(int[] point) {
        counts.put(key(point[0], point[1]), counts.getOrDefault(key(point[0], point[1]), 0) + 1);
    }

    /**
     * @param point query corner
     * @return      number of squares with this corner
     */
    public int count(int[] point) {
        int x = point[0], y = point[1];
        int total = 0;

        for (Map.Entry<String, Integer> e : counts.entrySet()) {
            String[] parts = e.getKey().split(",");
            int px = Integer.parseInt(parts[0]), py = Integer.parseInt(parts[1]);

            if (x != px && y != py && Math.abs(x - px) == Math.abs(y - py)) {
                total += e.getValue()
                       * counts.getOrDefault(key(x, py), 0)
                       * counts.getOrDefault(key(px, y), 0);
            }
        }

        return total;
    }
}
```

```cpp
#include <map>
#include <cmath>

class DetectSquares {
    std::map<std::pair<int, int>, int> counts;

public:
    /**
     * @param point point to add
     */
    void add(std::vector<int>& point) {
        counts[{point[0], point[1]}]++;
    }

    /**
     * @param point query corner
     * @return      number of squares with this corner
     */
    int count(std::vector<int>& point) {
        int x = point[0], y = point[1];
        int total = 0;

        for (auto& [p, c] : counts) {
            auto [px, py] = p;

            if (x != px && y != py && std::abs(x - px) == std::abs(y - py)) {
                total += c * counts[{x, py}] * counts[{px, y}];
            }
        }

        return total;
    }
};
```

```python
from collections import defaultdict

class DetectSquares:
    def __init__(self):
        self.counts = defaultdict(int)

    def add(self, point: list[int]) -> None:
        self.counts[tuple(point)] += 1

    def count(self, point: list[int]) -> int:
        x, y = point
        total = 0

        for (px, py), c in self.counts.items():
            if x != px and y != py and abs(x - px) == abs(y - py):
                total += c * self.counts[(x, py)] * self.counts[(px, y)]

        return total
```

```rust
use std::collections::HashMap;

struct DetectSquares {
    counts: HashMap<(i32, i32), i32>,
}

impl DetectSquares {
    fn new() -> Self {
        Self { counts: HashMap::new() }
    }

    /// @param point point to add
    fn add(&mut self, point: Vec<i32>) {
        *self.counts.entry((point[0], point[1])).or_insert(0) += 1;
    }

    /// @param point query corner
    /// @return      number of squares with this corner
    fn count(&self, point: Vec<i32>) -> i32 {
        let (x, y) = (point[0], point[1]);
        let mut total = 0;

        for (&(px, py), &c) in &self.counts {
            if x != px && y != py && (x - px).abs() == (y - py).abs() {
                total += c
                    * self.counts.get(&(x, py)).map(|&v| v).unwrap_or(0)
                    * self.counts.get(&(px, y)).map(|&v| v).unwrap_or(0);
            }
        }

        total
    }
}
```

## Dry Run

**Input:** `add(3,10), add(11,2), add(3,2), count(11,10)`.

```
count(11,10): stored (3,2): |11-3|=8, |10-2|=8 -> diagonal pair
  other corners: (11,2) count 1, (3,10) count 1.  total += 1*1*1 = 1.
stored (3,10): x == 11? no, y == 10? yes -> skip (same row).  (11,2): x same -> skip.
Output: 1 ✓
```

Axis alignment requires opposite corners to differ by equal non-zero distances in both coordinates. Multiplying `c * count(x, py) * count(px, y)` accounts for all combinations of duplicate points at each vertex.

## Complexity

**Time.** Linear in the number of distinct stored points $n$ per `count` call ($O(1)$ per `add` call):

$$
T(n) = O(n) \text{ per count}
$$

**Space.** Proportional to the number of distinct stored points:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Iterating stored points versus bucketing by coordinate:** Iterating over distinct entries in the frequency map costs $O(n)$ per query, which is well within the constraint of at most $3000$ operations. Grouping points by their `x`-coordinate (`Map<Int, Map<Int, Int>>`) restricts iteration to points sharing the same column as the query, improving constant factors on sparse planes.
