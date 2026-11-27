# 10.3 Longest Consecutive Sequence

> **Source:** [`src/main/kotlin/array/hashtable/LongestConsecutiveSequence.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/LongestConsecutiveSequence.kt)
> **Pattern:** set + run-start detection · **Core page**

## The Problem

Given an unsorted array of integers `nums`, return the length of the longest sequence of **consecutive integers** that can be formed from elements of the array (for example, `[100, 4, 200, 1, 3, 2]` contains the consecutive run `1, 2, 3, 4` of length $4$). The algorithm must execute in **$O(n)$** expected time. Input sizes satisfy $0 \le n \le 10^5$ with element values in $[-10^9, 10^9]$.

## Examples

```
Example 1
Input:  nums = [100, 4, 200, 1, 3, 2]
Output: 4
Explanation:
  The distinct values partition into three maximal consecutive runs:
  [1, 2, 3, 4] (length 4), [100] (length 1), and [200] (length 1).
  The longest consecutive sequence has length 4.

Example 2
Input:  nums = [0, 3, 7, 2, 5, 8, 4, 6, 0, 1]
Output: 9
Explanation:
  Ignoring the duplicate 0, the distinct elements are {0, 1, 2, 3, 4, 5, 6, 7, 8},
  which form a single consecutive run from 0 through 8 of length 9.
```

<figure>
<img src="../figures/ch10_longest_consecutive_sequence.svg" alt="Longest Consecutive Sequence diagram"/>
</figure>

## Intuition: Extending Runs Exclusively from Sequence Starts

Consider `nums = [100, 4, 200, 1, 3, 2]` stored in a hash set `{100, 4, 200, 1, 3, 2}`. When the scan inspects `4`, `3`, or `2`, its immediate predecessor (`3`, `2`, or `1`) is already in the set, so none of those values can begin a maximal consecutive run and all three are skipped in $O(1)$ time. Only `100`, `200`, and `1` lack a predecessor in the set; launching a forward walk from `1` counts `1 -> 2 -> 3 -> 4` once and records length `4`.

The $O(n)$ time bound on an input of length $n$ rules out both standard baselines. Comparison-based sorting places consecutive values adjacent to one another in $O(n \log n)$ time, violating the linear-time specification. Conversely, inserting all elements into a hash set and walking forward (`x + 1, x + 2, ...`) from every element `x` degrades to $O(n^2)$ time: on a single contiguous run $[1, n]$, starting from each value $k \in \{1, \dots, n\}$ performs $n - k + 1$ membership probes, summing to $\sum_{k=1}^{n} (n - k + 1) = n(n + 1)/2$ total probes.

Achieving linear time relies on a structural partition invariant. Let $S$ denote the deduplicated set of input values, and let $S$ partition uniquely into $k$ disjoint maximal consecutive intervals $[a_1, b_1], [a_2, b_2], \dots, [a_k, b_k]$, where $a_i$ and $b_i$ are the smallest and largest integers in the $i$-th run. Because these runs are pairwise disjoint, their lengths sum to the size of $S$:

$$
\sum_{i=1}^{k} (b_i - a_i + 1) = |S| \le n.
$$

In the algorithm, this partition identity means that gating the inner `while` loop on `x - 1 not in set` fires forward extension exclusively at each interval's unique left endpoint $a_i$. An element $x \in S$ satisfies $x = a_i$ if and only if its predecessor $x - 1$ is absent from $S$, so interior elements terminate after one $O(1)$ predecessor check and every value in $S$ undergoes at most one successor step inside the inner loop, bounding total hash probes across all distinct elements by $2|S| \le 2n$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Run-start gating (`x - 1 not in set`) partitions the hash set into disjoint maximal consecutive intervals and launches forward extension exclusively from each interval's unique left endpoint. Because the intervals are disjoint, the aggregate work of the inner `while` loop across all iterations is bounded by $|S| \le n$, yielding $O(n)$ expected total time.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Iterating the outer loop over the raw array `nums` rather than the deduplicated `set` causes repeated copies of a run start $a_i$ to re-traverse the entire interval $[a_i, b_i]$, degrading worst-case runtime to $O(n^2)$ on inputs such as `[1, 1, ..., 1, 2, 3, ..., k]`. Iterating over the deduplicated `set` eliminates this pathology. In addition, subtracting `1` from `Int.MIN_VALUE` wraps in 32-bit signed arithmetic; under the constraint $[-10^9, 10^9]$, both `x - 1` and `x + length` remain safely within signed 32-bit range.

</div>

Tracing `nums = [100, 4, 200, 1, 3, 2]` with `set = {100, 4, 200, 1, 3, 2}` shows how predecessor gating skips all interior nodes (`4`, `3`, `2`) and measures the full run once from `1`:

| Outer `num` | `num - 1 in set` | Classification | Forward Extension (`while`) | `currentLength` | `maxLength` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `100` | `false` (`99` absent) | Run start | `101` absent | `1` | `1` |
| `4` | `true` (`3` present) | Interior (skip) | *(not entered)* | `-` | `1` |
| `200` | `false` (`199` absent) | Run start | `201` absent | `1` | `1` |
| `1` | `false` (`0` absent) | Run start | `2 -> 3 -> 4` (`5` absent) | `4` | `4` |
| `3` | `true` (`2` present) | Interior (skip) | *(not entered)* | `-` | `4` |
| `2` | `true` (`1` present) | Interior (skip) | *(not entered)* | `-` | `4` |

<figure>
<img src="../figures/ch10_longest_consecutive_sequence_trace.svg" alt="Longest Consecutive Sequence: Start-Node Filtering and O(n) Chains"/>
</figure>

This aggregate bound follows the same amortization principle as a monotonic stack: every element transitions from unvisited to consumed by its unique maximal run at most once. Note that iterating over the deduplicated `set` rather than the original `nums` array guarantees that even duplicate copies of a left endpoint $a_i$ do not re-walk the same run; when iterating over `nums` directly (as in the repository's Kotlin implementation), distinct inputs visit every element at most twice overall.

## Approach 1: Sorting and Linear Scanning ($O(n \log n)$)

Sorting the array places consecutive values in adjacent positions (modulo duplicates), after which a single linear scan tracks the current run length and resets whenever a gap exceeding $1$ appears. Although straightforward to implement, comparison sorting requires $\Omega(n \log n)$ time and therefore violates the linear-time specification.

## Approach 2: Hash Set with Run-Start Detection (Optimal)

```kotlin
class LongestConsecutiveSequence {
    /**
     * @param nums unsorted integer array
     * @return     length of the longest run of consecutive integers
     */
    fun longestConsecutive(nums: IntArray): Int {
        val set = nums.toSet()
        var maxLength = 0

        for (num in nums) {
            // Check if num - 1 is NOT in the set.
            // This condition ensures that num is the start of a consecutive sequence.
            if (num - 1 in set) continue

            var currentNum = num
            var currentLength = 1
            while (currentNum + 1 in set) {      // extend the run forward
                currentNum = currentNum + 1
                currentLength++
            }
            maxLength = maxOf(maxLength, currentLength)
        }
        return maxLength
    }
}
```

```java
import java.util.*;

public class LongestConsecutiveSequence {
    /**
     * @param nums unsorted integer array
     * @return     length of the longest run of consecutive integers
     */
    public int longestConsecutive(int[] nums) {
        Set<Integer> set = new HashSet<>();

        for (int x : nums) set.add(x);

        int maxLength = 0;

        for (int x : nums) {
            if (set.contains(x - 1)) continue;   // x is mid-run: skip, its start will count it

            int length = 1;

            while (set.contains(x + length)) length++;   // extend the run forward
            maxLength = Math.max(maxLength, length);
        }

        return maxLength;
    }
}
```

```cpp
#include <unordered_set>
#include <vector>

class LongestConsecutiveSequence {
public:
    /**
     * @param nums unsorted integer array
     * @return     length of the longest run of consecutive integers
     */
    int longestConsecutive(std::vector<int>& nums) {
        std::unordered_set<int> set(nums.begin(), nums.end());

        int maxLength = 0;

        for (int x : nums) {
            if (set.count(x - 1)) continue;      // x is mid-run: skip

            int length = 1;

            while (set.count(x + length)) length++;    // extend the run forward
            maxLength = std::max(maxLength, length);
        }

        return maxLength;
    }
};
```

```python
def longest_consecutive(nums: list[int]) -> int:
    """
    @param nums: unsorted integer array
    @return:     length of the longest run of consecutive integers
    """
    s = set(nums)
    max_length = 0

    for x in nums:
        if x - 1 in s:                  # x is mid-run: skip, its start will count it
            continue

        length = 1

        while x + length in s:          # extend the run forward
            length += 1
        max_length = max(max_length, length)

    return max_length
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param nums unsorted integer array
    /// @return     length of the longest run of consecutive integers
    pub fn longest_consecutive(nums: Vec<i32>) -> i32 {
        let set: HashSet<i32> = nums.iter().map(|&x| x).collect();
        let mut max_length = 0;

        for &x in &nums {
            if set.contains(&(x - 1)) { continue; }   // x is mid-run: skip

            let mut length = 1;

            while set.contains(&(x + length)) {       // extend the run forward
                length += 1;
            }
            max_length = max_length.max(length);
        }

        max_length
    }
}
```

## Dry run

**Input:** `nums = [100,4,200,1,3,2]`.

```
set = {100, 4, 200, 1, 3, 2}

