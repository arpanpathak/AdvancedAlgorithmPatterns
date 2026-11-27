# 10.12 Rank Transform Of An Array

> **Source:** [`src/main/kotlin/array/hashtable/RankTransformOfAnArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/RankTransformOfAnArray.kt)
> **Pattern:** sort + first-occurrence map · **Core page**

## The Problem

Given an integer array `arr`, replace every element with its **dense 1-based rank**, where the smallest distinct value receives rank `1`, larger values receive strictly larger consecutive ranks, and equal elements share the same rank. Input arrays satisfy $1 \le n \le 10^5$ with signed 32-bit integer elements.

## Examples

```
Example 1
Input:  arr = [40, 10, 20, 30]
Output: [4, 1, 2, 3]
Explanation:
  Sorted unique values are [10, 20, 30, 40], giving rank map
  {10: 1, 20: 2, 30: 3, 40: 4}.
  Replacing each element in original order yields [4, 1, 2, 3].

Example 2
Input:  arr = [100, 100, 100]
Output: [1, 1, 1]
Explanation:
  There is only one distinct value (100), so it receives rank 1.
  Every occurrence is replaced with 1, producing [1, 1, 1].

Example 3
Input:  arr = [40, 10, 20, 20, 30]
Output: [4, 1, 2, 2, 3]
Explanation:
  Sorted unique values are [10, 20, 30, 40], so 20 receives rank 2 at both
  indices and 30 still receives rank 3 (dense ranking with no skipped rank).
```

<figure>
<img src="../figures/ch10_rank_transform_of_an_array.svg" alt="Rank Transform Of An Array diagram"/>
</figure>

## Intuition: Ranks as Positions in the Deduplicated Sorted Order

Consider `arr = [40, 10, 20, 20, 30]`. Sorting a copy gives `[10, 20, 20, 30, 40]`. Scanning this sorted copy binds `10 -> 1` and `20 -> 2`, skips the repeated `20` without incrementing the rank counter, then binds `30 -> 3` and `40 -> 4`. Replacing every element of the untouched original array through this map yields `[4, 1, 2, 2, 3]`, preserving original indices while keeping ranks consecutive across ties.

Computing the dense rank of each element `arr[i]` directly by scanning an array of length $n$ and counting how many distinct elements are strictly smaller than `arr[i]` requires $O(n^2)$ time. Conversely, sorting `arr` in place discards the original element positions needed for the output, and assigning 1-based sorted positions directly (`i + 1`) violates dense ranking whenever duplicate values are present by skipping rank integers after ties.

Let $k$ denote the number of distinct values in `arr`, and let $u_1 < u_2 < \dots < u_k$ be those distinct values in strictly ascending order. The dense rank assignment is the unique order-preserving bijection $\text{rank}: \{u_1, \dots, u_k\} \to \{1, \dots, k\}$ defined by $\text{rank}(u_r) = r$ for each rank position $r \in \{1, \dots, k\}$. In the algorithm, this bijection means that sorting a copy of `arr` in $O(n \log n)$ time groups equal values contiguously, a single linear scan that binds `num -> rank++` exclusively on the first occurrence of `num` builds `rankMap` in $O(n)$ expected time, and a final linear pass replaces each original `arr[i]` via $O(1)$ expected-time lookup.

<div class="callout keyidea">
<span class="label">Key idea</span>

Sorting a copy of `arr` establishes the global ordering without disturbing original indices, and gating the rank counter on first occurrence (`rankMap.getOrPut(num) { rank++ }`) compresses arbitrary sparse values into dense consecutive 1-based ranks while mapping duplicates to identical ranks.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Mutating `arr` in place during sorting destroys the original index layout required for the returned array, so the sort must operate on a cloned copy. Likewise, incrementing `rank` unconditionally on every element of the sorted array rather than strictly on first occurrence produces competition ranks with gaps after ties rather than dense ranks.

</div>

Tracing `arr = [40, 10, 20, 20, 30]` (whose sorted copy is `[10, 20, 20, 30, 40]`) shows how the first-occurrence guard skips the duplicate `20` without advancing `rank`:

| Step | `num` in `sortedArr` | `num in rankMap` | Action | `rank` (after) | `rankMap` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `10` | `false` | Bind `10 -> 1`, increment `rank` | `2` | `{10: 1}` |
| 2 | `20` | `false` | Bind `20 -> 2`, increment `rank` | `3` | `{10: 1, 20: 2}` |
| 3 | `20` | `true` | Skip (duplicate) | `3` | `{10: 1, 20: 2}` |
| 4 | `30` | `false` | Bind `30 -> 3`, increment `rank` | `4` | `{10: 1, 20: 2, 30: 3}` |
| 5 | `40` | `false` | Bind `40 -> 4`, increment `rank` | `5` | `{10: 1, 20: 2, 30: 3, 40: 4}` |

Mapping the original array `[40, 10, 20, 20, 30]` through `rankMap` yields `[4, 1, 2, 2, 3]`:

```
sorted = arr.sorted()
rankMap = {}
rank = 1
for num in sorted: rankMap.getOrPut(num) { rank++ }   // only the FIRST copy consumes a rank
return arr.map { rankMap[it]!! }
```

In Kotlin, `rankMap.getOrPut(num) { rank++ }` evaluates the initializer lambda exclusively when `num` is absent from `rankMap`. Consequently, the first occurrence of a value binds the current `rank` and post-increments the counter, whereas subsequent duplicate occurrences hit the existing map entry without executing `rank++`. This first-occurrence guard ensures that equal elements share a single rank while distinct values receive dense consecutive integers, paralleling the first-visit marking discipline of [10.10](first-missing-positive.md).

Sorting a contiguous array and building a `HashMap` is preferable to inserting elements into a balanced binary search tree such as `TreeMap`. Although both approaches run in $O(n \log n)$ time, sorting a contiguous primitive array exhibits superior cache locality and avoids per-node heap allocations, and the subsequent lookup phase runs in $O(1)$ expected time per element rather than $O(\log n)$.

## Approach 1: Sorting with a First-Occurrence Rank Map (Optimal)

```kotlin
class RankTransformOfAnArray {
    /**
     * @param arr input array
     * @return    rank of each element (equal elements share a rank)
     */
    fun arrayRankTransform(arr: IntArray): IntArray {
        val sortedArr = arr.sorted()

        val rankMap = mutableMapOf<Int, Int>()
        var rank = 1
        for (num in sortedArr) {
            rankMap.getOrPut(num) { rank++ }      // first occurrence only
        }

        return arr.map { rankMap[it]!! }.toIntArray()
    }
}
```

```java
import java.util.*;

public class RankTransformOfAnArray {
    /**
     * @param arr input array
     * @return    rank of each element (equal elements share a rank)
     */
    public int[] arrayRankTransform(int[] arr) {
        int[] sorted = arr.clone();
        Arrays.sort(sorted);

        Map<Integer, Integer> rank = new HashMap<>();
        int r = 1;

        for (int num : sorted) {
            if (!rank.containsKey(num)) rank.put(num, r++);   // first occurrence only
        }

        int[] result = new int[arr.length];

        for (int i = 0; i < arr.length; i++) result[i] = rank.get(arr[i]);
        return result;
    }
}
```

```cpp
#include <algorithm>
#include <unordered_map>
#include <vector>

class RankTransformOfAnArray {
public:
    /**
     * @param arr input array
     * @return    rank of each element (equal elements share a rank)
     */
    std::vector<int> arrayRankTransform(std::vector<int>& arr) {
        auto sorted = arr;
        std::sort(sorted.begin(), sorted.end());

        std::unordered_map<int, int> rank;
        int r = 1;

        for (int num : sorted) {
            if (!rank.count(num)) rank[num] = r++;   // first occurrence only
        }

        std::vector<int> result(arr.size());

        for (int i = 0; i < (int)arr.size(); i++) result[i] = rank[arr[i]];
        return result;
    }
};
```

```python
def array_rank_transform(arr: list[int]) -> list[int]:
    """
    @param arr: input array
    @return:    rank of each element (equal elements share a rank)
    """
    rank = {}
    r = 1

    for num in sorted(arr):
        if num not in rank:
            rank[num] = r          # first occurrence only
            r += 1

    return [rank[num] for num in arr]
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param arr input array
    /// @return    rank of each element (equal elements share a rank)
    pub fn array_rank_transform(arr: Vec<i32>) -> Vec<i32> {
        let mut sorted = arr.clone();
        sorted.sort_unstable();

        let mut rank: HashMap<i32, i32> = HashMap::new();
        let mut r = 1;

        for num in sorted {
            rank.entry(num).or_insert_with(|| { let v = r; r += 1; v });   // first occurrence only
        }

        arr.iter().map(|n| rank[n]).collect()
    }
}
```

## Dry run

**Input:** `arr = [40,10,20,30]`.

```
sorted = [10,20,30,40]
rankMap: 10 -> 1 (rank becomes 2).  20 -> 2.  30 -> 3.  40 -> 4.

