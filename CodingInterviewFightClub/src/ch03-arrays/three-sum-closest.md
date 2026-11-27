# 3.38 Three Sum Closest

> **Source:** [`src/main/kotlin/array/twopointer/ThreeSumClosest.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/ThreeSumClosest.kt)
> **Pattern:** two-pointer closest sum · **Core page**

## The Problem

Given an integer array `nums` of length $n$ and an integer `target`, choose three distinct indices `i < j < k` such that the triplet sum `s = nums[i] + nums[j] + nums[k]` minimizes the absolute distance `|s - target|`, and return that sum `s` (not the indices or the difference). Assume that each input has a unique closest sum.

- Constraints: $3 \le n \le 500$; $-1000 \le \text{nums}[i] \le 1000$; $-10^4 \le \text{target} \le 10^4$.

## Examples

```
Example 1
Input:  nums = [-1, 2, 1, -4], target = 1
Output: 2
Explanation: The four possible triplet sums are:
  -1 + 2 + 1 = 2 (distance |2 - 1| = 1),
  -1 + 2 + (-4) = -3 (distance 4),
  -1 + 1 + (-4) = -4 (distance 5),
   2 + 1 + (-4) = -1 (distance 2).
  The closest sum to target = 1 is 2.

Example 2
Input:  nums = [0, 0, 0], target = 1
Output: 0
Explanation: Only one triplet (0, 0, 0) exists, giving sum 0 + 0 + 0 = 0.
```

<figure>
<img src="../figures/ch03_three_sum_closest.svg" alt="Three Sum Closest diagram"/>
</figure>

## Intuition: Converging Two-Pointer Search Tracking the Minimum Distance

Consider the example `nums = [-1, 2, 1, -4]` with `target = 1`. Sorting the array produces `[-4, -1, 1, 2]`. Fixing the first value at `-4` and placing pointers at the two remaining ends (`-1` and `2`) yields `-4 + (-1) + 2 = -3`, which is below `1`. Retreating the right pointer from `2` to `1` could only make the sum smaller and farther from `1`, so the left pointer must advance from `-1` to `1`, improving the sum to `-4 + 1 + 2 = -1`. Next, fixing `-1` with pointers at `1` and `2` gives `-1 + 1 + 2 = 2`, at distance `1` from `target = 1`, which beats every earlier candidate.

On an unsorted array of length $n$, enumerating every index triple `(i, j, k)` with `0 <= i < j < k < n` evaluates $\binom{n}{3} = O(n^3)$ sums. Even for $n = 500$, that exhaustive search performs over $2 \times 10^7$ iterations because it cannot discard candidate pairs once a sum overshoots or undershoots `target`.

Sorting `nums` in non-decreasing order in $O(n \log n)$ time unlocks the same monotonic pruning structure used in [3.2](three-sum.md). For each fixed pivot index `i`, pointers `left = i + 1` and `right = n - 1` bound the remaining sorted suffix and evaluate `sum = nums[i] + nums[left] + nums[right]`. After updating `closestSum` whenever `abs(sum - target) < abs(closestSum - target)`, the comparison between `sum` and `target` dictates a safe elimination step:

- If `sum < target`, every index $r'$ in the range $\text{left} < r' < \text{right}$ satisfies `nums[i] + nums[left] + nums[r'] <= sum < target`, so every pair `(left, r')` is at least as far from `target` as `(left, right)`. Incrementing `left` eliminates all dominated pairs in $O(1)$ time and moves the candidate sum upward toward `target`.
- If `sum > target`, every index $l'$ in the range $\text{left} < l' < \text{right}$ satisfies `nums[i] + nums[l'] + nums[right] >= sum > target`, so every pair `(l', right)` is at least as far from `target` as `(left, right)`. Decrementing `right` eliminates all dominated pairs in $O(1)$ time and moves the candidate sum downward toward `target`.
- If `sum == target`, the distance $|\text{sum} - \text{target}|$ is zero, which is globally minimal, so the algorithm returns `sum` immediately.

<div class="callout keyidea">
<span class="label">Key idea</span>

On a sorted suffix, the sign of <code>sum - target</code> identifies which pointer can safely discard an entire row or column of the pair search space without skipping a closer triple, reducing the search from O(n^3) to O(n^2).

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Initialize <code>closestSum</code> to the valid triple sum <code>nums[0] + nums[1] + nums[2]</code> rather than a sentinel such as <code>Int.MAX_VALUE</code>. Subtracting a negative <code>target</code> from <code>Int.MAX_VALUE</code> causes signed 32-bit integer overflow before <code>abs</code> is evaluated. Additionally, the outer loop must stop at <code>nums.size - 2</code> so that at least two indices remain to the right of pivot <code>i</code>.

</div>

```kotlin
nums.sort()
var closestSum = nums[0] + nums[1] + nums[2]

for (i in 0 until nums.size - 2) {
    var left = i + 1
    var right = nums.size - 1

    while (left < right) {
        val sum = nums[i] + nums[left] + nums[right]
        if (abs(sum - target) < abs(closestSum - target)) closestSum = sum

        when {
            sum < target -> left++
            sum > target -> right--
            else -> return sum
        }
    }
}
return closestSum
```

### State Progression

Tracing `nums = [-1, 2, 1, -4]` (sorted `[-4, -1, 1, 2]`) with `target = 1` starts with `closestSum = -4 + (-1) + 1 = -4` (`|-4 - 1| = 5`):

| Step | Pivot `i` (`nums[i]`) | `left` (`nums[left]`) | `right` (`nums[right]`) | `sum` | `\|sum - 1\|` | `closestSum` | Pointer Update |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` (`-4`) | `1` (`-1`) | `3` (`2`) | `-3` | `4` | `-3` | `sum < 1`, `left -> 2` |
| 2 | `0` (`-4`) | `2` (`1`) | `3` (`2`) | `-1` | `2` | `-1` | `sum < 1`, `left -> 3` (inner ends) |
| 3 | `1` (`-1`) | `2` (`1`) | `3` (`2`) | `2` | `1` | `2` | `sum > 1`, `right -> 2` (inner ends) |

All valid pivots have been exhausted (`i < 2`), so the algorithm returns `closestSum = 2`.

## Approach 1: Two-Pointer Closest Search (Repository Implementation, Optimal)

```kotlin
class ThreeSumClosest {
    /**
     * @param nums   input array
     * @param target target sum
     * @return       closest 3-sum
     */
    fun threeSumClosest(nums: IntArray, target: Int): Int {
        nums.sort()
        var closestSum = nums[0] + nums[1] + nums[2]

        for (i in 0 until nums.size - 2) {
            var left = i + 1
            var right = nums.size - 1

            while (left < right) {
                val sum = nums[i] + nums[left] + nums[right]
                if (abs(sum - target) < abs(closestSum - target)) closestSum = sum

                when {
                    sum < target -> left++
                    sum > target -> right--
                    else -> return sum
                }
            }
        }
        return closestSum
    }
}
```

```java
public class ThreeSumClosest {
    /**
     * @param nums   input array
     * @param target target sum
     * @return       closest 3-sum
     */
    public int threeSumClosest(int[] nums, int target) {
        Arrays.sort(nums);
        int closest = nums[0] + nums[1] + nums[2];

        for (int i = 0; i < nums.length - 2; i++) {
            int left = i + 1, right = nums.length - 1;

            while (left < right) {
                int sum = nums[i] + nums[left] + nums[right];
                if (Math.abs(sum - target) < Math.abs(closest - target)) closest = sum;

                if (sum < target) left++;
                else if (sum > target) right--;
                else return sum;
            }
        }

        return closest;
    }
}
```

```cpp
#include <vector>
#include <algorithm>
#include <cstdlib>

class ThreeSumClosest {
public:
    /**
     * @param nums   input array
     * @param target target sum
     * @return       closest 3-sum
     */
    int threeSumClosest(std::vector<int>& nums, int target) {
        std::sort(nums.begin(), nums.end());
        int closest = nums[0] + nums[1] + nums[2];

        for (int i = 0; i < (int)nums.size() - 2; i++) {
            int left = i + 1, right = nums.size() - 1;

            while (left < right) {
                int sum = nums[i] + nums[left] + nums[right];
                if (std::abs(sum - target) < std::abs(closest - target)) closest = sum;

                if (sum < target) left++;
                else if (sum > target) right--;
                else return sum;
            }
        }

        return closest;
    }
};
```

```python
def three_sum_closest(nums: list[int], target: int) -> int:
    """
    @param nums:   input array
    @param target: target sum
    @return:       closest 3-sum
    """
    nums.sort()
    closest = sum(nums[:3])

    for i in range(len(nums) - 2):
        left, right = i + 1, len(nums) - 1

        while left < right:
            total = nums[i] + nums[left] + nums[right]
            if abs(total - target) < abs(closest - target):
                closest = total

            if total < target:
                left += 1
            elif total > target:
                right -= 1
            else:
                return total

    return closest
```

```rust
use std::cmp::Ordering;

impl Solution {
    /// @param nums   input array
    /// @param target target sum
    /// @return       closest 3-sum
    pub fn three_sum_closest(mut nums: Vec<i32>, target: i32) -> i32 {
        nums.sort_unstable();
        let mut closest = nums[0] + nums[1] + nums[2];

        for i in 0..nums.len() - 2 {
            let (mut left, mut right) = (i + 1, nums.len() - 1);

            while left < right {
                let sum = nums[i] + nums[left] + nums[right];
                if (sum - target).abs() < (closest - target).abs() {
                    closest = sum;
                }
                match sum.cmp(&target) {
                    Ordering::Less => left += 1,
                    Ordering::Greater => right -= 1,
                    Ordering::Equal => return sum,
                }
            }
        }

        closest
    }
}
```

## Dry Run

**Input:** `nums = [-1,2,1,-4]` (sorted `[-4,-1,1,2]`), `target = 1`.

```
closest = -4-1+1 = -4.
i=0 (-4): l=1(-1), r=3(2): sum -3.  |-4-1|=5 > |-3-1|=4 -> closest=-3.  <1 -> l=2(1): sum -1 -> closest=-1.  <1 -> l=3 done.
i=1 (-1): l=2(1), r=3(2): sum 2.  |2-1|=1 < |-1-1|=2 -> closest=2.  >1 -> r=2 done.
i=2 (1): done.
Output: 2 ✓
```

## Complexity

**Time.** Sorting takes $O(n \log n)$ and the nested two-pointer sweep over an array of length $n$ takes $O(n^2)$:

$$
T(n) = O(n^2)
$$

Each of the $n - 2$ pivots runs one converging scan of at most $n - 1$ pointer moves, which dominates the initial sort.

**Space.** In-place sorting and constant auxiliary state:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Three Sum** ([3.2](three-sum.md)): exact zero-sum enumeration with deduplication instead of closest-sum tracking.
- **Interview follow-up:** "Why does the two-pointer scan remain valid when searching for the closest sum rather than an exact match?" On a sorted suffix, when `sum < target`, decreasing `right` can only produce smaller sums that are strictly farther from `target`, so advancing `left` is the only move that can improve the approximation. Symmetrically, when `sum > target`, only retreating `right` can reduce the distance.
