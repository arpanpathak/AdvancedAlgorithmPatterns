# 14.9 Count Of Smaller Numbers After Self

> **Source:** [`src/main/kotlin/tree/fenwick/CountOfSmallerNumberAfterSelf.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/fenwick/CountOfSmallerNumberAfterSelf.kt)
> **Pattern:** coordinate compression + Fenwick · **Core page**

## The Problem

Given a 0-indexed integer array `nums` of length `n`, return an integer list `counts` of length `n` where `counts[i]` equals the number of indices `j` strictly to the right of `i` ($i < j < n$) such that `nums[j] < nums[i]`. Equal values (`nums[j] == nums[i]`) are not counted, and the last position `n - 1` always has count `0`.

- Constraints: $1 \le n \le 10^5$; values fit in 32-bit signed integers (`Int`).

## Examples

```
Input:  nums = [5, 2, 6, 1]
Output: [2, 1, 1, 0]
Explanation:
  - Index 0 (value 5): elements to the right are [2, 6, 1]; two are strictly smaller (2 and 1).
  - Index 1 (value 2): elements to the right are [6, 1]; one is strictly smaller (1).
  - Index 2 (value 6): element to the right is [1]; one is strictly smaller (1).
  - Index 3 (value 1): no elements lie to the right, so the count is 0.
```

```
Input:  nums = [-1, -1]
Output: [0, 0]
Explanation:
  - Index 0 (value -1): the only element to the right is -1, which is equal rather than
    strictly smaller, giving 0.
  - Index 1 (value -1): no elements lie to the right, giving 0.
```

<figure>
<img src="../figures/ch14_count_of_smaller_numbers_after_self.svg" alt="Count Of Smaller Numbers After Self diagram"/>
</figure>

## Intuition: Right-to-Left Traversal with a Rank-Indexed Fenwick Tree

Consider `nums = [5, 2, 6, 1]`. Walking backward from right to left and dropping each seen number into a running tally gives immediate answers: at `1`, the tally is empty (`0` smaller); at `6`, the tally holds `{1}` (`1` smaller); at `2`, the tally holds `{1, 6}` (`1` smaller); at `5`, the tally holds `{1, 2, 6}` (`2` smaller). Replacing the distinct values `[1, 2, 5, 6]` with dense 1-based ranks `1, 2, 3, 4` allows a Fenwick tree to answer each "how many seen ranks are below `r`?" query in $O(\log n)$ time instead of scanning the suffix linearly.

Formally, let $n$ be the length of `nums`, let $k \le n$ be the number of distinct values in `nums`, and let $r \in [1, k]$ denote the 1-based sorted rank of `nums[i]`. Scanning every suffix `j > i` with nested loops takes $O(n^2)$ time because each position `i` re-scans elements to its right from scratch.

Three structural invariants combine to achieve $O(n \log n)$ time:
1. **Right-to-left sweep:** Processing indices from `n - 1` down to `0` guarantees that when visiting index `i`, the auxiliary frequency structure contains **exact membership of the suffix** `nums[i + 1..n - 1]`, with zero elements from the prefix `nums[0..i]`.
2. **Coordinate compression (rank transform):** Input values may be negative or span $[-10^9, 10^9]$, whereas a Fenwick tree ([14.8](segment-tree-and-fenwick.md)) requires dense 1-based indices in $[1, k]$. Mapping each unique sorted value to its 1-based rank $r \in [1, k]$ ($k \le n$) preserves strict ordering while bounding the tree size to $O(n)$ (as in [10.12](../ch10-hash-tables/rank-transform-of-an-array.md)).
3. **Prefix query at `r - 1`:** Querying `bit.query(r - 1)` sums frequencies over all seen ranks in $[1, r - 1]$, counting strictly smaller elements to the right in $O(\log n)$ time before inserting `r` via `bit.update(r, 1)`. Physically, querying `r - 1` reads only the suffix elements strictly smaller than `nums[i]`, and calling `update(r, 1)` immediately exposes `nums[i]` to all earlier indices to its left.

<div class="callout keyidea">
<span class="label">Key idea</span>

Sweeping right to left turns the spatial constraint "$j > i$" into the temporal invariant "already inserted into the Fenwick tree." Coordinate compression maps arbitrary integer values onto 1-based ranks `[1..k]`, reducing each element's answer to one prefix sum `query(r - 1)` and one point increment `update(r, 1)`.

</div>

For `nums = [5, 2, 6, 1]`, sorted unique values `[1, 2, 5, 6]` map to ranks `{1: 1, 2: 2, 5: 3, 6: 4}`:

| Step | Index `i` | `nums[i]` | Rank `r` | Seen Ranks Before Step | `query(r - 1)` | Action | `res[i]` |
|------|-----------|-----------|----------|------------------------|----------------|--------|----------|
| `1` | `3` | `1` | `1` | `{}` | `query(0) = 0` | `update(1, +1)` | `0` |
| `2` | `2` | `6` | `4` | `{1}` | `query(3) = 1` | `update(4, +1)` | `1` |
| `3` | `1` | `2` | `2` | `{1, 4}` | `query(1) = 1` | `update(2, +1)` | `1` |
| `4` | `0` | `5` | `3` | `{1, 2, 4}` | `query(2) = 2` | `update(3, +1)` | `2` |

<div class="callout warn">
<span class="label">Strict inequality and 1-based rank boundary</span>

Always query `bit.query(r - 1)` rather than `bit.query(r)`: querying `r` would include duplicate occurrences of `nums[i]` already seen to the right (returning `[1, 0]` instead of `[0, 0]` on `[-1, -1]`). Because ranks start at `1`, `r - 1` is always non-negative (`0` when `r == 1`), and `bit.query(0)` terminates immediately returning `0`.

</div>

## Approach 1: Nested Loops ($O(n^2)$)

For each index `i`, scanning all indices $j > i$ and incrementing a counter whenever `nums[j] < nums[i]` is straightforward and correct, but its $O(n^2)$ running time exceeds time limits for $n = 10^5$.

## Approach 2: Coordinate Compression with Fenwick Tree (Repository Version, Optimal)

```kotlin
class CountOfSmallerNumberAfterSelf {
    /**
     * @param nums input array
     * @return     count of smaller elements to the right for each position
     */
    fun countSmaller(nums: IntArray): List<Int> {
        if (nums.isEmpty()) return emptyList()

        // Step 1: coordinate compression (rank of each unique value)
        val sorted = nums.toTypedArray().sorted()
        val rankMap = HashMap<Int, Int>()
        var rank = 1
        for (num in sorted) {
            if (num !in rankMap) {
                rankMap[num] = rank++
            }
        }

        val bit = FenwickTree(rank)          // the [14.8](segment-tree-and-fenwick.md) engine
        val res = IntArray(nums.size)

        // Step 2: scan right-to-left, counting seen values below this rank
        for (i in nums.lastIndex downTo 0) {
            val r = rankMap[nums[i]]!!
            res[i] = bit.query(r - 1)        // strictly smaller
            bit.update(r, 1)                 // mark this value as seen
        }
        return res.toList()
    }
}
```

```java
import java.util.*;

public class CountOfSmallerNumbersAfterSelf {
    private int[] tree;

    private void update(int i, int delta) {
        while (i < tree.length) { tree[i] += delta; i += i & -i; }
    }

    private int query(int i) {
        int sum = 0;

        while (i > 0) { sum += tree[i]; i -= i & -i; }
        return sum;
    }

    /**
     * @param nums input array
     * @return     count of smaller elements to the right for each position
     */
    public List<Integer> countSmaller(int[] nums) {
        int[] sorted = nums.clone();
        Arrays.sort(sorted);

        Map<Integer, Integer> rank = new HashMap<>();
        int r = 1;

        for (int v : sorted) if (!rank.containsKey(v)) rank.put(v, r++);

        tree = new int[r];
        Integer[] res = new Integer[nums.length];

        for (int i = nums.length - 1; i >= 0; i--) {
            int rk = rank.get(nums[i]);
            res[i] = query(rk - 1);          // strictly smaller
            update(rk, 1);
        }

        return Arrays.asList(res);
    }
}
```

```cpp
#include <vector>
#include <algorithm>
#include <unordered_map>

class CountOfSmallerNumbersAfterSelf {
    std::vector<int> tree;

    void update(int i, int delta) {
        while (i < (int)tree.size()) { tree[i] += delta; i += i & -i; }
    }

    int query(int i) {
        int sum = 0;

        while (i > 0) { sum += tree[i]; i -= i & -i; }
        return sum;
    }

public:
    /**
     * @param nums input array
     * @return     count of smaller elements to the right for each position
     */
    std::vector<int> countSmaller(std::vector<int>& nums) {
        std::vector<int> sorted = nums;
        std::sort(sorted.begin(), sorted.end());

        std::unordered_map<int, int> rank;
        int r = 1;

        for (int v : sorted) if (!rank.count(v)) rank[v] = r++;

        tree.assign(r, 0);
        std::vector<int> res(nums.size());

        for (int i = (int)nums.size() - 1; i >= 0; i--) {
            int rk = rank[nums[i]];
            res[i] = query(rk - 1);          // strictly smaller
            update(rk, 1);
        }

        return res;
    }
};
```

```python
class Fenwick:
    def __init__(self, size: int):
        self.tree = [0] * (size + 1)

    def update(self, i: int, delta: int) -> None:
        while i < len(self.tree):
            self.tree[i] += delta
            i += i & -i

    def query(self, i: int) -> int:
        total = 0

        while i > 0:
            total += self.tree[i]
            i -= i & -i

        return total

def count_smaller(nums: list[int]) -> list[int]:
    """
    @param nums: input array
    @return:     count of smaller elements to the right for each position
    """
    rank = {v: i + 1 for i, v in enumerate(sorted(set(nums)))}
    bit = Fenwick(len(rank))
    result = [0] * len(nums)

    for i in range(len(nums) - 1, -1, -1):
        r = rank[nums[i]]
        result[i] = bit.query(r - 1)     # strictly smaller
        bit.update(r, 1)

    return result
```

```rust
struct Fenwick {
    tree: Vec<i32>,
}

impl Fenwick {
    fn new(size: usize) -> Self { Self { tree: vec![0; size + 1] } }

    fn update(&mut self, mut i: usize, delta: i32) {
        while i < self.tree.len() { self.tree[i] += delta; i += i & i.wrapping_neg(); }
    }

    fn query(&self, mut i: usize) -> i32 {
        let mut total = 0;

        while i > 0 { total += self.tree[i]; i -= i & i.wrapping_neg(); }
        total
    }
}

impl Solution {
    /// @param nums input array
    /// @return     count of smaller elements to the right for each position
    pub fn count_smaller(nums: Vec<i32>) -> Vec<i32> {
        let mut sorted = nums.clone();
        sorted.sort_unstable();
        sorted.dedup();

        let rank: std::collections::HashMap<i32, usize> =
            sorted.iter().enumerate().map(|(i, &v)| (v, i + 1)).collect();

        let mut bit = Fenwick::new(sorted.len());
        let mut result = vec![0; nums.len()];

        for i in (0..nums.len()).rev() {
            let r = rank[&nums[i]];
            result[i] = bit.query(r - 1);   // strictly smaller
            bit.update(r, 1);
        }

        result
    }
}
```

## Dry Run

**Input:** `nums = [5,2,6,1]`.

```
compression: sorted unique [1,2,5,6] -> rank {1:1, 2:2, 5:3, 6:4}.  bit = Fenwick(4)

i=3 (1): r=1.  query(0) = 0.  res[3]=0.  update(1,1).   bit: tree[1]=1, tree[2]=1, tree[4]=1
i=2 (6): r=4.  query(3): tree[3](0)+tree[2](1) = 1.  res[2]=1.  update(4,1): tree[4]=2
i=1 (2): r=2.  query(1): tree[1] = 1.  res[1]=1.  update(2,1): tree[2]=2
i=0 (5): r=3.  query(2): tree[2] = 2.  res[0]=2.  update(3,1): tree[3]=1

Output: [2,1,1,0] ✓
```

During the reverse scan, when visiting `6` at index $2$, the BIT already contains `{1}`, so `query(3)` counts seen ranks strictly below $4$ and returns $1$. When visiting `5` at index $0$, the BIT holds `{1, 2, 6}`, so `query(2)` counts seen ranks strictly below $3$ and returns $2$. Each subsequent `update(r, 1)` records the current element for all positions further left. For duplicate inputs such as `[-1, -1]`, both elements map to rank $1$, so `query(0)` yields $0$ at both positions, returning `[0, 0]`.

## Complexity

**Time.** Sorting for compression requires $O(n \log n)$, and each of the $n$ elements performs one prefix query and one point update in $O(\log n)$:

$$
T(n) = O(n \log n)
$$

**Space.** Storing the rank map, Fenwick array, and result array requires linear space:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Segment Tree and Fenwick Tree** ([14.8](segment-tree-and-fenwick.md)): Presents the underlying Binary Indexed Tree and Segment Tree structures in detail.
- **Rank Transform of an Array** ([10.12](../ch10-hash-tables/rank-transform-of-an-array.md)): Isolates the coordinate-compression step as a standalone problem.
- **Merge Sort** ([14.1](merge-sort.md)): Provides an alternative divide-and-conquer solution that counts right-side smaller elements while merging sorted halves.
- **Follow-up question:** *Why is the complexity $O(n \log n)$ rather than $O(n \log V)$, where $V$ is the value range?* Coordinate compression restricts the Fenwick tree to $k \le n$ indices, so the logarithmic factor depends on the number of distinct input elements rather than the magnitude of the integer domain. Without compression, input values up to $10^9$ would demand an infeasible $10^9$-element array.