map back: 40->4, 10->1, 20->2, 30->3.

Output: [4,1,2,3] ✓
```

When duplicates are present, as in `[100, 100, 100]`, the sorted copy remains `[100, 100, 100]`. The first occurrence of `100` triggers the `getOrPut` lambda and binds `100 -> 1` while advancing `rank` to `2`; the second and third occurrences locate the existing key and bypass the lambda, producing the output `[1, 1, 1]`.

## Complexity

**Time Complexity.** Comparison sorting the copied array dominates the runtime at $O(n \log n)$, followed by two $O(n)$ expected-time passes to populate and query the hash map:

$$
T(n) = O(n \log n)
$$

**Space Complexity.** Both the sorted copy and the value-to-rank hash map require linear auxiliary storage:

$$
S(n) = O(n)
$$

## Variants & Follow-Ups

**Unique Number Of Occurrences ([10.13](unique-number-of-occurrences.md)).** This related hash-table problem similarly combines a frequency mapping with a uniqueness check over the resulting counts.

**H-Index ([14.5](../ch14-sorting/h-index.md)).** Computing the H-index also extracts rank-order statistics from a sorted array of values, pairing sorting with a single linear scan.

**Coordinate Compression and the `getOrPut` Side-Effect Guard.** Rank transformation is widely known in competitive programming and database indexing as *coordinate compression*, mapping arbitrary sparse keys into the dense range $[1, k]$ while preserving relative order. A common code-review question asks why `getOrPut(num) { rank++ }` assigns identical ranks to duplicates. Because the default-value lambda is evaluated lazily upon key absence, the increment side effect `rank++` is gated by membership, condensing an explicit `if (!containsKey(num)) put(num, rank++)` branch into a single atomic expression.
