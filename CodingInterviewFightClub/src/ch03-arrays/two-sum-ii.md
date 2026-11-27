# 3.1 Two Sum II: Input Array Is Sorted

> **Source:** [`src/main/kotlin/array/twopointer/TwoSum_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/TwoSum_II.kt)
> **Pattern:** converge (Dance 1) · **Core page (the two-pointer archetype)**

## The Problem

Given a **1-indexed** integer array `numbers` sorted in non-decreasing order and an integer `target`, find two distinct elements whose sum equals `target` and return their 1-based indices `[i, j]`. Exactly one valid pair exists, and each element may be used at most once.

- Constraints: $2 \le n \le 3 \times 10^4$, sorted ascending.

## Examples

```
Example 1
Input:  numbers = [2, 7, 11, 15], target = 9
Output: [1, 2]
Explanation: The 1-indexed positions 1 and 2 hold 2 and 7, whose sum is 2 + 7 = 9.

Example 2
Input:  numbers = [2, 3, 4], target = 6
Output: [1, 3]
Explanation: The 1-indexed positions 1 and 3 hold 2 and 4, whose sum is 2 + 4 = 6.

Example 3
Input:  numbers = [-1, 0], target = -1
Output: [1, 2]
Explanation: The 1-indexed positions 1 and 2 hold -1 and 0, whose sum is -1 + 0 = -1.
```

<figure>
<img src="../figures/ch03_two_sum_ii.svg" alt="Two Sum II diagram"/>
</figure>

## Intuition: Monotonicity of the Pair Sum

Consider `numbers = [2, 7, 11, 15]` with `target = 9`, starting with one pointer at the smallest element (`start = 0`, value `2`) and one at the largest (`end = 3`, value `15`). Their sum is `2 + 15 = 17`, which exceeds `9`. Because the array is sorted in non-decreasing order, `2` is the smallest partner available for `15`; pairing `15` with `7` or `11` can produce only larger sums. Thus `15` cannot belong to the solution and is ruled out in a single step by decrementing `end` to `2`. Next, `2 + 11 = 13 > 9` rules out `11` by moving `end` to `1`, and `2 + 7 = 9` locates the answer `[1, 2]` (1-based) in three probes.

For an array of length $n$, testing every pair `(i, j)` with $i < j$ costs $O(n^2)$ time. A hash table reduces runtime to $O(n)$ expected time, but it consumes $O(n)$ auxiliary memory and discards the sorted precondition. Binary searching for `target - numbers[i]` at each index `i` achieves $O(1)$ space at the cost of $O(n \log n)$ time.

The sorted precondition admits an $O(n)$ time, $O(1)$ space solution through monotonicity of the pair sum. Initialize two 0-based pointers at the extremes of the array, `start = 0` and `end = n - 1`, and evaluate `sum = numbers[start] + numbers[end]`. Conceptually, the pair sums `numbers[i] + numbers[j]` form an $n \times n$ matrix that is non-decreasing along every row and down every column, and `(start, end)` probes the top-right corner of the active search rectangle. For any remaining index `k` strictly inside the active range:

- If `sum < target`, the current sum is too small. Because `numbers[end]` is the largest remaining candidate, every pair `(start, k)` with `start < k <= end` satisfies `numbers[start] + numbers[k] <= sum < target`. This inequality eliminates the entire row corresponding to `start`, so the algorithm increments `start` by `1`.
- If `sum > target`, the current sum is too large. Because `numbers[start]` is the smallest remaining candidate, every pair `(k, end)` with `start <= k < end` satisfies `numbers[k] + numbers[end] >= sum > target`. This inequality eliminates the entire column corresponding to `end`, so the algorithm decrements `end` by `1`.
- If `sum == target`, the unique solution has been located, and the algorithm returns `[start + 1, end + 1]`.

Let `(i*, j*)` denote the 0-based indices of the unique valid pair. Because each iteration discards only provably infeasible candidates, the invariant `start <= i* < j* <= end` holds before every probe; meanwhile, the distance `end - start` shrinks by `1` per step, so the loop terminates in at most $n - 1$ iterations. This invariant represents Dance 1 from [3.0](pattern-primer.md) in its canonical form.

<div class="callout keyidea">
<span class="label">Key idea</span>

Probing the top-right corner <code>(start, end)</code> of the sorted pair-sum matrix allows every comparison against <code>target</code> to eliminate either an entire row or an entire column in O(1) time, reducing the search from O(n^2) to O(n) with O(1) space.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

The problem requires 1-based output indices, so the return statement must emit <code>[start + 1, end + 1]</code> rather than raw 0-based offsets. The loop condition must remain strict (<code>start &lt; end</code>) because the same array element cannot be used twice. Duplicate values at distinct indices (such as <code>[3, 3]</code> with <code>target = 6</code>) are handled accurately because <code>start = 0</code> and <code>end = 1</code> are distinct indices.

</div>

### State Progression

Tracing `numbers = [2, 7, 11, 15]` with `target = 9` illustrates row and column elimination step by step:

| Step | `start` (`numbers[start]`) | `end` (`numbers[end]`) | `sum` | Comparison vs. `9` | Eliminated Candidates | Next State |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` (`2`) | `3` (`15`) | `17` | `17 > 9` | All pairs `(*, 3)` involving `15` | `end -> 2` |
| 2 | `0` (`2`) | `2` (`11`) | `13` | `13 > 9` | All pairs `(*, 2)` involving `11` | `end -> 1` |
| 3 | `0` (`2`) | `1` (`7`) | `9` | `9 == 9` | Target found | Return `[1, 2]` |

In three comparisons, the algorithm discards both infeasible columns and returns the 1-based pair `[1, 2]`.

## Approach 1: Hash Map (Unsorted Generalization)

Iterating through the array while storing previously seen values and querying `target - x` for each element `x` in a hash map solves the problem in $O(n)$ time and $O(n)$ space. Although valid for arbitrary inputs, this method ignores the sorted order and fails to achieve the $O(1)$ auxiliary space bound enabled by monotonicity.

## Approach 2: Converging Two Pointers (Reference Implementation, Optimal)

```kotlin
/**
 * @param numbers the 1-indexed sorted array
 * @param target  the sum to find
 * @return        the 1-based indices [i, j] of the two numbers, or empty if none
 */
fun twoSum(numbers: IntArray, target: Int): IntArray {
    var start = 0
    var end = numbers.lastIndex

    while (start < end) {
        val sum = numbers[start] + numbers[end]
        when {
            sum == target -> return intArrayOf(start + 1, end + 1)
            sum < target  -> start++    // need a bigger sum -> advance left
            else          -> end--      // need a smaller sum -> retreat right
        }
    }
    return intArrayOf()   // unreachable given "exactly one solution"
}
```

```java
public class TwoSumII {
    /**
     * @param numbers the 1-indexed sorted array
     * @param target  the sum to find
     * @return        the 1-based indices [i, j] of the two numbers, or empty if none
     */
    public int[] twoSum(int[] numbers, int target) {
        int start = 0, end = numbers.length - 1;

        while (start < end) {
            int sum = numbers[start] + numbers[end];
            if (sum == target) return new int[]{start + 1, end + 1};
            if (sum < target) start++;
            else end--;
        }

        return new int[0];
    }
}
```

```cpp
#include <vector>

class TwoSumII {
public:
    /**
     * @param numbers the 1-indexed sorted array
     * @param target  the sum to find
     * @return        the 1-based indices [i, j] of the two numbers, or empty if none
     */
    std::vector<int> twoSum(const std::vector<int>& numbers, int target) {
        int start = 0, end = (int)numbers.size() - 1;

        while (start < end) {
            int sum = numbers[start] + numbers[end];
            if (sum == target) return {start + 1, end + 1};
            if (sum < target) start++;
            else end--;
        }

        return {};
    }
};
```

```python
def two_sum(numbers: list[int], target: int) -> list[int]:
    """
    @param numbers: the 1-indexed sorted array
    @param target:  the sum to find
    @return:        the 1-based indices [i, j] of the two numbers, or empty if none
    """
    start, end = 0, len(numbers) - 1

    while start < end:
        s = numbers[start] + numbers[end]
        if s == target:
            return [start + 1, end + 1]
        if s < target:
            start += 1          # need a bigger sum -> advance left
        else:
            end -= 1            # need a smaller sum -> retreat right

    return []
```

```rust
impl Solution {
    /// @param numbers the 1-indexed sorted array
    /// @param target  the sum to find
    /// @return        the 1-based indices [i, j] of the two numbers, or empty if none
    pub fn two_sum(numbers: Vec<i32>, target: i32) -> Vec<i32> {
        let (mut start, mut end) = (0usize, numbers.len() - 1);

        while start < end {
            let sum = numbers[start] + numbers[end];
            if sum == target {
                return vec![start as i32 + 1, end as i32 + 1];
            }
            if sum < target {
                start += 1;
            } else {
                end -= 1;
            }
        }
        vec![]
    }
}
```

## Dry Run

**Input:** `numbers = [2, 7, 11, 15]`, `target = 9`.

```
start=0  end=3  sum = 2 + 15 = 17 > 9  -> end=2   (15 can't pair with anyone)
start=0  end=2  sum = 2 + 11 = 13 > 9  -> end=1   (11 dies too)
start=0  end=1  sum = 2 + 7  = 9  == 9 -> return [1, 2] ✓
```

The corresponding elimination across the candidate pair matrix proceeds as follows:

```
       2    7   11   15
  2    ✗    ✓    ✗    ✗        (17>9 kills the 15 column; 13>9 kills the 11 column)
  7
 11
 15
```

The first comparison (`sum = 17 > 9`) establishes that `2 + 15`, `7 + 15`, and `11 + 15` all exceed the target. Because `numbers[0] = 2` is the minimum remaining element, `2 + 15` is the smallest possible pair sum involving `15`; since it already exceeds `9`, no pair containing `15` can equal the target, justifying the elimination of the entire `15` column in constant time.

## Complexity

**Time.** Each iteration advances exactly one pointer inward without crossing, so the two pointers perform at most $n - 1$ steps combined:

$$
T(n) = O(n)
$$

**Space.** The algorithm uses only two index variables:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **3Sum** ([3.2](three-sum.md)): embeds this converging two-pointer scan inside an outer loop that fixes a third element.
- **4Sum** ([`src/main/kotlin/array/twopointer/4Sum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/4Sum.kt)): nests the two-pointer base case inside two outer loops (or recursive $k$-sum) with sorted deduplication.
- **Container With Most Water and Trapping Rain Water** ([`src/main/kotlin/array/twopointer/TrappingRainWater.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/TrappingRainWater.kt)): apply the same converging pointer structure, deciding which boundary wall to discard rather than which sum to adjust.
- **Interview follow-up:** "What changes if the input array is not sorted?" Without sorted order, monotonicity no longer holds, so the algorithm must either use a hash map in $O(n)$ time and $O(n)$ space, or sort the array first in $O(n \log n)$ time before applying two pointers.
- **Interview follow-up:** "Prove that the loop terminates." The non-negative integer quantity `end - start` starts at $n - 1$ and strictly decreases by $1$ on every iteration, guaranteeing termination in at most $n - 1$ iterations.
