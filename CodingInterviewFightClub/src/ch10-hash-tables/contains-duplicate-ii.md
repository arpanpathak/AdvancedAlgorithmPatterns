# 10.2 Contains Duplicate II

> **Source:** [`src/main/kotlin/array/hashtable/ContainsDuplicate_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/ContainsDuplicate_II.kt)
> **Pattern:** value-to-last-index map · **Core page**

## The Problem

Given a $0$-indexed integer array `nums` of length $n$ and a non-negative integer `k`, return `true` if there exist two **distinct** indices `i` and `j` ($0 \le i < j < n$) such that `nums[i] == nums[j]` and `|i - j| <= k`. Otherwise, return `false`. When `k == 0`, no two distinct indices can satisfy `|i - j| <= 0`, so the result is always `false`.

- Constraints: $1 \le n \le 10^5$; $-10^9 \le \text{nums}[i] \le 10^9$; $0 \le k \le 10^5$.

## Examples

```
Example 1
Input:  nums = [1, 2, 3, 1], k = 3
Output: true
Explanation:
  Value 1 appears at indices 0 and 3.
  Their index distance is |3 - 0| = 3 <= 3, so a valid nearby duplicate exists.

Example 2
Input:  nums = [1, 0, 1, 1], k = 1
Output: true
Explanation:
  Value 1 appears at indices 0, 2, and 3.
  The pair (0, 2) has distance |2 - 0| = 2 > 1, which is too far,
  but the pair (2, 3) has distance |3 - 2| = 1 <= 1, returning true.

Example 3
Input:  nums = [1, 2, 3, 1, 2, 3], k = 2
Output: false
Explanation:
  Every repeated value is separated by distance 3:
  1 at (0, 3), 2 at (1, 4), and 3 at (2, 5).
  Because 3 > 2 for all equal pairs, no valid pair exists.
```

<figure>
<img src="../figures/ch10_contains_duplicate_ii.svg" alt="Contains Duplicate II diagram"/>
</figure>

## Intuition: Store Only the Most Recent Occurrence

Consider `nums = [1, 0, 1, 1]` with maximum allowed gap `k = 1`. Value `1` first appears at index `0`, then again at index `2` (distance `2 - 0 = 2 > 1`, too far), and finally at index `3` (distance `3 - 2 = 1 <= 1`, a match). Once index `2` has been checked and found too far from index `0`, index `0` can never help any future index `i > 2` because index `2` is always strictly closer to `i`. Storing only the latest index seen for each value is therefore enough.

Comparing every pair of indices $(i, j)$ with $0 \le i < j < n$ checks up to $\binom{n}{2} = \Theta(n^2)$ pairs, which exceeds time limits when $n = 10^5$. Even restricting the inner scan to the trailing window $[i - k, i - 1]$ costs $\Theta(nk)$ time in the worst case, degrading to $\Theta(n^2)$ whenever $k = \Theta(n)$. The asymptotic bottleneck stems from repeatedly scanning prior positions to test membership for the current value `nums[i]`.

A hash map eliminates the inner scan by compressing the history of each distinct value $v$ to a single integer: the most recent index $p < i$ at which $v$ appeared. Because the scan visits indices $i$ in strictly increasing order, any older occurrence $p' < p < i$ satisfies $i - p' > i - p$. In the algorithm, this inequality means that if the stored latest index $p$ fails the check $i - p \le k$, no earlier index $p'$ can succeed either, so overwriting `map[v] = i` discards strictly dominated history while keeping every distance query $O(1)$ expected time.

<div class="callout keyidea">
<span class="label">Key idea</span>

For each distinct value $v$, the nearest prior duplicate to any future index $i$ is always its most recent occurrence $p = \max\{j < i : \text{nums}[j] = v\}$. Retaining only the mapping $v \mapsto p$ satisfies the monotonicity invariant $i - p < i - p'$ for all earlier occurrences $p' < p$, reducing window membership testing from $O(k)$ to $O(1)$ expected time.

</div>

<div class="callout warn">
<span class="label">Boundary condition</span>

The constraint allows $k = 0$. When $k = 0$, the strict distinctness requirement $i \ne j$ implies $|i - j| \ge 1 > 0$, so no valid pair can exist. Updating `map[nums[i]] = i` only *after* evaluating `i - prev <= k` guarantees that index `i` is never compared against itself, ensuring `false` is returned automatically for $k = 0$.

</div>

**State progression on `nums = [1, 0, 1, 1]`, `k = 1`:**

| Step `i` | `nums[i]` | Prior `prev = map[nums[i]]` | Distance `i - prev <= k` | Action | `map` state after step |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `0` | `1` | absent | N/A | Insert `1 -> 0` | `{1: 0}` |
| `1` | `0` | absent | N/A | Insert `0 -> 1` | `{1: 0, 0: 1}` |
| `2` | `1` | `0` | `2 - 0 = 2 <= 1` (false) | Overwrite `1 -> 2` | `{1: 2, 0: 1}` |
| `3` | `1` | `2` | `3 - 2 = 1 <= 1` (true) | Return `true` | `{1: 2, 0: 1}` |

**The `k`-window alternative:** A sliding `HashSet` of capacity $k$ (inserting `nums[i]` and evicting `nums[i - k - 1]` when `i > k`) also solves the problem as a direct representation of a window of width $k$, bounding auxiliary space to $O(\min(n, k))$. The value-to-last-index map avoids explicit eviction logic and aligns with the state-compression principle used in [Chapter 3](../ch03-arrays/index.md).

## Approach 1: Pairwise Comparison

Compare all pairs of occurrences for each value. When all elements are equal, this requires $O(n^2)$ time, which exceeds acceptable bounds for $n = 10^5$.

## Approach 2: Value-to-Last-Index Map (Optimal)

```kotlin
class ContainsDuplicate_II {
    /**
     * @param nums input array
     * @param k    max allowed distance between equal values
     * @return     true iff some value repeats within distance k
     */
    fun containsNearbyDuplicate(nums: IntArray, k: Int): Boolean {
        val map = mutableMapOf<Int, Int>()          // value -> most recent index

        for (i in nums.indices) {
            val previousIndex = map[nums[i]]

            previousIndex?.let {
                if (i - it <= k) return true        // within distance k
            }
            map[nums[i]] = i                        // refresh the most recent index
        }
        return false
    }
}
```

```java
import java.util.*;

public class ContainsDuplicateII {
    /**
     * @param nums input array
     * @param k    max allowed distance between equal values
     * @return     true iff some value repeats within distance k
     */
    public boolean containsNearbyDuplicate(int[] nums, int k) {
        Map<Integer, Integer> map = new HashMap<>();    // value -> most recent index

        for (int i = 0; i < nums.length; i++) {
            Integer prev = map.get(nums[i]);
            if (prev != null && i - prev <= k) return true;
            map.put(nums[i], i);
        }

        return false;
    }
}
```

```cpp
#include <unordered_map>
#include <vector>

class ContainsDuplicateII {
public:
    /**
     * @param nums input array
     * @param k    max allowed distance between equal values
     * @return     true iff some value repeats within distance k
     */
    bool containsNearbyDuplicate(std::vector<int>& nums, int k) {
        std::unordered_map<int, int> map;               // value -> most recent index

        for (int i = 0; i < (int)nums.size(); i++) {
            if (map.count(nums[i]) && i - map[nums[i]] <= k) return true;
            map[nums[i]] = i;
        }

        return false;
    }
};
```

```python
def contains_nearby_duplicate(nums: list[int], k: int) -> bool:
    """
    @param nums: input array
    @param k:    max allowed distance between equal values
    @return:     true iff some value repeats within distance k
    """
    last = {}                                    # value -> most recent index

    for i, num in enumerate(nums):
        if num in last and i - last[num] <= k:
            return True
        last[num] = i

    return False
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param nums input array
    /// @param k    max allowed distance between equal values
    /// @return     true iff some value repeats within distance k
    pub fn contains_nearby_duplicate(nums: Vec<i32>, k: i32) -> bool {
        let mut last: HashMap<i32, usize> = HashMap::new(); // value -> most recent index

        for (i, &num) in nums.iter().enumerate() {
            if last.get(&num).is_some_and(|&prev| i - prev <= k as usize) {
                return true;
            }
            last.insert(num, i);
        }

        false
    }
}
```

## Dry Run

**Input:** `nums = [1,0,1,1]`, `k = 1`.

```
map = {}
i=0 (1): not seen.  store 1 -> 0.      map={1:0}
i=1 (0): not seen.  store 0 -> 1.      map={1:0, 0:1}
i=2 (1): seen at 0: 2-0 = 2 > k=1 -> no.  refresh: 1 -> 2.   map={1:2, 0:1}
i=3 (1): seen at 2: 3-2 = 1 <= k=1 -> return true ✓
```

The update at `i = 2` is essential: the occurrence at index `0` becomes obsolete because index `2` is closer to every subsequent `1`. Overwriting `1 -> 0` ensures each distance check tests the nearest prior candidate.

## Complexity

**Time.** One linear pass with $O(1)$ expected hash-map operations:

$$
T(n) = O(n)
$$

**Space.** At most one entry per distinct value:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Contains Duplicate I and III:** Variant I tests for any duplicate using a hash set. Variant III enforces both index-distance and value-difference bounds, requiring an ordered structure (such as a balanced binary search tree over the window) in $O(\log k)$ time per element.
- **Longest Substring Without Repeating Characters** ([`src/main/kotlin/string/sliding_window/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/string/sliding_window/)): Uses the same value-to-last-index map to advance the left boundary of a sliding window rather than returning early.
- **Degree of an Array** ([`src/main/kotlin/array/hashtable/DegreeOfAnArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/DegreeOfAnArray.kt)): Extends per-value state to track both the first and last occurrence indices.
- **Correctness discussion:** Overwriting a value's index never discards a valid solution because the distance to the nearest duplicate is always realized by the most recent prior occurrence; any earlier occurrence is strictly farther away.
