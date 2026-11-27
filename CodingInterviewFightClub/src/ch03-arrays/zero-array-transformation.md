# 3.32 Zero Array Transformation

> **Source:** [`src/main/kotlin/array/prefixsum/ZeroArrayTransformation_I.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/prefixsum/ZeroArrayTransformation_I.kt)
> **Pattern:** difference array + feasibility sweep · **Core page**

## The Problem

Given an integer array `nums` of length $n$ and a list of range queries `queries`, where each query `[l, r]` permits decrementing each element at index $i \in [l, r]$ by at most $1$ and each query may be applied at most once, determine whether `nums` can be transformed into an array of all zeros.

- Constraints: $n, q \le 10^5$.

## Examples

```
Example 1
Input:  nums = [1, 0, 1], queries = [[0, 2]]
Output: true
Explanation: Query [0, 2] covers indices 0, 1, and 2. Decrementing indices 0 and 2 by 1
  and leaving index 1 unchanged transforms [1, 0, 1] into [0, 0, 0].

Example 2
Input:  nums = [4, 3, 2, 1], queries = [[1, 3], [0, 2]]
Output: false
Explanation: Applying both queries gives maximum decrements [1, 2, 2, 1] across indices
  0 through 3. Because nums[0] = 4 > 1 and nums[1] = 3 > 2, nums cannot be reduced to all zeros.
```

<figure>
<img src="../figures/ch03_zero_array_transformation.svg" alt="Zero Array Transformation diagram"/>
</figure>

## Intuition: Difference Array Coverage and Feasibility Sweep

Consider `nums = [1, 0, 1]` with `queries = [[0, 2]]`: the single query covers indices `0`, `1`, and `2`, giving each index a decrement budget of `1`. Choosing to decrement index `0` by `1`, leave index `1` unchanged (`0`), and decrement index `2` by `1` turns `nums` into `[0, 0, 0]`. By contrast, on `nums = [4, 3, 2, 1]` with `queries = [[1, 3], [0, 2]]`, index `0` is covered by only `[0, 2]` (budget `1`), indices `1` and `2` are covered by both queries (budget `2`), and index `3` is covered by only `[1, 3]` (budget `1`). Because index `0` requires `4` decrements but receives a budget of only `1`, no choice of decrements can zero the array.

In general, let $n$ be the length of `nums` and $q$ be the number of queries. Each query `[l, r]` (with inclusive endpoints $l$ and $r$) permits decrementing every index $i \in [l, r]$ by either $0$ or $1$, independently of every other index. Because choices across indices do not interfere with one another, the maximum total decrement available at index $i$ equals the number of queries covering $i$, denoted `coverage[i]`. Consequently, `nums` can be transformed into all zeros if and only if `coverage[i] >= nums[i]` holds for every $0 \le i < n$.

Computing `coverage` by iterating over every index $i \in [l, r]$ for each query takes $O(q \cdot n)$ worst-case time. Under the constraints $n, q \le 10^5$, full-range queries would execute up to $10^{10}$ updates, exceeding time limits.

A **difference array** `diff` eliminates per-element range updates by storing the discrete derivative of `coverage`:

$$
\text{diff}[i] = \text{coverage}[i] - \text{coverage}[i - 1] \quad (\text{with } \text{coverage}[-1] = 0)
$$

In the algorithm, incrementing every index in `[l, r]` by $+1$ alters this discrete derivative at only two boundary positions: `diff[l] += 1` starts the $+1$ contribution at `l`, and `diff[r + 1] -= 1` (when `r + 1 < n`) cancels it immediately after `r`. After recording all $q$ queries in $O(q)$ time, a single left-to-right prefix-sum sweep accumulates `total += diff[i]` to reconstruct `coverage[i]` exactly in $O(n)$ time and returns `false` immediately if `total < nums[i]`.

<figure>
<img src="../figures/ch03_zero_array_diff_prefix.svg" alt="Zero Array Transformation difference array and prefix reconstruction diagram"/>
</figure>

<div class="callout keyidea">
<span class="label">Key idea</span>

Independent per-index decrements mean feasibility reduces to <code>coverage[i] &gt;= nums[i]</code> for all i. Encoding each range query [l, r] as two O(1) boundary impulses in a difference array and reconstructing coverage via a prefix sum lowers runtime from O(q * n) to O(n + q).

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

When a query reaches the last element (<code>r == n - 1</code>), index <code>r + 1</code> equals <code>n</code>. Allocating <code>diff</code> with length <code>n + 1</code> or guarding the end decrement with <code>if (r + 1 &lt; n)</code> prevents out-of-bounds writes. Indices where <code>nums[i] == 0</code> require zero coverage and always pass because <code>total &gt;= 0</code> throughout the sweep; an empty query list returns <code>true</code> if and only if every element of <code>nums</code> is already zero.

</div>

```kotlin
val diff = IntArray(n + 1)
for ((l, r) in queries) {
    diff[l] += 1
    if (r + 1 < n) diff[r + 1] -= 1
}

var total = 0
for (i in 0 until n) {
    total += diff[i]
    if (total < nums[i]) return false
}
return true
```

**Why the difference array works.** Adding $+1$ across a contiguous interval `[l, r]` reduces to two $O(1)$ boundary updates: incrementing `diff[l]` to start the contribution at index `l` and decrementing `diff[r + 1]` (when `r + 1 < n`) to cancel it immediately after index `r`. A single left-to-right prefix-sum sweep then materializes the exact coverage count at every index, applying the prefix-sum machinery from [3.15](find-pivot-index.md) in dual range-update form.

### State Progression

Tracing `nums = [4, 3, 2, 1]` ($n = 4$) with `queries = [[1, 3], [0, 2]]` shows both phases of the pipeline.

**Phase 1: Difference-array updates** (`diff` starts at `[0, 0, 0, 0, 0]`):

| Query `[l, r]` | Start Update | End Update (`r + 1 < 4`) | Resulting `diff` |
| :--- | :--- | :--- | :--- |
| `[1, 3]` | `diff[1] += 1` | `r + 1 = 4` (skipped) | `[0, 1, 0, 0, 0]` |
| `[0, 2]` | `diff[0] += 1` | `diff[3] -= 1` | `[1, 1, 0, -1, 0]` |

**Phase 2: Prefix-sum feasibility sweep** over `diff = [1, 1, 0, -1, 0]`:

| Index `i` | `diff[i]` | Running `total` (`coverage[i]`) | Required `nums[i]` | `total >= nums[i]`? |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `1` | `1` | `4` | No (`1 < 4`, returns `false`) |
| `1` | `1` | `2` | `3` | No (not reached due to early exit) |
| `2` | `0` | `2` | `2` | Yes (not reached) |
| `3` | `-1` | `1` | `1` | Yes (not reached) |

At index `0`, the reconstructed coverage is `1`, which falls short of `nums[0] = 4`, so the sweep exits immediately and returns `false`.

## Approach 1: Direct Query Simulation ($O(q \cdot n)$)

Iterating over every query `[l, r]` and explicitly incrementing a coverage counter (or decrementing `nums[i]`) for each index $i \in [l, r]$ is straightforward and correct, but it requires $O(q \cdot n)$ worst-case time when queries span the full array, which exceeds time limits for $n, q \le 10^5$.

## Approach 2: Difference Array and Prefix Sweep (Reference Implementation, Optimal)

```kotlin
class ZeroArrayTransformation_I {
    /**
     * @param nums    target array
     * @param queries [l, r] decrement ranges
     * @return        true iff nums can be zeroed
     */
    fun isZeroArray(nums: IntArray, queries: Array<IntArray>): Boolean {
        val n = nums.size
        val diff = IntArray(n + 1)

        for (query in queries) {
            val (l, r) = query
            diff[l] += 1
            if (r + 1 < n) {
                diff[r + 1] -= 1
            }
        }

        var total = 0
        for (i in 0 until n) {
            total += diff[i]
            if (total < nums[i]) return false
        }
        return true
    }
}
```

```java
public class ZeroArrayTransformation {
    /**
     * @param nums    target array
     * @param queries [l, r] decrement ranges
     * @return        true iff nums can be zeroed
     */
    public boolean isZeroArray(int[] nums, int[][] queries) {
        int n = nums.length;
        int[] diff = new int[n + 1];

        for (int[] q : queries) {
            diff[q[0]]++;
            if (q[1] + 1 < n) diff[q[1] + 1]--;
        }

        int total = 0;

        for (int i = 0; i < n; i++) {
            total += diff[i];
            if (total < nums[i]) return false;
        }

        return true;
    }
}
```

```cpp
#include <vector>

class ZeroArrayTransformation {
public:
    /**
     * @param nums    target array
     * @param queries [l, r] decrement ranges
     * @return        true iff nums can be zeroed
     */
    bool isZeroArray(std::vector<int>& nums, std::vector<std::vector<int>>& queries) {
        int n = nums.size();
        std::vector<int> diff(n + 1, 0);

        for (auto& q : queries) {
            diff[q[0]]++;
            if (q[1] + 1 < n) diff[q[1] + 1]--;
        }

        int total = 0;

        for (int i = 0; i < n; i++) {
            total += diff[i];
            if (total < nums[i]) return false;
        }

        return true;
    }
};
```

```python
def is_zero_array(nums: list[int], queries: list[list[int]]) -> bool:
    """
    @param nums:    target array
    @param queries: [l, r] decrement ranges
    @return:        true iff nums can be zeroed
    """
    n = len(nums)
    diff = [0] * (n + 1)

    for l, r in queries:
        diff[l] += 1
        if r + 1 < n:
            diff[r + 1] -= 1

    total = 0

    for i in range(n):
        total += diff[i]
        if total < nums[i]:
            return False

    return True
```

```rust
impl Solution {
    /// @param nums    target array
    /// @param queries [l, r] decrement ranges
    /// @return        true iff nums can be zeroed
    pub fn is_zero_array(nums: Vec<i32>, queries: Vec<Vec<i32>>) -> bool {
        let n = nums.len();
        let mut diff = vec![0; n + 1];

        for q in &queries {
            diff[q[0] as usize] += 1;
            if (q[1] as usize) + 1 < n { diff[q[1] as usize + 1] -= 1; }
        }

        let mut total = 0;

        for i in 0..n {
            total += diff[i];
            if total < nums[i] { return false; }
        }

        true
    }
}
```

## Dry Run

**Input:** `nums = [1,0,1], queries = [[0,2]]`.

```
diff: [0] += 1, diff[3]? r+1 = 3 >= n -> no end decrement.  diff = [1,0,0,0]
sweep: i=0: total=1 >= 1 ✓.  i=1: 1 >= 0 ✓.  i=2: 1 >= 1 ✓.
Output: true ✓

Input: nums = [4,3,2,1], queries = [[1,3],[0,2]]: coverage: idx0:1, idx1:2, idx2:2, idx3:1.
  4 > 1 -> false ✓
```

## Complexity

**Time.** Recording all $q$ queries takes $O(q)$ time, and the prefix-sum feasibility sweep takes $O(n)$ time:

$$
T(n, q) = O(n + q)
$$

**Space.** The difference array allocates $n + 1$ integer entries:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Subarray Sums Divisible By K** ([10.11](../ch10-hash-tables/subarray-sums-divisible-by-k.md)): another application of the prefix-sum family.
- **Range Addition:** the classical formulation of the identical difference-array technique for offline range increments.
- **Interview follow-up:** "Why does `coverage[i] >= nums[i]` for all $i$ decide feasibility?" Each query can decrement any covered index by either $0$ or $1$, independently of other indices. Therefore, the total decrement capacity available at index $i$ across all queries equals the number of queries covering $i$, which is precisely the running prefix sum of `diff`. If `coverage[i] >= nums[i]` holds for every index, selecting `nums[i]` of the covering queries to decrement index $i$ reduces every entry to zero; if `coverage[i] < nums[i]` for any index, no subset of queries can supply sufficient decrements.
