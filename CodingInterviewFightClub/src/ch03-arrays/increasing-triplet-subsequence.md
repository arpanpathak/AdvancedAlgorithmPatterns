# 3.21 Increasing Triplet Subsequence

> **Source:** [`src/main/kotlin/array/greedy/IncreasingTripletSequence.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/greedy/IncreasingTripletSequence.kt)
> **Pattern:** Two running minima · **Core page**

## The Problem

Given an integer array `nums`, determine whether there exist indices `i < j < k` such that `nums[i] < nums[j] < nums[k]`. The solution must run in $O(n)$ time and $O(1)$ auxiliary space.

- Constraints: $1 \le n \le 5 \times 10^5$.

## Examples

```
Input:  nums = [1,2,3,4,5]   -> Output: true   (1 < 2 < 3)
Input:  nums = [5,4,3,2,1]   -> Output: false
Input:  nums = [2,1,5,0,4,6] -> Output: true   (1 < 4 < 6)
```

<figure>
<img src="../figures/ch03_increasing_triplet_subsequence.svg" alt="Increasing Triplet Subsequence diagram"/>
</figure>

## Intuition: Tracking Two Running Minima

Enumerating all index triples `(i, j, k)` requires $O(n^3)$ time. Precomputing a prefix-minimum array and a suffix-maximum array reduces the time complexity to $O(n)$ by testing whether `prefixMin[j] < nums[j] < suffixMax[j]` at each interior index `j`, but it allocates $O(n)$ auxiliary memory. Similarly, applying general patience sorting for Longest Increasing Subsequence ([2.19](../ch02-dynamic-programming/longest-increasing-subsequence.md)) solves the problem in $O(n \log n)$ time and $O(n)$ space. Because the target subsequence length is fixed at `3`, the full dynamic table collapses to two scalar thresholds.

To determine whether an element `nums[k]` completes a strictly increasing triplet, the algorithm only needs to know whether a strictly increasing pair `(nums[i], nums[j])` with `i < j < k` and `nums[j] < nums[k]` exists in the prefix `nums[0..k - 1]`. Among all valid length-2 increasing subsequences seen so far, only the one with the minimum second element `secondSmallest` must be retained, because any value exceeding a larger second element also exceeds `secondSmallest`. By the same dominance argument, minimizing future values of `secondSmallest` requires tracking only the minimum single element `smallest` seen so far.

```kotlin
var (smallest, secondSmallest) = Pair(Int.MAX_VALUE, Int.MAX_VALUE)

for (num in nums) {
    when {
        num <= smallest -> smallest = num
        num <= secondSmallest -> secondSmallest = num
        else -> return true       // num > both: i < j < k found
    }
}
return false
```

<div class="callout keyidea">
<span class="label">Key idea</span>

At every step, <code>smallest</code> holds the minimum tail of any length-1 increasing subsequence seen so far, and <code>secondSmallest</code> holds the minimum tail of any length-2 increasing subsequence seen so far. Even if a later element lowers <code>smallest</code>, the stored value of <code>secondSmallest</code> still witnesses an earlier element strictly smaller than it, so any subsequent element greater than <code>secondSmallest</code> guarantees a valid increasing triplet.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Both comparisons must use non-strict inequality (<code>&lt;=</code>) rather than strict inequality (<code>&lt;</code>). Because the triplet must be strictly increasing, duplicate values such as <code>[1, 1, 1]</code> or <code>[2, 2, 3]</code> must be absorbed by the first two branches instead of falling through to the <code>else</code> branch. Initializing both thresholds to <code>Int.MAX_VALUE</code> also handles inputs containing <code>Int.MAX_VALUE</code> safely: such an element satisfies <code>num &lt;= smallest</code> or <code>num &lt;= secondSmallest</code> and never triggers a false positive. Arrays with fewer than three elements cannot reach the <code>else</code> branch and return <code>false</code>.

</div>

### State Progression Trace

Consider `nums = [2, 1, 5, 0, 4, 6]`, initialized with `smallest = ∞` and `secondSmallest = ∞`:

| Index | `num` | Branch Taken | `smallest` | `secondSmallest` | Decision |
| :---: | :---: | :--- | :---: | :---: | :--- |
| 0 | `2` | `2 <= ∞` | `2` | `∞` | Lower length-1 tail |
| 1 | `1` | `1 <= 2` | `1` | `∞` | Lower length-1 tail |
| 2 | `5` | `5 > 1` and `5 <= ∞` | `1` | `5` | Form length-2 pair `(1, 5)` |
| 3 | `0` | `0 <= 1` | `0` | `5` | Lower length-1 tail; `(1, 5)` witness remains valid |
| 4 | `4` | `4 > 0` and `4 <= 5` | `0` | `4` | Tighten length-2 tail to `(0, 4)` |
| 5 | `6` | `6 > 0` and `6 > 4` | `0` | `4` | Return `true` (`0 < 4 < 6`) |

Notice that at index `3`, overwriting `smallest` with `0` does not invalidate `secondSmallest = 5`: if index `4` had been `6`, the algorithm would have returned `true` immediately, witnessed by the earlier pair `(1, 5)` followed by `6`.

## Approach 1: Patience Sorting for General LIS ($O(n \log n)$)

Applying the general patience-sorting algorithm from [2.19](../ch02-dynamic-programming/longest-increasing-subsequence.md) and checking whether the tail array reaches length 3 produces the correct result. However, maintaining a full dynamic table incurs $O(n \log n)$ time and $O(n)$ space when only two tail thresholds are required.

## Approach 2: Two Running Minima (Optimal)

```kotlin
class IncreasingTripletSequence {
    /**
     * @param nums input array
     * @return     true iff an increasing triplet exists
     */
    fun increasingTriplet(nums: IntArray): Boolean {
        var (smallest, secondSmallest) = Pair(Int.MAX_VALUE, Int.MAX_VALUE)

        for (num in nums) {
            when {
                num <= smallest -> smallest = num
                num <= secondSmallest -> secondSmallest = num
                else -> return true
            }
        }
        return false
    }
}
```

```java
public class IncreasingTripletSubsequence {
    /**
     * @param nums input array
     * @return     true iff an increasing triplet exists
     */
    public boolean increasingTriplet(int[] nums) {
        int smallest = Integer.MAX_VALUE, second = Integer.MAX_VALUE;

        for (int num : nums) {
            if (num <= smallest) smallest = num;
            else if (num <= second) second = num;
            else return true;
        }
        return false;
    }
}
```

```cpp
#include <vector>
#include <climits>

class IncreasingTripletSubsequence {
public:
    /**
     * @param nums input array
     * @return     true iff an increasing triplet exists
     */
    bool increasingTriplet(std::vector<int>& nums) {
        int smallest = INT_MAX, second = INT_MAX;

        for (int num : nums) {
            if (num <= smallest) smallest = num;
            else if (num <= second) second = num;
            else return true;
        }
        return false;
    }
};
```

```python
def increasing_triplet(nums: list[int]) -> bool:
    """
    @param nums: input array
    @return:     true iff an increasing triplet exists
    """
    smallest = second = float("inf")

    for num in nums:
        if num <= smallest:
            smallest = num
        elif num <= second:
            second = num
        else:
            return True
    return False
```

```rust
impl Solution {
    /// @param nums input array
    /// @return     true iff an increasing triplet exists
    pub fn increasing_triplet(nums: Vec<i32>) -> bool {
        let (mut smallest, mut second) = (i32::MAX, i32::MAX);

        for num in nums {
            if num <= smallest {
                smallest = num;
            } else if num <= second {
                second = num;
            } else {
                return true;
            }
        }
        false
    }
}
```

## Dry Run

**Input:** `nums = [2,1,5,0,4,6]`.

```
smallest=MAX, second=MAX
2:  2 <= MAX -> smallest=2
1:  1 <= 2 -> smallest=1
5:  5 > 1, 5 <= MAX -> second=5
0:  0 <= 1 -> smallest=0          (refresh: never hurts)
4:  4 > 0, 4 <= 5 -> second=4
6:  6 > 0 && 6 > 4 -> return true ✓   (triplet 0 < 4 < 6)
```

Updating `smallest` to `0` does not invalidate `second`. The invariant guarantees that a valid first element strictly smaller than `second` appeared prior to `second`, even after `smallest` is lowered by a later index. In this trace, the enabling pair `1 < 5` (indices `1 < 2`) is updated to `0` and `4`, yielding the triplet `0 < 4 < 6` (indices `3 < 4 < 5`). For the strictly decreasing input `[5,4,3,2,1]`, every element updates `smallest` and `second` remains `MAX`, returning `false`.

## Complexity

**Time.** Single linear pass over the array:

$$
T(n) = O(n)
$$

**Space.** Two scalar variables:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Longest Increasing Subsequence** ([2.19](../ch02-dynamic-programming/longest-increasing-subsequence.md)): the general formulation; this problem is its length-3 special case.
- **Longest Increasing Path** (`grid/`): the two-dimensional generalization on a matrix.
- **Follow-up question:** *Why does overwriting `smallest` with a later, smaller value preserve correctness?* Any valid triplet that could have used the previous `smallest` remains valid because `secondSmallest` already records a pair whose first element preceded it. Lowering `smallest` can only make future length-2 pairs easier to form, while the two `<=` branches maintain the invariant and the `else` branch establishes existence.
