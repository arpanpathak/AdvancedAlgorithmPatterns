# 11.26 Max Chunks To Make Sorted II

> **Source**: [`src/main/kotlin/greedy/MaxChuncksToMakeSorted_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/MaxChuncksToMakeSorted_II.kt)
> **Pattern**: prefix-max/suffix-min cut test · **Core page**

## The Problem

Given an integer array `arr` that may contain duplicate values, partition `arr` into the maximum number of contiguous chunks such that sorting each chunk independently and concatenating the results yields the globally sorted array.

- Constraints: $1 \le n \le 2000$; values within $\pm 10^9$.

## Examples

```
Example 1:
Input:  arr = [2, 1, 3, 4, 4]
Output: 4
Explanation:
  Partition into 4 contiguous chunks: [2, 1], [3], [4], [4].
  Sorting each chunk independently gives [1, 2], [3], [4], [4], which concatenates to
  [1, 2, 3, 4, 4] (globally sorted). Splitting [2, 1] into [2] and [1] would yield
  [2, 1, 3, 4, 4], which is not sorted, so 4 is the maximum number of chunks.

Example 2:
Input:  arr = [5, 4, 3, 2, 1]
Output: 1
Explanation:
  Because 5 is at index 0 and 1 is at the last index, any split into 2 or more chunks places
  5 in an earlier chunk than 1. Sorting chunks independently can never move 1 before 5, so
  the entire array must remain a single chunk.
```

<figure>
<img src="../figures/ch11_max_chunks_to_make_sorted_ii.svg" alt="Max Chunks To Make Sorted II diagram"/>
</figure>

## Intuition: Prefix Maximum and Suffix Minimum Cut Condition

Consider `arr = [2, 1, 3, 4, 4]` and test where a vertical divider can separate independently sorted chunks. Placing a divider between `2` and `1` (splitting `[2]` from `[1, 3, 4, 4]`) fails because `2` on the left is larger than `1` on the right; sorting each side separately can never move `1` in front of `2`. Placing a divider after `1` (splitting `[2, 1]` from `[3, 4, 4]`) succeeds because the largest element on the left (`2`) is at most the smallest element on the right (`3`). The same check succeeds after `3` (`3 <= 4`) and after the first `4` (`4 <= 4`), producing four chunks: `[2, 1]`, `[3]`, `[4]`, and `[4]`.

For an array of length $n$, testing every subset of partition boundaries requires $O(2^n \cdot n \log n)$ time. An $O(n \log n)$ baseline sorts a copy of `arr` and scans left to right, counting prefixes whose multiset (or running sum) matches the sorted prefix; however, sorting is unnecessary because chunk boundaries are characterized directly by local prefix and suffix extremes.

Sorting each chunk independently produces the globally sorted array if and only if no element must cross a partition boundary. A cut placed between index `i` ($0 \le i < n - 1$) and index `i + 1` is valid if and only if every element at index $p$ in the prefix `arr[0..i]` is less than or equal to every element at index $q$ in the suffix `arr[i + 1..n - 1]`. Equivalently, the prefix maximum must not exceed the suffix minimum:

$$\max_{0 \le p \le i} \text{arr}[p] \le \min_{i + 1 \le q < n} \text{arr}[q]$$

In the algorithm, `leftMax[i]` stores the left-hand side (the running maximum of `arr[0..i]`) and `rightMin[i + 1]` stores the right-hand side (the running minimum of `arr[i + 1..n - 1]`), so every index `i` satisfying `leftMax[i] <= rightMin[i + 1]` records one valid cut and increments `chunks` by `1`. Valid cuts are mutually compatible: introducing one valid boundary never invalidates any other valid boundary because each condition compares the *entire* prefix against the *entire* suffix. Placing a cut at every qualifying index `i` simultaneously yields the maximum possible number of chunks ($1$ plus the number of valid cuts).

Tracing `arr = [2, 1, 3, 4, 4]`:

| Index `i` | `arr[i]` | `leftMax[i]` | `rightMin[i]` | `rightMin[i + 1]` | `leftMax[i] <= rightMin[i + 1]`? | Running `chunks` |
| --- | --- | --- | --- | --- | --- | --- |
| `0` | `2` | `2` | `1` | `1` | `2 <= 1` (No) | `1` |
| `1` | `1` | `2` | `1` | `3` | `2 <= 3` (Yes) | `2` |
| `2` | `3` | `3` | `3` | `4` | `3 <= 4` (Yes) | `3` |
| `3` | `4` | `4` | `4` | `4` | `4 <= 4` (Yes) | `4` |
| `4` | `4` | `4` | `4` | none | final element | `4` |

<div class="callout keyidea">
<span class="label">Key idea</span>

A boundary between `i` and `i + 1` can separate independently sorted chunks if and only if `leftMax[i] <= rightMin[i + 1]`. Because valid boundaries are mutually independent, counting all indices $0 \le i < n - 1$ that satisfy this prefix-max and suffix-min criterion and adding $1$ yields the maximum chunk count in $O(n)$ time.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Because `arr` may contain duplicate values, the boundary test must use the non-strict inequality `<=` rather than `<`. Using strict inequality rejects valid cuts between equal elements (such as `[4]` and `[4]` in `[2, 1, 3, 4, 4]`), undercounting the maximum number of chunks.

</div>

Precomputing `leftMax` and `rightMin` implements the cut test in three linear passes:

```kotlin
val leftMax = IntArray(n)
leftMax[0] = arr[0]
for (i in 1 until n) leftMax[i] = maxOf(leftMax[i - 1], arr[i])

val rightMin = IntArray(n)
rightMin[n - 1] = arr[n - 1]
for (i in n - 2 downTo 0) rightMin[i] = minOf(rightMin[i + 1], arr[i])

var chunks = 1
for (i in 0 until n - 1) {
    if (leftMax[i] <= rightMin[i + 1]) chunks++    // a valid cut between i and i+1
}
return chunks
```

**Correctness of the max/min invariant.** If $\max(\text{arr}[0..i]) \le \min(\text{arr}[i+1..n-1])$, then sorting the prefix and suffix independently preserves global order upon concatenation. Conversely, if some prefix element exceeds some suffix element, those two elements would remain out of order unless placed in the same chunk. Because each valid boundary contributes one additional chunk beyond the initial whole-array chunk, counting all indices `i` with `leftMax[i] <= rightMin[i + 1]` and adding 1 yields the maximum partition count. This is the monotone partition test from [11.0](pattern-primer.md), with duplicate elements accommodated by the non-strict inequality $\le$.

## Approach 1: Prefix Maximum and Suffix Minimum (Optimal)

Precompute the prefix maximum array `leftMax` from left to right and the suffix minimum array `rightMin` from right to left, then count all valid cut positions in a third linear pass.

```kotlin
class MaxChuncksToMakeSorted_II {
    /**
     * @param arr input array
     * @return    max number of sortable chunks
     */
    fun maxChunksToSorted(arr: IntArray): Int {
        val n = arr.size

        val leftMax = IntArray(n)
        leftMax[0] = arr[0]
        for (i in 1 until n) {
            leftMax[i] = maxOf(leftMax[i - 1], arr[i])
        }

        val rightMin = IntArray(n)
        rightMin[n - 1] = arr[n - 1]
        for (i in n - 2 downTo 0) {
            rightMin[i] = minOf(rightMin[i + 1], arr[i])
        }

        var chunks = 1
        for (i in 0 until n - 1) {
            if (leftMax[i] <= rightMin[i + 1]) chunks++
        }
        return chunks
    }
}
```

```java
public class MaxChunksToMakeSortedII {
    /**
     * @param arr input array
     * @return    max number of sortable chunks
     */
    public int maxChunksToSorted(int[] arr) {
        int n = arr.length;
        int[] leftMax = new int[n];
        int[] rightMin = new int[n];

        leftMax[0] = arr[0];

        for (int i = 1; i < n; i++) leftMax[i] = Math.max(leftMax[i - 1], arr[i]);

        rightMin[n - 1] = arr[n - 1];

        for (int i = n - 2; i >= 0; i--) rightMin[i] = Math.min(rightMin[i + 1], arr[i]);

        int chunks = 1;

        for (int i = 0; i < n - 1; i++) {
            if (leftMax[i] <= rightMin[i + 1]) chunks++;
        }

        return chunks;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class MaxChunksToMakeSortedII {
public:
    /**
     * @param arr input array
     * @return    max number of sortable chunks
     */
    int maxChunksToSorted(std::vector<int>& arr) {
        int n = arr.size();
        std::vector<int> leftMax(n), rightMin(n);

        leftMax[0] = arr[0];

        for (int i = 1; i < n; i++) leftMax[i] = std::max(leftMax[i - 1], arr[i]);

        rightMin[n - 1] = arr[n - 1];

        for (int i = n - 2; i >= 0; i--) rightMin[i] = std::min(rightMin[i + 1], arr[i]);

        int chunks = 1;

        for (int i = 0; i < n - 1; i++) {
            if (leftMax[i] <= rightMin[i + 1]) chunks++;
        }

        return chunks;
    }
};
```

```python
def max_chunks_to_sorted(arr: list[int]) -> int:
    """
    @param arr: input array
    @return:    max number of sortable chunks
    """
    n = len(arr)

    left_max = [0] * n
    left_max[0] = arr[0]

    for i in range(1, n):
        left_max[i] = max(left_max[i - 1], arr[i])

    right_min = [0] * n
    right_min[-1] = arr[-1]

    for i in range(n - 2, -1, -1):
        right_min[i] = min(right_min[i + 1], arr[i])

    chunks = 1

    for i in range(n - 1):
        if left_max[i] <= right_min[i + 1]:
            chunks += 1

    return chunks
```

```rust
impl Solution {
    /// @param arr input array
    /// @return    max number of sortable chunks
    pub fn max_chunks_to_sorted(arr: Vec<i32>) -> i32 {
        let n = arr.len();
        if n == 0 {
            return 0;
        }
        let mut left_max = vec![arr[0]; n];
        let mut right_min = vec![arr[n - 1]; n];

        for i in 1..n {
            left_max[i] = left_max[i - 1].max(arr[i]);
        }

        for i in (0..n - 1).rev() {
            right_min[i] = right_min[i + 1].min(arr[i]);
        }

        1 + (0..n - 1).filter(|&i| left_max[i] <= right_min[i + 1]).count() as i32
    }
}
```

## Dry Run

**Input:** `arr = [2,1,3,4,4]`.

```
leftMax:  [2,2,3,4,4]
rightMin: [1,1,3,4,4]
cuts: i=0: 2 <= 1? no.  i=1: 2 <= 3? yes -> +1.  i=2: 3 <= 4? yes -> +1.  i=3: 4 <= 4? yes -> +1.
chunks = 1 + 3 = 4 ✓  ([2,1],[3],[4],[4])
```

## Complexity

Let $n$ denote the length of `arr`.

**Time.** Three linear passes over the array (building `leftMax`, building `rightMin`, and counting valid cuts):

$$
T(n) = O(n)
$$

**Space.** Two auxiliary arrays of length $n$ (or an equivalent monotonic stack):

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Max Chunks To Make Sorted:** The permutation variant (Part I), where values form a permutation of $0 \dots n-1$, reduces the cut test to `maxSoFar == index`.
- **Handling duplicates:** Using $\le$ rather than $<$ permits a cut between equal values. Because identical elements can appear on either side of a boundary without violating sorted order, `leftMax[i] <= rightMin[i + 1]` maximizes the chunk count while preserving correctness.
