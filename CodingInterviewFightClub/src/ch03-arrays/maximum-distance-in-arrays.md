# 3.48 Maximum Distance In Arrays

> **Source:** [`src/main/kotlin/array/greedy/MaximumDistanceInArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/greedy/MaximumDistanceInArray.kt)
> **Pattern:** global min/max tracking · **Core page**

## The Problem

Given $k$ sorted integer arrays, select two integers $a$ and $b$ from two **different** arrays such that the absolute distance $|a - b|$ is maximized, and return this maximum distance.

- Constraints: $2 \le k \le 10^5$; each array is non-empty and sorted in non-decreasing order.

## Examples

```
Example 1
Input:  arrays = [[1, 2, 3], [4, 5], [1, 2, 3]]
Output: 4
Explanation: Selecting 1 from array 0 (or array 2) and 5 from array 1 gives
  |5 - 1| = 4. Choosing 1 and 3 from different arrays yields only |3 - 1| = 2.

Example 2
Input:  arrays = [[1, 4], [0, 5]]
Output: 4
Explanation: The global minimum 0 and global maximum 5 both belong to array 1,
  so they cannot be paired. Valid cross-array endpoint pairs give |5 - 1| = 4
  and |4 - 0| = 4, making 4 the maximum achievable distance.
```

<figure>
<img src="../figures/ch03_maximum_distance_in_arrays.svg" alt="Maximum Distance In Arrays diagram"/>
</figure>

## Intuition: Pairing Current Extremes with Running Global Extremes

Consider `arrays = [[1, 2, 3], [4, 5], [1, 2, 3]]`. Because every array is already sorted in non-decreasing order, only its first (minimum) and last (maximum) elements can participate in a maximum absolute difference. Seed the running extremes from array `0` (`[1, 2, 3]`): the smallest value seen so far is `minValue = 1` and the largest is `maxValue = 3`. When array `1` (`[4, 5]`) arrives, pairing its maximum `5` with the earlier minimum `1` gives `|5 - 1| = 4`, and pairing its minimum `4` with the earlier maximum `3` gives `|3 - 4| = 1`. Only after recording `maxDistance = 4` does the scan fold `[4, 5]` into the running extremes, updating `maxValue` to `5`. When array `2` (`[1, 2, 3]`) arrives, pairing its endpoints against `minValue = 1` and `maxValue = 5` yields `|3 - 1| = 2` and `|5 - 1| = 4`, confirming `4` as the global maximum.

By contrast, comparing the endpoints of every unordered pair of distinct array indices $(i, j)$ with $i \neq j$ across $k$ arrays requires $O(k^2)$ time, which exceeds time limits when $k$ reaches $10^5$. Conversely, computing a single global minimum and a single global maximum across all $k$ arrays in one pass fails whenever both extremes originate from the same array: for `[[1, 10], [4, 5]]`, taking `10 - 1 = 9` violates the constraint that the two chosen integers must come from distinct arrays.

Formally, for any current array index $i \ge 1$, let `minValue` denote the minimum first element and `maxValue` denote the maximum last element across all strictly earlier arrays $j \in \{0, \dots, i - 1\}$. Because each array is sorted, the maximum absolute difference between any element of array $i$ and any element of an earlier array $j < i$ is achieved at the endpoints:

$$
\max\bigl(|\text{arrays}[i].\text{last}() - \text{minValue}|,\; |\text{maxValue} - \text{arrays}[i].\text{first}()|\bigr)
$$

In the algorithm, evaluating this expression and updating `maxDistance` *before* updating `minValue` and `maxValue` with array $i$'s endpoints guarantees that every candidate difference pairs one endpoint from array $i$ with one endpoint from a strictly earlier array $j < i$. As $i$ sweeps from `1` to `k - 1`, every unordered pair $\{j, i\}$ is implicitly evaluated when its larger index $i$ is visited.

```kotlin
var minValue = arrays[0].first()
var maxValue = arrays[0].last()
var maxDistance = 0

for (i in 1 until arrays.size) {
    val currentMin = arrays[i].first()
    val currentMax = arrays[i].last()

    maxDistance = maxOf(
        maxDistance,
        abs(currentMax - minValue),   // this max vs an earlier min
        abs(maxValue - currentMin)    // this min vs an earlier max
    )

    minValue = minOf(minValue, currentMin)
    maxValue = maxOf(maxValue, currentMax)
}
return maxDistance
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Evaluating array $i$'s endpoints against the running global extremes of arrays $0 \dots i - 1$ before incorporating array $i$ into those extremes enforces the distinct-array constraint automatically while scanning all $k$ arrays in $O(k)$ time and $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

The running extremes are initialized from <code>arrays[0]</code> and the loop starts at index <code>1</code>, which is always valid because the problem guarantees $k \ge 2$ and non-empty arrays. Single-element arrays (where <code>currentMin == currentMax</code>) and arrays containing negative integers are handled uniformly. Even if array $i$ lies entirely below all prior arrays (so <code>currentMax &lt; minValue</code>), <code>maxValue - currentMin</code> is strictly positive and dominates <code>|currentMax - minValue|</code>, while using <code>abs</code> guarantees non-negativity on both terms.

</div>

### State Progression Trace

Consider `arrays = [[1, 2, 3], [4, 5], [1, 2, 3]]`, initialized with `minValue = 1`, `maxValue = 3`, and `maxDistance = 0`:

| `i` | `arrays[i]` | `(currentMin, currentMax)` | Prior `(minValue, maxValue)` | Candidates `(|curMax - min|, |max - curMin|)` | `maxDistance` | Updated `(minValue, maxValue)` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `1` | `[4, 5]` | `(4, 5)` | `(1, 3)` | `(|5 - 1|, |3 - 4|) = (4, 1)` | `4` | `(1, 5)` |
| `2` | `[1, 2, 3]` | `(1, 3)` | `(1, 5)` | `(|3 - 1|, |5 - 1|) = (2, 4)` | `4` | `(1, 5)` |

## Approach 1: Running Extremes (Reference Implementation, Optimal)

```kotlin
class MaximumDistanceInArray {
    /**
     * @param arrays sorted arrays
     * @return      max distance between two arrays
     */
    fun maxDistance(arrays: List<IntArray>): Int {
        var minValue = arrays[0].first()
        var maxValue = arrays[0].last()
        var maxDistance = 0

        for (i in 1 until arrays.size) {
            val currentMin = arrays[i].first()
            val currentMax = arrays[i].last()

            maxDistance = maxOf(
                maxDistance,
                abs(currentMax - minValue),
                abs(maxValue - currentMin)
            )

            minValue = minOf(minValue, currentMin)
            maxValue = maxOf(maxValue, currentMax)
        }
        return maxDistance
    }
}
```

```java
public class MaximumDistanceInArrays {
    /**
     * @param arrays sorted arrays
     * @return      max distance between two arrays
     */
    public int maxDistance(List<List<Integer>> arrays) {
        int min = arrays.get(0).get(0);
        int max = arrays.get(0).get(arrays.get(0).size() - 1);
        int best = 0;

        for (int i = 1; i < arrays.size(); i++) {
            int curMin = arrays.get(i).get(0);
            int curMax = arrays.get(i).get(arrays.get(i).size() - 1);

            best = Math.max(best, Math.max(curMax - min, max - curMin));

            min = Math.min(min, curMin);
            max = Math.max(max, curMax);
        }

        return best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>
#include <cstdlib>

class MaximumDistanceInArrays {
public:
    /**
     * @param arrays sorted arrays
     * @return      max distance between two arrays
     */
    int maxDistance(std::vector<std::vector<int>>& arrays) {
        int min = arrays[0].front();
        int max = arrays[0].back();
        int best = 0;

        for (int i = 1; i < (int)arrays.size(); i++) {
            int curMin = arrays[i].front();
            int curMax = arrays[i].back();

            best = std::max(best, std::max(std::abs(curMax - min), std::abs(max - curMin)));

            min = std::min(min, curMin);
            max = std::max(max, curMax);
        }

        return best;
    }
};
```

```python
def max_distance(arrays: list[list[int]]) -> int:
    """
    @param arrays: sorted arrays
    @return:       max distance between two arrays
    """
    min_value = arrays[0][0]
    max_value = arrays[0][-1]
    best = 0

    for arr in arrays[1:]:
        cur_min, cur_max = arr[0], arr[-1]

        best = max(best, cur_max - min_value, max_value - cur_min)

        min_value = min(min_value, cur_min)
        max_value = max(max_value, cur_max)

    return best
```

```rust
impl Solution {
    /// @param arrays sorted arrays
    /// @return      max distance between two arrays
    pub fn max_distance(arrays: Vec<Vec<i32>>) -> i32 {
        let mut min_value = arrays[0][0];
        let mut max_value = *arrays[0].last().unwrap();
        let mut best = 0;

        for arr in arrays.iter().skip(1) {
            let (cur_min, cur_max) = (arr[0], *arr.last().unwrap());

            best = best.max((cur_max - min_value).abs().max((max_value - cur_min).abs()));

            min_value = min_value.min(cur_min);
            max_value = max_value.max(cur_max);
        }

        best
    }
}
```

## Dry Run

**Input:** `arrays = [[1,2,3],[4,5],[1,2,3]]`.

```
init:    min=1, max=3, best=0
[4,5]:   best = max(0, |5 - 1|, |3 - 4|) = max(0, 4, 1) = 4; min=1, max=5
[1,2,3]: best = max(4, |3 - 1|, |5 - 1|) = max(4, 2, 4) = 4; min=1, max=5
Output: 4
```

Evaluating `abs(currentMax - minValue)` and `abs(maxValue - currentMin)` prior to updating `minValue` and `maxValue` ensures that both candidate differences always combine endpoints from strictly distinct arrays.

## Complexity

**Time.** The algorithm examines only the first and last element of each of the $k$ arrays in a single pass:

$$
T(k) = O(k)
$$

**Space.** Only constant scalar state (`minValue`, `maxValue`, and `maxDistance`) is maintained:

$$
S(k) = O(1)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "How does the algorithm guarantee that the chosen minimum and maximum come from different arrays?" Because `maxDistance` is updated using the running `minValue` and `maxValue` accumulated strictly from arrays $0 \dots i - 1$ *before* incorporating array $i$'s endpoints, every candidate difference pairs one endpoint from array $i$ with one endpoint from an earlier array.