x=100:  99 in set? no -> start: 101? no.  length 1.   max=1
x=4:    3 in set? YES -> skip (4 is mid-run)
x=200:  199 in set? no -> start: 201? no. length 1.   max=1
x=1:    0 in set? no -> start: 2? yes, 3? yes, 4? yes, 5? no.  length 4.  max=4
x=3:    2 in set? yes -> skip
x=2:    1 in set? yes -> skip

Output: 4 ✓
```

Counting the membership probes illustrates the linear amortization: the four-element run `1, 2, 3, 4` is traversed once starting from `1`, while `2`, `3`, and `4` each terminate after a single predecessor lookup. Every other element (`100`, `200`) initiates a length-1 run and fails its first successor check. Despite the nested `while` loop, the aggregate number of hash probes across all distinct elements is bounded by $2n$, driven entirely by the `x - 1 in set` run-start gate.

## Complexity

**Time Complexity.** Building the hash set takes $O(n)$ expected time. Across all distinct elements, each value undergoes one predecessor check and at most one forward-extension visit from its run's minimal element (iterating over the deduplicated set guarantees $O(n)$ even with heavy duplicates):

$$
T(n) = O(n)
$$

**Space Complexity.** Storing the unique input values in the hash set requires linear auxiliary memory:

$$
S(n) = O(n)
$$

## Variants & Follow-Ups

**First Missing Positive ([`src/main/kotlin/array/hashtable/FindMissingPositive.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/FindMissingPositive.kt)).** Finding the smallest absent positive integer is a specialized consecutive-run problem anchored at $1$. Placing elements into a hash set and scanning upward from $1$ solves it in $O(n)$ time and $O(n)$ space, while cyclic index-swapping achieves $O(1)$ auxiliary space by using the input array itself as a direct-addressed table for values in $[1, n]$.

**Longest Consecutive Sequence via Union-Find.** An alternative formulation maintains a disjoint-set forest with component sizes, performing `union(x, x + 1)` whenever both `x` and `x + 1` appear in the input. With path compression and union by size, this approach runs in $O(n \cdot \alpha(n))$ time and supports dynamic online insertions where numbers arrive in a stream rather than as a static batch.

**Why the Nested Loop Is $O(n)$ Rather Than $O(n^2)$.** In technical interviews, candidates are frequently asked to justify why the inner `while` loop does not induce quadratic behavior. Because the guard `x - 1 in set` restricts forward extension exclusively to minimal elements of disjoint maximal runs, the sum of iteration counts of the inner loop across all outer iterations equals the sum of the lengths of all disjoint runs, which is at most $n$. Iterating over the deduplicated set ensures that repeated occurrences of a run start cannot inflate this bound.
