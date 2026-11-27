# 10.1 Two Sum

> **Source:** The sorted two-pointer variant appears in [`src/main/kotlin/array/twopointer/TwoSum_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/TwoSum_II.kt) (covered in [3.1](../ch03-arrays/two-sum-ii.md)); this page addresses the unsorted hash-map version.
> **Pattern:** complement lookup · **Core page**

## The Problem

Given an array of integers `nums` and an integer `target`, return the **indices** of the two elements that sum to `target`. Exactly one solution exists, and the same element may not be used twice.

- Constraints: $2 \le n \le 10^4$; $-10^9 \le \text{nums}[i], \text{target} \le 10^9$.

## Examples

```
Example 1
Input:  nums = [2, 7, 11, 15], target = 9
Output: [0, 1]
Explanation:
  nums[0] + nums[1] = 2 + 7 = 9, so the unique pair of indices is [0, 1].

Example 2
Input:  nums = [3, 2, 4], target = 6
Output: [1, 2]
Explanation:
  nums[1] + nums[2] = 2 + 4 = 6. Index 0 (value 3) cannot be paired with
  itself ([0, 0] is invalid), so the unique valid pair is [1, 2].

Example 3
Input:  nums = [3, 3], target = 6
Output: [0, 1]
Explanation:
  The two elements occupy distinct indices 0 and 1, and nums[0] + nums[1] = 3 + 3 = 6.
```

<figure>
<img src="../figures/ch10_two_sum.svg" alt="Two Sum diagram"/>
</figure>

## Intuition: One-Pass Complement Lookup

Consider `nums = [3, 2, 4]` with `target = 6`. Scanning left to right while recording visited values in a hash map `seen`: at index `0` (`3`), the required partner `6 - 3 = 3` is not yet in `seen`, so `3 -> 0` is stored (preventing index `0` from pairing with itself). At index `1` (`2`), partner `6 - 2 = 4` is absent, so `2 -> 1` is stored. At index `2` (`4`), partner `6 - 4 = 2` is already present in `seen` at index `1`, immediately returning `[1, 2]` in one pass.

Testing every unordered pair of indices $(j, i)$ with $j < i$ performs $\Theta(n^2)$ comparisons across an array of length $n$. Sorting the array to apply a two-pointer scan lowers the runtime to $O(n \log n)$, yet reorders elements and discards their original positions unless auxiliary `(value, originalIndex)` tuples are allocated, still falling short of linear time.

Formalizing the single-pass scan turns pair search into complement lookup. Every valid solution consists of an earlier index $j$ and a later index $i$ with $0 \le j < i < n$ satisfying $\text{nums}[j] + \text{nums}[i] = \text{target}$, or equivalently:

$$\text{nums}[j] = \text{target} - \text{nums}[i]$$

In the algorithm, this rearrangement means that upon reaching index $i$ with current value $x = \text{nums}[i]$, every earlier element at indices $0 \dots i - 1$ is already stored in `seen` (`value -> index`), so a single $O(1)$ expected-time lookup for `target - x` locates the unique partner index $j$ without scanning backward:

- If `target - x` is present in `seen`, return `(seen[target - x], i)`.
- Otherwise, record `x -> i` in `seen` and advance to the next index.

<div class="callout keyidea">
<span class="label">Key idea</span>

Each valid pair has an earlier index $j$ and a later index $i$ ($j < i$). By storing every element from $0 \dots i - 1$ in `seen` (`value -> index`), the scan discovers the unique partner `nums[j] = target - nums[i]` in $O(1)$ expected time upon reaching $i$, eliminating both nested loops and sorting.

</div>

<div class="callout warn">
<span class="label">Self-pairing prevention</span>

Querying `seen` for `target - nums[i]` must precede inserting `nums[i] -> i`. Inserting first allows any element satisfying $2 \cdot \text{nums}[i] = \text{target}$ (such as `nums[0] = 3` when `target = 6`) to match itself and return the invalid pair `[i, i]`.

</div>

Tracing `nums = [3, 2, 4]` with `target = 6` demonstrates how lookup-before-insert avoids `[0, 0]` and locates `[1, 2]`:

| Index $i$ | `nums[i]` | `complement = target - nums[i]` | `complement` in `seen`? | Action / `seen` (after step) |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `3` | `3` | No | Insert `3 -> 0`; `seen = {3: 0}` |
| `1` | `2` | `4` | No | Insert `2 -> 1`; `seen = {3: 0, 2: 1}` |
| `2` | `4` | `2` | Yes (`j = 1`) | Return `[1, 2]` |

**Why checking previously visited elements suffices.** Every valid pair consists of an earlier index $j$ and a later index $i$ ($j < i$). When the scan reaches index $i$, `nums[j]` has already been inserted into the map, so every valid pair is detected upon visiting its second element without looking ahead.

**Why a hash map is preferred over sorting and two pointers.** Sorting permutes the array and discards the original indices required in the output. The two-pointer approach in [3.1](../ch03-arrays/two-sum-ii.md) applies when the input is already sorted. For unsorted input where original indices must be returned, the hash map preserves positions in $O(n)$ time.

## Approach 1: Nested Loops ($O(n^2)$)

Inspect every pair $(i, j)$ with $i < j$ and test whether `nums[i] + nums[j] == target`. This method uses $O(1)$ auxiliary space, but requires $O(n^2)$ time.

## Approach 2: One-Pass Complement Lookup (Optimal)

```kotlin
/**
 * @param nums   array of integers (exactly one solution exists)
 * @param target desired sum
 * @return       indices of the two elements summing to target
 */
fun twoSum(nums: IntArray, target: Int): IntArray {
    val seen = mutableMapOf<Int, Int>()          // value -> index (already visited)

    for (i in nums.indices) {
        val complement = target - nums[i]
        seen[complement]?.let { return intArrayOf(it, i) }   // partner was seen earlier
        seen[nums[i]] = i
    }
    return intArrayOf()                          // unreachable: solution guaranteed
}
```

```java
import java.util.*;

public class TwoSum {
    /**
     * @param nums   array of integers (exactly one solution exists)
     * @param target desired sum
     * @return       indices of the two elements summing to target
     */
    public int[] twoSum(int[] nums, int target) {
        Map<Integer, Integer> seen = new HashMap<>();   // value -> index

        for (int i = 0; i < nums.length; i++) {
            int complement = target - nums[i];
            if (seen.containsKey(complement)) {
                return new int[]{seen.get(complement), i};
            }
            seen.put(nums[i], i);
        }

        return new int[0];
    }
}
```

```cpp
#include <unordered_map>
#include <vector>

class TwoSum {
public:
    /**
     * @param nums   array of integers (exactly one solution exists)
     * @param target desired sum
     * @return       indices of the two elements summing to target
     */
    std::vector<int> twoSum(std::vector<int>& nums, int target) {
        std::unordered_map<int, int> seen;               // value -> index

        for (int i = 0; i < (int)nums.size(); i++) {
            int complement = target - nums[i];
            if (seen.count(complement)) {
                return {seen[complement], i};
            }
            seen[nums[i]] = i;
        }

        return {};
    }
};
```

```python
def two_sum(nums: list[int], target: int) -> list[int]:
    """
    @param nums:   array of integers (exactly one solution exists)
    @param target: desired sum
    @return:       indices of the two elements summing to target
    """
    seen = {}                                  # value -> index (already visited)

    for i, num in enumerate(nums):
        complement = target - num
        if complement in seen:
            return [seen[complement], i]
        seen[num] = i

    return []
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param nums   array of integers (exactly one solution exists)
    /// @param target desired sum
    /// @return       indices of the two elements summing to target
    pub fn two_sum(nums: Vec<i32>, target: i32) -> Vec<i32> {
        let mut seen = HashMap::with_capacity(nums.len());   // value -> index

        for (i, &num) in nums.iter().enumerate() {
            let complement = target - num;
            if let Some(&j) = seen.get(&complement) {
                return vec![j as i32, i as i32];
            }
            seen.insert(num, i);
        }
        vec![]
    }
}
```

## Dry Run

**Input:** `nums = [3,2,4]`, `target = 6`.

```
seen = {}
i=0 (3): complement = 6-3 = 3. 3 in seen? no.  store 3 -> 0.  seen={3:0}
i=1 (2): complement = 4.       4 in seen? no.  store 2 -> 1.  seen={3:0, 2:1}
i=2 (4): complement = 2.       2 in seen? YES at index 1 -> return [1,2] ✓
```

Checking `seen` *before* inserting `nums[i]` prevents an element from pairing with itself: at `i = 0`, `3 + 3 = 6`, but index `0` is not yet in `seen`, which rules out the invalid pair `[0, 0]`.

## Complexity

**Time.** One pass with $O(1)$ expected hash-map operations per element:

$$
T(n) = O(n)
$$

**Space.** At most one entry per distinct element:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Two Sum II (Sorted)** ([3.1](../ch03-arrays/two-sum-ii.md), `array/twopointer/TwoSum_II.kt`): sorted input allows two pointers in $O(1)$ auxiliary space. Selecting between two pointers and a hash map depends directly on whether the input is sorted.
- **Three Sum** ([3.2](../ch03-arrays/three-sum.md)): sorts the array and applies two pointers to find the inner pair, simplifying duplicate elimination for $k$-sum generalizations.
- **Contains Duplicate II** ([10.2](contains-duplicate-ii.md)): uses the same `value -> index` map to test index distance rather than target sum.
- **Interview follow-up:** "Why avoid sorting and binary search?" Sorting reorders elements and requires extra bookkeeping to recover original indices, while still taking $O(n \log n)$ time. The hash map preserves original indices directly and achieves $O(n)$ expected time.
