# 2.19 Longest Increasing Subsequence

> **Source:** [`src/main/kotlin/array/dp/LongestIncreasingSubsequence.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/LongestIncreasingSubsequence.kt) and [`src/main/kotlin/tree/bst/LongestIncreasingSubsequence.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/LongestIncreasingSubsequence.kt)
> **Pattern:** `dp[i]` = best ending at `i` · **Core page**

## The Problem

Given an integer array `nums`, return the length of the **longest strictly increasing subsequence**. Elements of a subsequence preserve their relative order in `nums` but need not be contiguous.

- Constraints: $1 \le n \le 2500$; values fit in 32-bit signed integers.

## Examples

```
Example 1
Input:  nums = [10, 9, 2, 5, 3, 7, 101, 18]
Output: 4
Explanation:
  One longest strictly increasing subsequence is [2, 3, 7, 101] (indices 2, 4, 5, 6),
  satisfying 2 < 3 < 7 < 101 with length 4. No strictly increasing subsequence
  of length 5 exists.

Example 2
Input:  nums = [0, 1, 0, 3, 2, 3]
Output: 4
Explanation:
  Selecting indices 0, 1, 4, 5 yields [0, 1, 2, 3] of length 4. Equal values
  cannot both be included because the ordering must be strictly increasing.
```

<figure>
<img src="../figures/ch02_longest_increasing_subsequence.svg" alt="Longest Increasing Subsequence diagram"/>
</figure>

## Intuition: Optimal Subsequence Ending at Index `i`

Walk left to right across the first example, `nums = [10, 9, 2, 5, 3, 7, 101, 18]`. The elements `10`, `9`, and `2` have no smaller values to their left, so each can only form a length-1 subsequence by itself. When `5` arrives, it can append to `2` to form `[2, 5]` (length `2`); when `3` arrives, it also appends to `2` to form `[2, 3]` (length `2`). When `7` arrives, it does not need to inspect every earlier subsequence in full: it only needs the best length ending at any smaller earlier element (`2`, `5`, or `3`), extending `[2, 5]` or `[2, 3]` to length `3`, after which `101` or `18` extends that chain to length `4`.

For an array of length $n$, an exhaustive search over all $2^n$ subsequences of `nums` verifies strict monotonicity in $O(n)$ time per candidate, resulting in $O(n \cdot 2^n)$ total time. Even for moderate inputs ($n = 2500$), this exponential search space is intractable. Local greedy heuristics also fail because an element that extends a subsequence immediately may foreclose longer chains later in the array. For example, on `nums = [1, 10, 2, 3, 4]`, greedily appending `10` after `1` yields `[1, 10]` (length 2) and blocks the subsequent elements `2, 3, 4`, whereas skipping `10` yields `[1, 2, 3, 4]` (length 4).

Unlike the contiguous subarray problem in [2.18](maximum-subarray.md), which inspects only the immediately preceding index, a strictly increasing subsequence may skip arbitrary intermediate elements. To capture optimal substructure without tracking entire subsequences, anchor each subproblem at its terminating index. Let $i$ ($0 \le i < n$) be the current terminal index, let $j$ ($0 \le j < i$) range over all earlier predecessor indices satisfying $\text{nums}[j] < \text{nums}[i]$, and define `dp[i]` as the length of the longest strictly increasing subsequence that **ends at index `i`**. Because `nums[i]` may append to any earlier subsequence whose terminal value is strictly smaller than `nums[i]`, the recurrence maximizes over all valid predecessors $j < i$:

$$
dp[i] = 1 + \max_{j < i,\; nums[j] < nums[i]} dp[j]
$$

In the algorithm, computing table cell `dp[i]` scans all finalized prefix entries `dp[0..i-1]`, filters for indices `j` where `nums[j] < nums[i]`, and updates `dp[i]` to one plus the largest qualifying predecessor length. If no index $j < i$ satisfies `nums[j] < nums[i]`, the maximum over the empty set is taken as 0, leaving `dp[i] = 1`. Initializing every entry of `dp` to 1 captures this base case directly, since each element by itself forms a valid increasing subsequence of length 1. Because the globally longest increasing subsequence may terminate at any index rather than necessarily at `n - 1`, the final answer is $\max_{0 \le i < n} dp[i]$ (with `maxOrNull() ?: 1` handling the single-element case after the empty-array guard).

