# 11.12 Can Place Flowers

> **Source:** [`src/main/kotlin/array/greedy/CanPlaceFlowers.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/greedy/CanPlaceFlowers.kt)
> **Pattern:** greedy with boundary-safe adjacency · **Core page**

## The Problem

Given an integer array `flowerbed` where `0` represents an empty plot and `1` represents an already-planted flower, along with a non-negative integer `n`, return `true` if `n` new flowers can be planted in empty plots without violating the **no-adjacent-flowers rule** (no two `1`s may occupy adjacent indices `i` and `i + 1`), and `false` otherwise. The input array is guaranteed to contain no adjacent `1`s initially.

- Constraints: $1 \le |\text{flowerbed}| \le 2 \times 10^4$; `flowerbed[i]` is `0` or `1`; $0 \le n \le |\text{flowerbed}|$.

## Examples

```
Example 1:
Input:  flowerbed = [1, 0, 0, 0, 1], n = 1
Output: true
Explanation:
  Indices 1 and 3 are adjacent to existing flowers at indices 0 and 4, so they cannot be used.
  Index 2 has empty neighbors on both sides (indices 1 and 3), allowing 1 new flower:
  [1, 0, 1, 0, 1]. Since 1 >= n, return true.

Example 2:
Input:  flowerbed = [1, 0, 0, 0, 1], n = 2
Output: false
Explanation:
  Only index 2 is eligible for planting. Once index 2 is planted, indices 1 and 3 remain
  blocked, so at most 1 new flower can be placed. Since 1 < 2, return false.
```

<figure>
<img src="../figures/ch11_can_place_flowers.svg" alt="Can Place Flowers diagram"/>
</figure>

## Intuition: plant at every legal spot, count, and exit early

In `flowerbed = [1, 0, 0, 0, 1]`, plots `1` and `3` are blocked by the existing flowers at indices `0` and `4`, leaving only plot `2` open for a single new flower (`n = 1` returns `true`, while `n = 2` returns `false`). On an open stretch such as `[0, 0, 0]` at the left edge, planting as far left as possible at index `0` blocks only index `1` and still leaves index `2` open (2 flowers), whereas waiting to plant at index `1` blocks both `0` and `2` (1 flower). Because every flower contributes the same unit value of `1`, delaying a legal placement can never create extra room later.

Let $m = |\text{flowerbed}|$ denote the number of plots. A dynamic programming formulation such as the weighted non-adjacent selection in House Robber ([2.17](../ch02-dynamic-programming/house-robber.md)) solves this problem in $O(m)$ time, while backtracking over every valid subset requires exponential $O(2^m)$ time. Because every newly planted flower contributes an identical unit value of `1` rather than distinct plot weights, dynamic programming is unnecessary: a single left-to-right greedy pass is exact.

A plot at index $i$ ($0 \le i < m$) is plantable if and only if `flowerbed[i] == 0` and both adjacent plots are empty (treating out-of-bounds positions beyond either edge as virtual zeros). **Exchange argument:** Let $i^{\star}$ be the smallest legal plantable index, and let $S$ be any optimal valid set of newly planted indices, with size $|S|$. If $i^{\star} \notin S$, then either $i^{\star} + 1 \in S$ or neither $i^{\star}$ nor $i^{\star} + 1$ belongs to $S$. In the first case, replacing $i^{\star} + 1$ with $i^{\star}$ preserves $|S|$ and maintains non-adjacency because $i^{\star} - 1$ is empty and $i^{\star}$ is strictly farther from $i^{\star} + 2$. In the second case, inserting $i^{\star}$ strictly increases $|S|$, contradicting optimality. Therefore, planting at the earliest legal index always belongs to an optimal solution. In the algorithm, the loop evaluates `isLeftEmpty` and `isRightEmpty` at each index `i`, immediately writes `flowerbed[i] = 1` to block `i + 1`, increments `flowers`, and exits early once `flowers >= n`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Because every valid placement carries identical unit weight, an exchange argument guarantees that committing greedily to the leftmost legal empty plot never reduces the maximum total number of flowers that can be planted in the remaining suffix.

</div>

The state-progression table below traces `flowerbed = [0, 0, 1, 0, 0, 0, 1]` with target `n = 2`:

| Index `i` | `flowerbed[i]` | `isLeftEmpty` | `isRightEmpty` | Decision | `flowerbed` (after) | `flowers` |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | true (left edge) | true (`bed[1] == 0`) | Plant at `0` | `[1, 0, 1, 0, 0, 0, 1]` | 1 |
| 1 | 0 | false (`bed[0] == 1`) | false (`bed[2] == 1`) | Skip | `[1, 0, 1, 0, 0, 0, 1]` | 1 |
| 2 | 1 | - | - | Occupied; skip | `[1, 0, 1, 0, 0, 0, 1]` | 1 |
| 3 | 0 | false (`bed[2] == 1`) | true (`bed[4] == 0`) | Skip | `[1, 0, 1, 0, 0, 0, 1]` | 1 |
| 4 | 0 | true (`bed[3] == 0`) | true (`bed[5] == 0`) | Plant at `4`; exit (`2 >= 2`) | `[1, 0, 1, 0, 1, 0, 1]` | 2 |

<div class="callout warn">
<span class="label">Watch out</span>

Two boundary traps commonly break implementations. First, the outer boundaries at `i == 0` and `i == lastIndex` act as virtual zeros; indexing `flowerbed[i - 1]` or `flowerbed[i + 1]` without short-circuit bounds guards triggers an out-of-bounds error, while forbidding edge placements undercounts inputs such as `[0, 0, 1]`. Second, when `n == 0`, the function must return `true` even if zero flowers are planted; evaluating `if (flowers >= n) return true` inside every iteration (or guarding `n <= 0` up front) ensures correct termination.

</div>

```kotlin
for (i in indices):
    val isLeftEmpty = (i == 0 || flowerbed[i-1] == 0)
    val isRightEmpty = (i == lastIndex || flowerbed[i+1] == 0)
    if (flowerbed[i] == 0 && isLeftEmpty && isRightEmpty) {
        flowers++
        flowerbed[i] = 1            # plant: mark it so neighbors skip
    }
    if (flowers >= n) return true
return false
```

**Why is marking (`flowerbed[i] = 1`) necessary?** Each newly planted flower must prevent its adjacent plot from being planted on the next iteration. Without the in-place mark, `[0,0,0]` would erroneously count three placements instead of two. This in-place mutation implements the [11.0](pattern-primer.md) greedy commit-and-advance pattern.

**Why the boundary check `i == 0 || ...`?** The first and last plots each have only one neighbor. Short-circuit logical OR treats the missing outer neighbor as empty without allocating sentinel padding around the array.

## Approach 1: Scan-only without mutation

Counting each maximal run of $z$ consecutive zeros between two planted flowers and adding $\lfloor (z - 1) / 2 \rfloor$ (with boundary adjustments at the two ends, where each open edge acts as one extra zero) avoids mutating the input array. The logic is equally $O(m)$ time and $O(1)$ space, though care is required to handle edge runs correctly.

## Approach 2: Greedy plant-and-mark (repository version, optimal)

```kotlin
class CanPlaceFlowers {
    /**
     * @param flowerbed 0=empty, 1=planted
     * @param n          flowers to plant
     * @return          true iff n flowers can be planted non-adjacently
     */
    fun canPlaceFlowers(flowerbed: IntArray, n: Int): Boolean {
        var flowers = 0

        for (i in 0 until flowerbed.size) {
            val isLeftEmpty = (i == 0 || flowerbed[i - 1] == 0)
            val isRightEmpty = (i == flowerbed.lastIndex || flowerbed[i + 1] == 0)

            if (flowerbed[i] == 0 && isLeftEmpty && isRightEmpty) {
                flowers++
                flowerbed[i] = 1            // plant: block the neighbors
            }
            if (flowers >= n) return true   // early exit
        }
        return false
    }
}
```

```java
public class CanPlaceFlowers {
    /**
     * @param flowerbed 0=empty, 1=planted
     * @param n          flowers to plant
     * @return          true iff n flowers can be planted non-adjacently
     */
    public boolean canPlaceFlowers(int[] flowerbed, int n) {
        int planted = 0;

        for (int i = 0; i < flowerbed.length; i++) {
            boolean left = i == 0 || flowerbed[i - 1] == 0;
            boolean right = i == flowerbed.length - 1 || flowerbed[i + 1] == 0;

            if (flowerbed[i] == 0 && left && right) {
                planted++;
                flowerbed[i] = 1;            // plant: block the neighbors
            }
            if (planted >= n) return true;   // early exit
        }

        return false;
    }
}
```

```cpp
#include <vector>

class CanPlaceFlowers {
public:
    /**
     * @param flowerbed 0=empty, 1=planted
     * @param n          flowers to plant
     * @return          true iff n flowers can be planted non-adjacently
     */
    bool canPlaceFlowers(std::vector<int>& flowerbed, int n) {
        int planted = 0;

        for (int i = 0; i < (int)flowerbed.size(); i++) {
            bool left = i == 0 || flowerbed[i - 1] == 0;
            bool right = i == (int)flowerbed.size() - 1 || flowerbed[i + 1] == 0;

            if (flowerbed[i] == 0 && left && right) {
                planted++;
                flowerbed[i] = 1;            // plant: block the neighbors
            }
            if (planted >= n) return true;   // early exit
        }

        return false;
    }
};
```

```python
def can_place_flowers(flowerbed: list[int], n: int) -> bool:
    """
    @param flowerbed: 0=empty, 1=planted
    @param n:          flowers to plant
    @return:          true iff n flowers can be planted non-adjacently
    """
    planted = 0

    for i in range(len(flowerbed)):
        left = i == 0 or flowerbed[i - 1] == 0
        right = i == len(flowerbed) - 1 or flowerbed[i + 1] == 0

        if flowerbed[i] == 0 and left and right:
            planted += 1
            flowerbed[i] = 1                # plant: block the neighbors

        if planted >= n:
            return True                     # early exit

    return False
```

```rust
impl Solution {
    /// @param flowerbed 0=empty, 1=planted
    /// @param n         flowers to plant
    /// @return          true iff n flowers can be planted non-adjacently
    pub fn can_place_flowers(mut flowerbed: Vec<i32>, n: i32) -> bool {
        if n <= 0 {
            return true;
        }

        let mut planted = 0;
        let len = flowerbed.len();

        for i in 0..len {
            let left_empty = i == 0 || flowerbed[i - 1] == 0;
            let right_empty = i + 1 == len || flowerbed[i + 1] == 0;

            if flowerbed[i] == 0 && left_empty && right_empty {
                flowerbed[i] = 1;           // plant: block the neighbors
                planted += 1;
                if planted >= n {
                    return true;            // early exit
                }
            }
        }

        false
    }
}
```

## Dry run

**Input:** `flowerbed = [1,0,0,0,1]`, `n = 2`.

```
i=0 (1): not empty -> skip.
i=1 (0): left = bed[0]=1 -> not empty -> skip.
i=2 (0): left = bed[1]=0, right = bed[3]=0 -> plant.  planted=1.  bed=[1,0,1,0,1].
i=3 (0): left = bed[2]=1 -> not empty -> skip.   (the mark at i=2 blocked it)
i=4 (1): skip.

planted=1 < n=2 -> false
```

After planting at `i = 2`, the neighbor check at `i = 3` observes the updated `1` and skips that plot. For `n = 1`, the early exit returns `true` immediately at `i = 2`.

## Complexity

**Time.** Let $m = |\text{flowerbed}|$ denote the number of plots. One linear pass over `flowerbed` inspects each plot once:

$$
T(m) = O(m)
$$

**Space.** In-place updates using constant auxiliary memory:

$$
S(m) = O(1)
$$

## Variants & follow-ups

- **House Robber** ([2.17](../ch02-dynamic-programming/house-robber.md)): the weighted maximization version of the same non-adjacency constraint, which requires dynamic programming because plots have distinct values.
- **Interview follow-up:** "Why is a greedy scan sufficient here instead of dynamic programming?" Every flower contributes an identical unit value of `1`. By an exchange argument (see [11.0](pattern-primer.md)), replacing the first flower in any optimal solution with a placement at the earliest legal index cannot violate adjacency to the right and preserves the total count.
