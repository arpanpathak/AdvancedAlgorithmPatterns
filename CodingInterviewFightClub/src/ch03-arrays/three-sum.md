# 3.2 Three Sum

> **Source:** [`src/main/kotlin/array/twopointer/ThreeSum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/ThreeSum.kt)
> **Pattern:** sort and converge · **Core page (sort, then reduce to Two Sum)**

## The Problem

Given an integer array `nums`, return **all** triples `[nums[i], nums[j], nums[k]]` with distinct indices `i < j < k` such that `nums[i] + nums[j] + nums[k] == 0`. The solution set must contain **no duplicate triples** (triples are unordered, so `[-1, 0, 1]` and `[0, 1, -1]` represent the same triple).

- Constraints: $3 \le n \le 3000$.

## Examples

```
Example 1
Input:  nums = [-1, 0, 1, 2, -1, -4]
Output: [[-1, -1, 2], [-1, 0, 1]]
Explanation: Two distinct value triples sum to 0 using distinct indices:
  -1 + (-1) + 2 = 0 and -1 + 0 + 1 = 0. Although -1 appears twice, duplicate
  triples equivalent to [-1, 0, 1] are emitted once.

Example 2
Input:  nums = [0, 1, 1]
Output: []
Explanation: The only possible triple sums to 0 + 1 + 1 = 2 != 0, so no valid triple exists.

Example 3
Input:  nums = [0, 0, 0]
Output: [[0, 0, 0]]
Explanation: The unique triple uses all three indices and sums to 0 + 0 + 0 = 0.
```

<figure>
<img src="../figures/ch03_three_sum.svg" alt="Three Sum diagram"/>
</figure>

## Intuition: Fix One Element, Then Converge

Consider the example `nums = [-1, 0, 1, 2, -1, -4]`. Sorting the array yields `[-4, -1, -1, 0, 1, 2]`, which groups equal values contiguously and makes pairwise sums monotonic. Fixing the pivot at `nums[1] = -1` leaves the sorted suffix `[-1, 0, 1, 2]` to supply two values summing to `+1`. Placing `start` at `-1` and `end` at `2` immediately hits `-1 + 2 = 1` and records `[-1, -1, 2]`; stepping both pointers inward to `0` and `1` hits `0 + 1 = 1` and records `[-1, 0, 1]`. When the outer loop reaches `nums[2] = -1`, skipping it because it equals `nums[1]` prevents recording `[-1, 0, 1]` a second time.

Without sorting, testing every index triple `(i, j, k)` in an array of length $n$ with a three-level nested loop requires $\binom{n}{3} = O(n^3)$ time and still demands canonical sorting and hashing of each matching triple to remove duplicates. For $n = 3000$, evaluating roughly $4.5 \times 10^9$ triples exceeds standard execution budgets.

Sorting `nums` once in $O(n \log n)$ time unlocks both **monotonic pair search** and **local duplicate grouping**. Once `nums` is sorted, fixing a pivot index `i` reduces the remaining subproblem to finding all distinct index pairs `(start, end)` in the sorted suffix `nums[i + 1 .. n - 1]` that satisfy `nums[start] + nums[end] == -nums[i]`, which is an instance of Two Sum II ([3.1](two-sum-ii.md)). Because the suffix is ordered:

- When `nums[i] + nums[start] + nums[end] < 0`, pairing `start` with any smaller right index `end'` in the range `start < end' < end` produces an even smaller sum, so incrementing `start` prunes all those pairs without losing any valid solution.
- When `nums[i] + nums[start] + nums[end] > 0`, pairing `end` with any larger left index `start'` in the range `start < start' < end` produces an even larger sum, so decrementing `end` prunes all those pairs safely.
- When the sum equals `0`, the triple `(nums[i], nums[start], nums[end])` is recorded and both pointers step inward past all adjacent duplicate copies of the matched values.

Each of the $n$ pivots performs an $O(n)$ linear convergence pass, yielding $O(n^2)$ total time. This bound is asymptotically optimal for enumeration because an array of length $n$ can contain $\Theta(n^2)$ distinct zero-sum triples.

Correct **deduplication** relies on three structural invariants:

1. **Duplicate first element:** after processing pivot `i`, skip any subsequent index where `nums[i] == nums[i - 1]`, because every valid triple beginning with that value has already been enumerated when its first occurrence served as pivot.
2. **Duplicate second and third elements:** after recording a triple `(nums[i], nums[start], nums[end])`, advance `start` across all adjacent equal values and retreat `end` across all adjacent equal values before stepping both pointers inward.
3. **Distinct indices (`i < j < k`):** enforced automatically by initializing `start = i + 1`, `end = n - 1`, and terminating when `start >= end`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Sorting groups equal values contiguously and makes pairwise sums monotonic. Fixing one pivot reduces 3Sum to an O(n) converging two-pointer scan per pivot, achieving O(n^2) time while eliminating duplicate triples via adjacent-element comparisons.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Pivot deduplication must compare <code>nums[i] == nums[i - 1]</code> (with <code>i &gt; 0</code>), rather than <code>nums[i] == nums[i + 1]</code>. Comparing forward would skip the first occurrence of a repeated value and miss valid triples that reuse the same value twice, such as <code>[-1, -1, 2]</code> or <code>[0, 0, 0]</code>. Inside the match branch, the duplicate-skipping <code>while</code> loops must retain the <code>start &lt; end</code> guard to prevent out-of-bounds access when all remaining suffix elements are identical.

</div>

The repository implementation stores results in a `Set<List<Int>>` as an additional safeguard; with the skip conditions in place, that set is redundant, though harmless.

### State Progression

Tracing `nums = [-1, 0, 1, 2, -1, -4]` after sorting to `[-4, -1, -1, 0, 1, 2]` shows how monotonic pruning and duplicate skipping interact:

| Pivot `i` (`nums[i]`) | `start` (`val`) | `end` (`val`) | `sum` | Action | Recorded Triples |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `0` (`-4`) | `1` (`-1`) | `5` (`2`) | `-3` | `sum < 0`, `start -> 2` | `[]` |
| `0` (`-4`) | `2` (`-1`) | `5` (`2`) | `-3` | `sum < 0`, `start -> 3` | `[]` |
| `0` (`-4`) | `3` (`0`) | `5` (`2`) | `-2` | `sum < 0`, `start -> 4` | `[]` |
| `0` (`-4`) | `4` (`1`) | `5` (`2`) | `-1` | `sum < 0`, `start -> 5` (exit) | `[]` |
| `1` (`-1`) | `2` (`-1`) | `5` (`2`) | `0` | Match; advance both (`start -> 3`, `end -> 4`) | `[[-1, -1, 2]]` |
| `1` (`-1`) | `3` (`0`) | `4` (`1`) | `0` | Match; advance both (`start -> 4`, `end -> 3`, exit) | `[[-1, -1, 2], [-1, 0, 1]]` |
| `2` (`-1`) | skipped | skipped | skipped | `nums[2] == nums[1]`, skip duplicate pivot | `[[-1, -1, 2], [-1, 0, 1]]` |
| `3` (`0`) | `4` (`1`) | `5` (`2`) | `3` | `sum > 0`, `end -> 4` (exit) | `[[-1, -1, 2], [-1, 0, 1]]` |

Pivots `i = 4` and `i = 5` have fewer than two suffix elements remaining, so the search terminates with `[[-1, -1, 2], [-1, 0, 1]]`.

## Approach 1: Exhaustive Enumeration

A triple nested loop over all $\binom{n}{3}$ index triples with set-based deduplication requires $O(n^3)$ time. For $n = 3000$, this reaches roughly $2.7 \times 10^{10}$ operations, which exceeds typical time limits.

## Approach 2: Sort and Two Pointers (Optimal)

```kotlin
/**
 * @param nums the input array (may contain duplicates)
 * @return     all distinct triples summing to zero
 */
fun threeSum(nums: IntArray): List<List<Int>> {
    val result = mutableSetOf<List<Int>>()   // set = safety net for duplicates
    nums.sort()

    for (i in nums.indices) {
        // Skip duplicate pivots: same first value -> same triples.
        if (i > 0 && nums[i] == nums[i - 1]) continue

        var start = i + 1
        var end = nums.lastIndex

        while (start < end) {
            val sum = nums[start] + nums[end] + nums[i]
            when {
                sum == 0 -> {
                    result.add(listOf(nums[i], nums[start], nums[end]))

                    // Skip duplicate second/third values.
                    while (start < end && nums[start] == nums[start + 1]) start++
                    while (start < end && nums[end] == nums[end - 1]) end--

                    start++
                    end--
                }
                sum > 0 -> end--       // need a smaller sum
                else    -> start++     // need a bigger sum
            }
        }
    }
    return result.toList()
}
```

```java
import java.util.*;

public class ThreeSum {
    /**
     * @param nums the input array (may contain duplicates)
     * @return     all distinct triples summing to zero
     */
    public List<List<Integer>> threeSum(int[] nums) {
        Arrays.sort(nums);
        List<List<Integer>> result = new ArrayList<>();

        for (int i = 0; i < nums.length; i++) {
            if (i > 0 && nums[i] == nums[i - 1]) continue;   // skip duplicate pivots
            int start = i + 1, end = nums.length - 1;

            while (start < end) {
                int sum = nums[i] + nums[start] + nums[end];
                if (sum == 0) {
                    result.add(Arrays.asList(nums[i], nums[start], nums[end]));

                    while (start < end && nums[start] == nums[start + 1]) start++;
                    while (start < end && nums[end] == nums[end - 1]) end--;
                    start++;
                    end--;
                } else if (sum > 0) {
                    end--;
                } else {
                    start++;
                }
            }
        }

        return result;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class ThreeSum {
public:
    /**
     * @param nums the input array (may contain duplicates)
     * @return     all distinct triples summing to zero
     */
    std::vector<std::vector<int>> threeSum(std::vector<int>& nums) {
        std::sort(nums.begin(), nums.end());
        std::vector<std::vector<int>> result;

        for (int i = 0; i < (int)nums.size(); i++) {
            if (i > 0 && nums[i] == nums[i - 1]) continue;   // skip duplicate pivots
            int start = i + 1, end = (int)nums.size() - 1;

            while (start < end) {
                int sum = nums[i] + nums[start] + nums[end];
                if (sum == 0) {
                    result.push_back({nums[i], nums[start], nums[end]});

                    while (start < end && nums[start] == nums[start + 1]) start++;
                    while (start < end && nums[end] == nums[end - 1]) end--;
                    start++;
                    end--;
                } else if (sum > 0) {
                    end--;
                } else {
                    start++;
                }
            }
        }

        return result;
    }
};
```

```python
def three_sum(nums: list[int]) -> list[list[int]]:
    """
    @param nums: the input array (may contain duplicates)
    @return:     all distinct triples summing to zero
    """
    nums.sort()
    result: list[list[int]] = []

    for i in range(len(nums)):
        if i > 0 and nums[i] == nums[i - 1]:
            continue                              # skip duplicate pivots
        start, end = i + 1, len(nums) - 1

        while start < end:
            s = nums[i] + nums[start] + nums[end]
            if s == 0:
                result.append([nums[i], nums[start], nums[end]])

                while start < end and nums[start] == nums[start + 1]:
                    start += 1                    # skip duplicate second values
                while start < end and nums[end] == nums[end - 1]:
                    end -= 1                      # skip duplicate third values
                start += 1
                end -= 1
            elif s > 0:
                end -= 1                          # need a smaller sum
            else:
                start += 1                        # need a bigger sum

    return result
```

```rust
use std::cmp::Ordering;

impl Solution {
    /// @param nums the input array (may contain duplicates)
    /// @return     all distinct triples summing to zero
    pub fn three_sum(mut nums: Vec<i32>) -> Vec<Vec<i32>> {
        nums.sort_unstable();
        let mut result = Vec::new();

        for i in 0..nums.len() {
            if i > 0 && nums[i] == nums[i - 1] {
                continue;
            }
            let (mut start, mut end) = (i + 1, nums.len() - 1);

            while start < end {
                match (nums[i] + nums[start] + nums[end]).cmp(&0) {
                    Ordering::Equal => {
                        result.push(vec![nums[i], nums[start], nums[end]]);

                        while start < end && nums[start] == nums[start + 1] { start += 1; }
                        while start < end && nums[end] == nums[end - 1] { end -= 1; }
                        start += 1;
                        end -= 1;
                    }
                    Ordering::Greater => end -= 1,
                    Ordering::Less => start += 1,
                }
            }
        }

        result
    }
}
```

## Dry Run

**Input:** `nums = [-1, 0, 1, 2, -1, -4]`. After sorting: `[-4, -1, -1, 0, 1, 2]`.

```
pivot i=0 (nums[0] = -4):  target = 4
  start=1 end=5: -4 + -1 + 2 = -3 < 0 -> start=2
  start=2 end=5: -4 + -1 + 2 = -3 < 0 -> start=3
  start=3 end=5: -4 + 0 + 2 = -2 < 0  -> start=4
  start=4 end=5: -4 + 1 + 2 = -1 < 0  -> start=5  (start == end, exit)
pivot i=1 (nums[1] = -1):  target = 1
  start=2 end=5: -1 + -1 + 2 = 0 == 0 -> record [-1, -1, 2]
      skip: nums[2](-1) == nums[3](0)? NO; nums[5](2) == nums[4](1)? NO
      start=3 end=4
  start=3 end=4: -1 + 0 + 1 = 0 == 0  -> record [-1, 0, 1] ✓
      skip: nums[3](0) == nums[4](1)? NO; nums[4](1) == nums[3](0)? NO
      start=4 end=3 -> exit inner
pivot i=2 (nums[2] = -1):  duplicate of nums[1] -> continue (skip)
pivot i=3 (nums[3] = 0):   target = 0
  start=4 end=5: 0 + 1 + 2 = 3 > 0 -> end=4  (exit)
pivot i=4 (nums[4] = 1):   target = -1
  start=5: only one element, exit
pivot i=5: no suffix remains
Result: [[-1, -1, 2], [-1, 0, 1]] ✓
```

Pivot `i = 1` locates both valid triples: `[-1, -1, 2]` and `[-1, 0, 1]`. Skipping `i = 2` (the second `-1`) prevents `[-1, 0, 1]` from being recorded a second time.

**Edge case:** `nums = [0, 0, 0]`. Pivot `i = 0` records `[0, 0, 0]`, advances past equal elements, and exits. Pivots `i = 1` and `i = 2` are skipped as duplicates, yielding `[[0, 0, 0]]`.

## Complexity

**Time.** Sorting takes $O(n \log n)$ and each pivot runs an $O(n)$ two-pointer scan across an input of length $n$:

$$
T(n) = O(n \log n) + O(n^2) = O(n^2)
$$

Each pivot moves `start` and `end` across the suffix in at most $n - 1$ steps, so the quadratic sweep dominates the initial sort.

**Space.** $O(1)$ auxiliary space (excluding the output list), or $O(n)$ when using a hash set for deduplication.

## Variants and Follow-Ups

- **3Sum Closest** ([`src/main/kotlin/array/twopointer/ThreeSumClosest.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/ThreeSumClosest.kt)): identical two-pointer sweep, tracking the closest sum instead of exact zeros; deduplication is unnecessary.
- **4Sum** ([`src/main/kotlin/array/twopointer/4Sum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/4Sum.kt)): nests two outer pivot loops around the same two-pointer scan ($O(n^3)$), applying the same duplicate-skipping rule to both pivots.
- **Two Sum II** ([3.1](two-sum-ii.md)): the inner converging two-pointer routine used at each pivot.
- **Interview follow-up:** "Why check `nums[i] == nums[i - 1]` rather than `nums[i] == nums[i + 1]`?" Comparing against the previous element skips a value only *after* its first occurrence has been processed; comparing against the next element would discard the first occurrence before any triple containing it is checked, missing valid triples such as `[-1, -1, 2]`.
- **Interview follow-up:** "How does the algorithm change for an arbitrary target $k$ instead of $0$?" The structure is unchanged: compare `sum` against $k$ (equivalently, search for `k - nums[i]` in the inner two-pointer phase).