| Step `i` | `nums[i]` | Valid Predecessors `j` (`nums[j] < nums[i]`) | Best `dp[j] + 1` | `dp[i]` | Running `max(dp)` |
| :---: | :---: | :--- | :---: | :---: | :---: |
| 0 | 10 | none | 1 | 1 | 1 |
| 1 | 9 | none | 1 | 1 | 1 |
| 2 | 2 | none | 1 | 1 | 1 |
| 3 | 5 | `j=2` (`2`) | `dp[2]+1 = 2` | 2 | 2 |
| 4 | 3 | `j=2` (`2`) | `dp[2]+1 = 2` | 2 | 2 |
| 5 | 7 | `j=2` (`2`), `j=3` (`5`), `j=4` (`3`) | `dp[3]+1 = 3` | 3 | 3 |
| 6 | 101 | `j=0..5` | `dp[5]+1 = 4` | 4 | 4 |
| 7 | 18 | `j=0..5` | `dp[5]+1 = 4` | 4 | 4 |

<div class="callout keyidea">
<span class="label">Key idea</span>

Anchoring the state at the terminal index <code>i</code> makes the value <code>nums[i]</code> sufficient to determine whether any earlier subsequence can be extended, collapsing $2^n$ subsets into $n$ states. Inverting the state to index by subsequence length (storing the smallest possible tail value <code>tails[k]</code> for length $k + 1$) preserves monotonicity across <code>tails</code> and replaces the $O(n)$ predecessor scan with an $O(\log n)$ binary search.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Two common pitfalls affect correctness. First, returning <code>dp[n - 1]</code> fails whenever the longest subsequence terminates before the last index (for example, <code>[2, 3, 7, 1]</code> has <code>dp[3] = 1</code> while the answer is <code>3</code>); the result must be <code>max(dp)</code>. Second, the problem requires a <em>strictly</em> increasing subsequence: the quadratic recurrence must test <code>nums[j] &lt; nums[i]</code> rather than <code>&lt;=</code>, and patience sorting must replace the smallest element greater than <em>or equal to</em> <code>num</code> (<code>ceiling</code> / <code>lower_bound</code>) so duplicate values do not extend the active length.

</div>

An $O(n \log n)$ refinement maintains an auxiliary `tails` array in which `tails[k]` stores the smallest possible terminal value of an increasing subsequence of length $k + 1$. Because `tails` remains strictly sorted, each incoming element locates its replacement position via binary search (as formulated in [1.0](../ch01-binary-search/pattern-primer.md)). The repository's `tree/bst/LongestIncreasingSubsequence.kt` implements the same patience-sorting invariant using a balanced binary search tree (`TreeSet`). Presenting the $O(n^2)$ dynamic programming recurrence establishes correctness transparently before upgrading to the $O(n \log n)$ binary-search optimization.

## Approach 1: Reduction to Longest Common Subsequence ($O(n^2)$)

Sorting a deduplicated copy of `nums` and computing its longest common subsequence with the original array produces the length of the longest strictly increasing subsequence. Although asymptotically $O(n^2)$ in time and space, this reduction requires explicit duplicate handling and allocates an $O(n^2)$ table, whereas direct one-dimensional dynamic programming requires only $O(n)$ space.

## Approach 2: Predecessor-Scan Dynamic Programming (Repository Implementation)

```kotlin
class LongestIncreasingSubsequence {
    /**
     * @param nums input array
     * @return     length of the longest strictly increasing subsequence
     */
    fun lengthOfLIS(nums: IntArray): Int {
        if (nums.isEmpty()) return 0

        val dp = IntArray(nums.size) { 1 }     // every element is length-1 by itself

        for (i in 1 until nums.size) {
            for (j in 0 until i) {
                if (nums[i] > nums[j]) {       // can extend the subsequence ending at j
                    dp[i] = maxOf(dp[i], dp[j] + 1)
                }
            }
        }
        return dp.maxOrNull() ?: 1
    }
}
```

```java
public class LongestIncreasingSubsequence {
    /**
     * @param nums input array
     * @return     length of the longest strictly increasing subsequence
     */
    public int lengthOfLIS(int[] nums) {
        int[] dp = new int[nums.length];
        Arrays.fill(dp, 1);                        // every element is length-1 by itself
        int best = 1;

        for (int i = 1; i < nums.length; i++) {
            for (int j = 0; j < i; j++) {
                if (nums[i] > nums[j]) dp[i] = Math.max(dp[i], dp[j] + 1);
            }
            best = Math.max(best, dp[i]);
        }

        return best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class LongestIncreasingSubsequence {
public:
    /**
     * @param nums input array
     * @return     length of the longest strictly increasing subsequence
     */
    int lengthOfLIS(std::vector<int>& nums) {
        std::vector<int> dp(nums.size(), 1);       // every element is length-1 by itself
        int best = 1;

        for (int i = 1; i < (int)nums.size(); i++) {
            for (int j = 0; j < i; j++) {
                if (nums[i] > nums[j]) dp[i] = std::max(dp[i], dp[j] + 1);
            }
            best = std::max(best, dp[i]);
        }

        return best;
    }
};
```

