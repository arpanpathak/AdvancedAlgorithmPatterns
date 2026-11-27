# 1.20 Valley Element

> **Source:** [`src/main/kotlin/binarysearch/ValleyElement.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/ValleyElement.kt)
> **Pattern:** monotone slope descent (mirror of peak finding) · **Variant page**

## The Problem

A **valley** (local minimum) in an array is an element strictly smaller than both of its immediate neighbors, where out-of-bounds boundaries are treated as $+\infty$ (`Int.MAX_VALUE`). The repository provides two implementations:

- `findValleyElementBinary`: returns the value of any valley element using an exclusive upper bound.
- `findValley`: returns the value of any valley element using an inclusive upper bound and non-strict neighbor checks.

Return the value of **any** valley element, or `null` / `-1` if the array is empty.

## Examples

```
Example 1
Input:  nums = [5, 3, 1, 2, 4]
Output: 1
Explanation: Value 1 at index 2 is strictly smaller than both immediate neighbors (nums[1] = 3 and nums[3] = 2), so 1 is returned as a valley element.

Example 2
Input:  nums = [5, 4, 3, 2, 1]
Output: 1
Explanation: The array is strictly decreasing. Treating the out-of-bounds right sentinel nums[5] as +infinity, nums[4] = 1 satisfies 2 > 1 < +infinity, making 1 a valley element.

Example 3
Input:  nums = [1, 2, 3, 4, 5]
Output: 1
Explanation: The array is strictly increasing. Treating the out-of-bounds left sentinel nums[-1] as +infinity, nums[0] = 1 satisfies +infinity > 1 < 2, making 1 a valley element.
```

<figure>
<img src="../figures/ch01_valley_element.svg" alt="Valley Element diagram"/>
</figure>

## Intuition: Mirror of Peak Finding

Consider the decreasing array `nums = [5, 4, 3, 2, 1]` and probe the midpoint `mid = 2`, where `nums[2] = 3` and its right neighbor is `nums[3] = 2`. Because `3 > 2`, the values are sloping downhill to the right. Following that descent must reach a valley: either the values eventually turn upward, or they keep falling to the last element `1`, which sits strictly below the $+\infty$ right boundary sentinel. That single comparison eliminates indices `0..2` (`left = 3`), and the next probe at `mid = 4` certifies `1` directly.

A linear scan examines every index $i \in [0, n - 1]$ against its two neighbors in $O(n)$ time, ignoring the discrete topology enforced by the $+\infty$ boundary sentinels.

Whereas [1.6](find-peak-element.md) ascends toward a local maximum, valley finding descends toward a local minimum by inverting the slope comparison. At any candidate index `mid`, comparing `nums[mid]` with its right neighbor `nums[mid + 1]` resolves the direction of descent:

- If `nums[mid] > nums[mid + 1]`, the sequence is strictly decreasing at `mid`. Continuing rightward, the values either drop all the way to index $n - 1$ (which is a valley because its right boundary sentinel is $+\infty$) or turn upward at some earlier index (which is a valley). Thus, at least one valley is guaranteed to exist in `[mid + 1, right)`, allowing the entire prefix `[left, mid]` to be discarded (`left = mid + 1`).
- Otherwise (`nums[mid] <= nums[mid + 1]`), the sequence does not descend to the right. Walking leftward from `mid` must likewise encounter a turning point or reach index `0` (where the left sentinel is $+\infty$), guaranteeing a valley in `[left, mid]` (`right = mid`).

<div class="callout keyidea">
<span class="label">Key idea</span>

The boundary sentinels <code>nums[-1] = +infinity</code> and <code>nums[n] = +infinity</code> ensure that every finite non-empty array contains at least one local minimum. Always stepping toward the strictly smaller neighbor preserves the invariant that a valley exists inside the active half-open interval <code>[left, right)</code> while halving its width at every iteration.

</div>

Reading both neighbors with `Int.MAX_VALUE` sentinels enables an early return whenever `mid` is already a valley, matching the boundary-safe formulation in [1.7](find-peak-element-safe.md). The state progression table below traces `findValleyElementBinary` on a monotone decreasing array `nums = [5, 4, 3, 2, 1]`:

| Step | `left` | `right` | `mid` | `leftNeighbor` | `nums[mid]` | `rightNeighbor` | Decision |
|---|---|---|---|---|---|---|---|
| 1 | `0` | `5` | `2` | `4` | `3` | `2` | `3 > 2` (descending right) -> `left = 3` |
| 2 | `3` | `5` | `4` | `2` | `1` | `+inf` | `1 < 2` and `1 < +inf` -> return `1` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Guard against empty input arrays before initializing the interval. When an input contains adjacent equal values (a flat plateau), strict inequality (<code>nums[mid] &lt; leftNeighbor &amp;&amp; nums[mid] &lt; rightNeighbor</code>) cannot certify an interior plateau element as a strict valley, whereas non-strict inequality (as in <code>findValley</code>) accepts weak local minima.

</div>

## Approach: Valley-Descent Binary Search

```kotlin
/**
 * @param nums the input array (boundaries treated as +infinity)
 * @return     the value of any valley element, or null if nums is empty
 */
fun findValleyElementBinary(nums: IntArray): Int? {
    if (nums.isEmpty()) return null

    var (left, right) = 0 to nums.size

    while (left < right) {
        val mid = left + (right - left) / 2

        // Sentinel reads: outside the array counts as +infinity.
        val leftNeighbor  = if (mid > 0) nums[mid - 1] else Int.MAX_VALUE
        val rightNeighbor = if (mid < nums.size - 1) nums[mid + 1] else Int.MAX_VALUE

        when {
            // Direct hit: strictly smaller than both neighbors.
            nums[mid] < leftNeighbor && nums[mid] < rightNeighbor -> return nums[mid]
            // Still falling to the right -> valley is strictly to the right.
            nums[mid] > rightNeighbor -> left = mid + 1
            // Rising to the left -> valley is at or to the left.
            else -> right = mid
        }
    }
    return null // Unreachable for a valid non-empty array
}

/**
 * @param arr the input array (boundaries treated as +infinity)
 * @return    the value of any valley element, or null if arr is empty
 */
fun findValley(arr: IntArray): Int? {
    if (arr.isEmpty()) return null
    if (arr.size == 1) return arr[0]

    var low = 0
    var high = arr.size - 1
    while (low <= high) {
        val mid = low + (high - low) / 2
        val leftVal  = if (mid > 0) arr[mid - 1] else Int.MAX_VALUE
        val rightVal = if (mid < arr.size - 1) arr[mid + 1] else Int.MAX_VALUE

        when {
            arr[mid] <= leftVal && arr[mid] <= rightVal -> return arr[mid]
            leftVal < arr[mid] -> high = mid - 1   // moving toward the descending slope
            else               -> low = mid + 1
        }
    }
    return null
}
```

```java
public class ValleyElement {
    /**
     * @param nums the input array (boundaries treated as +infinity)
     * @return     the value of any valley element, or -1 if nums is empty
     */
    public int findValleyElementBinary(int[] nums) {
        if (nums.length == 0) return -1;
        int left = 0, right = nums.length;

        while (left < right) {
            int mid = left + (right - left) / 2;
            int leftNeighbor  = mid > 0 ? nums[mid - 1] : Integer.MAX_VALUE;
            int rightNeighbor = mid < nums.length - 1 ? nums[mid + 1] : Integer.MAX_VALUE;
            if (nums[mid] < leftNeighbor && nums[mid] < rightNeighbor) return nums[mid];
            if (nums[mid] > rightNeighbor) left = mid + 1;
            else right = mid;
        }

        return -1;
    }
}
```

```cpp
#include <vector>
#include <climits>

class ValleyElement {
public:
    /**
     * @param nums the input array (boundaries treated as +infinity)
     * @return     the value of any valley element, or -1 if nums is empty
     */
    int findValleyElementBinary(const std::vector<int>& nums) {
        if (nums.empty()) return -1;
        int left = 0, right = (int)nums.size();

        while (left < right) {
            int mid = left + (right - left) / 2;
            int leftNeighbor  = mid > 0 ? nums[mid - 1] : INT_MAX;
            int rightNeighbor = mid < (int)nums.size() - 1 ? nums[mid + 1] : INT_MAX;
            if (nums[mid] < leftNeighbor && nums[mid] < rightNeighbor) return nums[mid];
            if (nums[mid] > rightNeighbor) left = mid + 1;
            else right = mid;
        }

        return -1;
    }
};
```

```python
def find_valley(nums: list[int]) -> int:
    """
    @param nums: the input array (boundaries treated as +infinity)
    @return:     the value of any valley element, or -1 if nums is empty
    """
    if not nums:
        return -1
    left, right = 0, len(nums)

    while left < right:
        mid = left + (right - left) // 2
        left_neighbor  = nums[mid - 1] if mid > 0 else float("inf")
        right_neighbor = nums[mid + 1] if mid < len(nums) - 1 else float("inf")
        if nums[mid] < left_neighbor and nums[mid] < right_neighbor:
            return nums[mid]
        if nums[mid] > right_neighbor:
            left = mid + 1
        else:
            right = mid

    return -1
```

```rust
impl Solution {
    /// @param nums the input array (boundaries treated as +infinity)
    /// @return     the value of any valley element, or -1 if nums is empty
    pub fn find_valley(nums: Vec<i32>) -> i32 {
        if nums.is_empty() {
            return -1;
        }
        let (mut left, mut right) = (0usize, nums.len());

        while left < right {
            let mid = left + (right - left) / 2;
            let left_neighbor = nums.get(mid.wrapping_sub(1)).map_or(i32::MAX, |&v| v);
            let right_neighbor = nums.get(mid + 1).map_or(i32::MAX, |&v| v);
            if nums[mid] < left_neighbor && nums[mid] < right_neighbor {
                return nums[mid];
            }
            if nums[mid] > right_neighbor {
                left = mid + 1;
            } else {
                right = mid;
            }
        }
        -1
    }
}
```

## Dry Run

**Input:** `nums = [5, 3, 1, 2, 4]`

```
left=0  right=5  mid=2  nums[2]=1, L=3, R=2
  1 < 3 && 1 < 2? YES -> return 1 ✓
```

**Input:** `nums = [5, 4, 3, 2, 1]` (monotone decreasing: valley at the end)

```
left=0  right=5  mid=2  nums[2]=3, L=4, R=2
  3 < 4 && 3 < 2? NO  |  3 > 2 (falling) -> left=3
left=3  right=5  mid=4  nums[4]=1, L=2, R=+inf
  1 < 2 && 1 < +inf? YES -> return 1 ✓   (the right sentinel certifies the last element)
```

**Input:** `nums = [1, 2, 3, 4, 5]` (monotone increasing: valley at the start)

```
left=0  right=5  mid=2  nums[2]=3, L=2, R=4
  3 < 2 && 3 < 4? NO  |  3 > 4? NO -> right=2
left=0  right=2  mid=1  nums[1]=2, L=1, R=3
  2 < 1? NO | 2 > 3? NO -> right=1
left=0  right=1  mid=0  nums[0]=1, L=+inf, R=2
  1 < +inf && 1 < 2? YES -> return 1 ✓   (the left sentinel certifies the first element)
```

## Complexity

**Time.** $O(\log n)$, since each iteration halves the search interval and performs $O(1)$ sentinel neighbor reads.

**Space.** $O(1)$.

## Variants and Follow-Ups

- **[1.6](find-peak-element.md) and [1.7](find-peak-element-safe.md):** symmetric peak-finding formulations obtained by reversing the inequality directions and swapping `MIN`/`MAX` sentinels.
- **Maximum of a bitonic array:** applies the same slope-based binary search in the ascending direction.
- **Follow-up question:** "How does the algorithm behave if the array contains a plateau of equal adjacent values?" Strict `<` and `>` comparisons cannot determine a descent direction across a flat segment. Using non-strict `<=` and `>=` comparisons (as in `findValley`) still returns a weak local minimum, though a strict local minimum may not exist on inputs containing plateaus.
