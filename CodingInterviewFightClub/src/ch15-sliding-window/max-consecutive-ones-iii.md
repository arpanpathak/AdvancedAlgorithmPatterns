# 15.7 Max Consecutive Ones III

> **Source:** [`src/main/kotlin/sliding_window/MaxConsecutiveOnes_III.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sliding_window/MaxConsecutiveOnes_III.kt)
> **Pattern:** flip-budget window · **Core page**

## The Problem

Given a binary array `nums` ($\text{nums}[i] \in \{0, 1\}$) and an integer `k`, return the length of the **longest contiguous subarray containing at most $k$ zeros** (equivalently, the longest contiguous run of `1`s obtainable by flipping at most $k$ zeros to `1`s). When $k = 0$, no flips are permitted, and the answer is the longest existing run of consecutive `1`s.

- Constraints: $1 \le n \le 10^5$; $\text{nums}[i] \in \{0, 1\}$; $0 \le k \le n$.

## Examples

```
Input:  nums = [1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], k = 2
Output: 6
Explanation: Flipping the two zeros at indices 5 and 10 converts the subarray
  nums[5..10] = [0, 1, 1, 1, 1, 0] into [1, 1, 1, 1, 1, 1] of length 6
  (similarly, flipping indices 4 and 5 gives nums[4..9] of length 6).
  Every length-7 subarray contains at least 3 zeros, exceeding k = 2.
```

```
Input:  nums = [0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1], k = 3
Output: 10
Explanation: Subarray nums[2..11] = [1, 1, 0, 0, 1, 1, 1, 0, 1, 1] has length 10
  and contains 3 zeros (at indices 4, 5, and 9). Flipping those three zeros
  produces 10 consecutive 1s, and no length-11 subarray has at most 3 zeros.
```

<figure>
<img src="../figures/ch15_max_consecutive_ones_iii.svg" alt="Max Consecutive Ones III diagram"/>
</figure>

## Intuition: Tracking the Remaining Flip Budget

Trace `nums = [1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0]` with flip budget `k = 2`. Reading from index `0`, the first five elements `[1, 1, 1, 0, 0]` spend both flip tokens (`K = 0`, width `5`). When a third `0` enters at index `5`, the budget drops to `K = -1`. Rather than shrinking the window below width `5`, the algorithm slides `left` forward by one position on each over-budget step, keeping width `5` intact until `nums[3] = 0` exits at `right = 8` and refunds a token (`K = 0`). With the budget restored, index `9` (`1`) expands the window to `[0, 1, 1, 1, 1]` plus one zero, reaching width `6`.

### Why the Baseline Fails

Let $n = |\text{nums}|$ be the array length. Testing every starting index `left` and scanning `right` forward until `k + 1` zeros are encountered takes $O(n^2)$ time in the worst case (for instance, an all-ones array). Each new `left` restarts the zero counter from scratch instead of reusing the zero count already accumulated inside `[left + 1, right]`.

### The Structural Invariant

A subarray can be converted to all `1`s with at most $k$ flips if and only if it contains **at most $k$ zeros**. Because every subarray of a valid subarray also contains at most $k$ zeros, the predicate is monotone under contraction. The compact formulation maintains two pointers `left` and `right` alongside a remaining flip budget `K`, initialized to `k` and decremented whenever a `0` enters the window. When `K < 0`, advancing `left` by one keeps the window width `right - left` constant while checking whether the evicted element refunds a flip token:

```kotlin
var K = k
while (right < nums.size) {
    if (nums[right++] == 0) K--           // spent the budget on a zero
    if (K < 0) {                          // too many zeros: drop the leftmost
        K += 1 - nums[left++]             // +1 if it was a zero (refund), +0 if a one
    }
}
return right - left
```

<div class="callout keyidea">
<span class="label">Key idea</span>

On every iteration, `right` advances by 1 while `left` advances by at most 1 (only when `K < 0`). Consequently, the window width `right - left` is monotonically non-decreasing: once the window attains its maximum valid width, it glides rightward at that width whenever the budget is negative, so the terminal value `right - left` equals the maximum valid subarray length.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Because the non-shrinking `if` branch shifts `left` by only one position per step, the active window `[left, right)` may temporarily hold more than `k` zeros (`K < 0`) while preserving the best width reached earlier. If the problem requires the actual indices of an optimal subarray rather than only its length, use the explicit `while (remainingK < 0)` loop (`longestOnes1`) so the window invariant holds at every update.

</div>

### Intermediate State Progression (`nums = [1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0]`, `k = 2`)

| `right` (entered) | `nums[right]` | `K` Before Check | `K < 0`? | Evicted `nums[left]` | Updated `[left..right)` | Width |
|-------------------|---------------|------------------|----------|----------------------|-------------------------|-------|
| 0..2 | `1, 1, 1` | `2` | no | - | `[0..3)` | 3 |
| 3 | `0` | `1` | no | - | `[0..4)` | 4 |
| 4 | `0` | `0` | no | - | `[0..5)` | 5 |
| 5 | `0` | `-1` | yes | `nums[0] = 1` (`K = -1`) | `[1..6)` | 5 |
| 6..7 | `1, 1` | `-1` | yes | `nums[1]=1, nums[2]=1` | `[3..8)` | 5 |
| 8 | `1` | `-1` | yes | `nums[3] = 0` (`K = 0`) | `[4..9)` | 5 |
| 9 | `1` | `0` | no | - | `[4..10)` | 6 |
| 10 | `0` | `-1` | yes | `nums[4] = 0` (`K = 0`) | `[5..11)` | 6 |

The statement `K += 1 - nums[left++]` encodes a branchless refund: when the evicted element is `0`, `1 - 0 = 1` restores one unit of budget; when it is `1`, `1 - 1 = 0` leaves the budget unchanged. This mirrors the non-shrinking window invariant in [15.3](longest-repeating-character-replacement.md).

## Approach 1: Exhaustive Extension per Start Index ($O(n^2)$)

For each starting index `left`, extending `right` until the zero count exceeds `k` produces the correct result in quadratic time.

## Approach 2: Non-Shrinking Flip-Budget Window (Optimal)

```kotlin
class MaxConsecutiveOnes_III {
    /**
     * @param nums binary array
     * @param k    flips allowed
     * @return     longest subarray with at most k zeros
     */
    fun longestOnes(nums: IntArray, k: Int): Int {
        var left = 0
        var K = k                            // remaining flip budget
        var right = 0

        while (right < nums.size) {
            if (nums[right++] == 0)          // entering a zero spends the budget
                K--

            if (K < 0) {                     // over budget: drop the leftmost element
                K += 1 - nums[left++]        // +1 if it was a zero (refund), +0 if a one
            }
        }
        return right - left                  // the window never shrank below the max
    }

    // Another intuitive solution using an explicit while loop
    fun longestOnes1(nums: IntArray, k: Int): Int {
        var left = 0
        var remainingK = k
        var maxLen = 0

        for (right in nums.indices) {
            if (nums[right] == 0) remainingK--

            // If the window becomes invalid, move `left` forward
            while (remainingK < 0) {
                if (nums[left++] == 0) remainingK++
            }
            maxLen = maxOf(maxLen, right - left + 1)
        }
        return maxLen
    }
}
```

```java
public class MaxConsecutiveOnesIII {
    /**
     * @param nums binary array
     * @param k    flips allowed
     * @return     longest subarray with at most k zeros
     */
    public int longestOnes(int[] nums, int k) {
        int left = 0, right = 0, budget = k;

        while (right < nums.length) {
            if (nums[right++] == 0) budget--;      // entering a zero spends the budget

            if (budget < 0) {                      // over budget: drop the leftmost element
                budget += 1 - nums[left++];        // +1 if it was a zero (refund), +0 if a one
            }
        }

        return right - left;                       // the window never shrank below the max
    }
}
```

```cpp
#include <vector>

class MaxConsecutiveOnesIII {
public:
    /**
     * @param nums binary array
     * @param k    flips allowed
     * @return     longest subarray with at most k zeros
     */
    int longestOnes(std::vector<int>& nums, int k) {
        int left = 0, right = 0, budget = k;

        while (right < (int)nums.size()) {
            if (nums[right++] == 0) budget--;      // entering a zero spends the budget

            if (budget < 0) {                      // over budget: drop the leftmost element
                budget += 1 - nums[left++];        // +1 if it was a zero (refund), +0 if a one
            }
        }

        return right - left;                       // the window never shrank below the max
    }
};
```

```python
def longest_ones(nums: list[int], k: int) -> int:
    """
    @param nums: binary array
    @param k:    flips allowed
    @return:     longest subarray with at most k zeros
    """
    left = 0
    budget = k
    right = 0

    while right < len(nums):
        if nums[right] == 0:                 # entering a zero spends the budget
            budget -= 1
        right += 1

        if budget < 0:                       # over budget: drop the leftmost element
            if nums[left] == 0:
                budget += 1                  # refund the spent zero
            left += 1

    return right - left                      # the window never shrank below the max
```

```rust
impl Solution {
    /// @param nums binary array
    /// @param k    flips allowed
    /// @return     longest subarray with at most k zeros
    pub fn longest_ones(nums: Vec<i32>, k: i32) -> i32 {
        let mut left = 0usize;
        let mut budget = k;

        for &num in &nums {
            if num == 0 {
                budget -= 1;
            }
            if budget < 0 {
                budget += 1 - nums[left];
                left += 1;
            }
        }
        (nums.len() - left) as i32
    }
}
```

## Dry Run

**Input:** `nums = [1,1,1,0,0,0,1,1,1,1,0]`, `k = 2`.

```
budget = 2, left = 0, right = 0

right 0-2 (1,1,1): no budget change.  right=3.
right 3 (0): budget=1.  right=4.
right 4 (0): budget=0.  right=5.
right 5 (0): budget=-1 -> over budget: nums[0]=1 -> no refund, left=1.  right=6.
right 6 (1): budget=-1 -> nums[1]=1 -> left=2.  right=7.
right 7 (1): budget=-1 -> nums[2]=1 -> left=3.  right=8.
right 8 (1): budget=-1 -> nums[3]=0 -> refund, budget=0, left=4.  right=9.
right 9 (1): budget=0.  right=10.
right 10 (0): budget=-1 -> nums[4]=0 -> refund, budget=0, left=5.  right=11.

return 11 - 5 = 6 ✓   (the window [5..11) = [0,1,1,1,1,0], two zeros)
```

Whenever `budget < 0`, advancing `left` by one element shifts the window rightward without reducing its width. If the evicted element is `0`, the budget recovers by 1; if it is `1`, the budget remains negative until a `0` exits. At termination, `right - left = 11 - 5 = 6` equals the longest valid subarray.

## Complexity

Let $n = |\text{nums}|$ denote the array length.

**Time.** One pass in which each pointer advances at most $n$ times:

$$
T(n) = O(n)
$$

Each iteration increments `right` once and executes at most one conditional `left` increment with constant arithmetic.

**Space.** Constant auxiliary state:

$$
S(n) = O(1)
$$

Only the scalar indices `left`, `right`, and remaining budget `K` are stored.

## Variants and Follow-Ups

- **Longest Repeating Character Replacement** ([15.3](longest-repeating-character-replacement.md)): extends the same replacement-budget technique to a 26-character alphabet.
- **Longest Subarray Of 1s After Deleting One Element** ([15.10](longest-subarray-of-ones-after-deleting-one.md)): fixes `k = 1` and subtracts 1 from the window width to account for mandatory deletion.
- **Max Consecutive Ones (I and II):** special cases with `k = 0` (pure runs) and `k = 1` (at most one flip).
- **Invariant summary:** Because `right` increments by 1 on every iteration and `left` increments by at most 1 when `budget < 0`, `right - left` never decreases and its terminal value is guaranteed to be the maximum valid length.