```python
def length_of_lis(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     length of the longest strictly increasing subsequence
    """
    dp = [1] * len(nums)             # every element is length-1 by itself

    for i in range(1, len(nums)):
        for j in range(i):
            if nums[i] > nums[j]:
                dp[i] = max(dp[i], dp[j] + 1)

    return max(dp)
```

```rust
impl Solution {
    /// @param nums input array
    /// @return     length of the longest strictly increasing subsequence
    pub fn length_of_lis(nums: Vec<i32>) -> i32 {
        let mut dp = vec![1; nums.len()];    // every element is length-1 by itself

        for i in 1..nums.len() {
            for j in 0..i {
                if nums[i] > nums[j] {
                    dp[i] = dp[i].max(dp[j] + 1);
                }
            }
        }

        dp.into_iter().max().unwrap()
    }
}
```

## Approach 3: Patience Sorting with a Balanced BST ($O(n \log n)$)

> **Source:** [`src/main/kotlin/tree/bst/LongestIncreasingSubsequence.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/LongestIncreasingSubsequence.kt)

<figure><img src="../figures/ch02_lis_patience_tails.svg" alt="Longest Increasing Subsequence: Patience-Sorting Tails Invariant"/></figure>

Maintaining the set of smallest possible tail values across active subsequence lengths eliminates the inner $O(n)$ predecessor scan. For each incoming value `num`, locating the smallest existing tail greater than or equal to `num` (`ceiling(num)` in a balanced BST, or `lower_bound` in C++ and `range(num..).next()` in Rust) either replaces that tail with a strictly smaller tail of the same subsequence length or, if no ceiling exists, appends `num` to extend the longest active subsequence by one. Because a smaller tail at length $k$ strictly dominates a larger tail at length $k$ for all future extensions, replacing the ceiling preserves the exact maximum achievable length.

| Incoming `num` | `ceiling(num)` | Operation | Active `tails` Set | Size (LIS Length) |
| :---: | :---: | :--- | :--- | :---: |
| 10 | none | insert `10` | `{10}` | 1 |
| 9 | 10 | replace `10` with `9` | `{9}` | 1 |
| 2 | 9 | replace `9` with `2` | `{2}` | 1 |
| 5 | none | insert `5` | `{2, 5}` | 2 |
| 3 | 5 | replace `5` with `3` | `{2, 3}` | 2 |
| 7 | none | insert `7` | `{2, 3, 7}` | 3 |
| 101 | none | insert `101` | `{2, 3, 7, 101}` | 4 |
| 18 | 101 | replace `101` with `18` | `{2, 3, 7, 18}` | 4 |

Although the final set elements may reflect replacements from out-of-order positions (and therefore do not generally constitute a valid subsequence themselves), the cardinality of the set equals the exact length of the longest strictly increasing subsequence. Because every insertion and ceiling query runs in $O(\log n)$ time, total runtime drops from $O(n^2)$ to $O(n \log n)$ with $O(n)$ space.

```kotlin
import java.util.*

// Patience sorting algorithm
class LongestIncreasingSubsequence {
    fun lengthOfLIS(nums: IntArray): Int {
        val tree = TreeSet<Int>()
        nums.forEach { num ->
            // Find the smallest element in the tree which is greater than or equal to num
            tree.ceiling(num)?.also {
                // If such an element is found, it means num can replace it to potentially
                // form a new valid increasing subsequence or extend the current one
                tree.remove(it)
            }
            // Add num to the tree. If num is not replacing any element,
            // it is extending the subsequence with a new larger element.
            tree.add(num)
        }
        // The size of the tree at the end will represent the length of the longest
        // increasing subsequence
        return tree.size
    }
}
```

```java
import java.util.TreeSet;

public class LongestIncreasingSubsequenceTreeSet {
    /**
     * @param nums input array
     * @return     length of the longest strictly increasing subsequence
     */
    public int lengthOfLIS(int[] nums) {
        TreeSet<Integer> tree = new TreeSet<>();

        for (int num : nums) {
            Integer ceil = tree.ceiling(num);
            if (ceil != null) tree.remove(ceil);
            tree.add(num);
        }

        return tree.size();
    }
}
```

```cpp
#include <set>
#include <vector>

class LongestIncreasingSubsequenceTreeSet {
public:
    /**
     * @param nums input array
     * @return     length of the longest strictly increasing subsequence
     */
    int lengthOfLIS(const std::vector<int>& nums) {
        std::set<int> tree;

        for (int num : nums) {
            auto it = tree.lower_bound(num);
            if (it != tree.end()) tree.erase(it);
            tree.insert(num);
        }

        return static_cast<int>(tree.size());
    }
};
```

```python
from bisect import bisect_left

def length_of_lis_patience(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     length of the longest strictly increasing subsequence
    """
    tails: list[int] = []

    for num in nums:
        idx = bisect_left(tails, num)
        if idx == len(tails):
            tails.append(num)
        else:
            tails[idx] = num

    return len(tails)
```

```rust
use std::collections::BTreeSet;

impl Solution {
    /// @param nums input array
    /// @return     length of the longest strictly increasing subsequence
    pub fn length_of_lis_bst(nums: Vec<i32>) -> i32 {
        let mut tree = BTreeSet::new();

        for num in nums {
            if let Some(&ceil) = tree.range(num..).next() {
                tree.remove(&ceil);
            }
            tree.insert(num);
        }
        tree.len() as i32
    }
}
```

## Dry Run

**Input:** `nums = [10, 9, 2, 5, 3, 7, 101, 18]`.

```
dp = [1, 1, 1, 1, 1, 1, 1, 1]

i=1 (9):   j=0: 9 > 10? no  -> dp[1] = 1
i=2 (2):   j=0,1: 2 > 10,9? no -> dp[2] = 1
i=3 (5):   j=2: 5 > 2 -> dp[3] = 2
i=4 (3):   j=2: 3 > 2 -> dp[4] = 2   (j=3: 3 > 5? no)
i=5 (7):   j=2: 7 > 2 -> 2;  j=3: 7 > 5 -> dp[3]+1 = 3;  j=4: 7 > 3 -> dp[4]+1 = 3  => dp[5] = 3
i=6 (101): best extension = dp[5]+1 = 4  => dp[6] = 4
i=7 (18):  j=5: 18 > 7 -> dp[5]+1 = 4    => dp[7] = 4

max(dp) = 4   ([2, 3, 7, 101], [2, 5, 7, 101], or [2, 3, 7, 18])
```

Scanning all preceding indices enables non-contiguous transitions. At `i = 5` (`nums[5] = 7`), the optimal extension comes from `dp[3]` (ending at 5 via `[2, 5]`) or `dp[4]` (ending at 3 via `[2, 3]`), neither of which is restricted to a contiguous prefix. Every index `j < i` with `nums[j] < nums[i]` represents a valid candidate chain to extend.

## Complexity

Let $n$ denote the length of `nums`.

**Time.** Examining all index pairs $(j, i)$ with $0 \le j < i < n$ performs $\binom{n}{2}$ comparisons:

$$
T(n) = O(n^2)
$$

For each outer index $i$, the inner loop checks all $i$ preceding entries `dp[0..i-1]`, totaling $n(n - 1) / 2$ comparisons across the nested loops.

**Space.** Storing the one-dimensional `dp` array requires linear memory:

$$
S(n) = O(n)
$$

The algorithm allocates one integer entry in `dp` for each index of `nums`.

## Variants and Follow-Ups

- **Russian Doll Envelopes ([14.6](../ch14-sorting/russian-doll-envelopes.md)):** Two-dimensional LIS achieved by sorting ascending on one dimension (and descending on ties in the second) before computing LIS on the second dimension.
- **Minimum Number Of Removals To Make Mountain Array (`tree/bst/MinimumNumberOfRemovalsToMakeMountainArray.kt`):** Combines a prefix LIS with a suffix longest decreasing subsequence (LDS) around each candidate peak.
- **Longest Increasing Sequence In A Matrix (`array/dp/LongestIncreasingSequenceInAMatrix.kt`):** The grid generalization, solved with memoized depth-first search over the directed acyclic graph of strictly increasing neighbors.
- **Achieving $O(n \log n)$ time complexity:** Maintaining an array `tails` where `tails[k]` records the smallest terminal value among all increasing subsequences of length $k + 1$ allows each new element to be placed via binary search ([1.0](../ch01-binary-search/pattern-primer.md)). The final length of `tails` equals the LIS length, and the repository's `TreeSet` variant realizes this same invariant in a balanced binary search tree.
