# 1.18 Search Insert Position

> **Source:** [`src/main/kotlin/binarysearch/SearchInsertionPosition.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/SearchInsertionPosition.kt)
> **Pattern:** lower bound · **Core page** (foundational binary search problem)

## The Problem

Given a 0-indexed **sorted** array `nums` of **distinct** integers in strictly ascending order and a `target` integer, return the index where `target` is found. If `target` is absent, return the index in the closed range $[0, n]$ where it would be inserted to preserve ascending order. The algorithm must run in $O(\log n)$ time.

- Constraints: $1 \le n \le 10^4$, $-10^4 \le nums[i], target \le 10^4$, with all elements pairwise distinct.

## Examples

```
Example 1
Input:  nums = [1, 3, 5, 6], target = 5
Output: 2
Explanation: Target 5 is present in nums at 0-based index 2 (nums[2] = 5).

Example 2
Input:  nums = [1, 3, 5, 6], target = 2
Output: 1
Explanation: Target 2 is absent. Because nums[0] = 1 < 2 < 3 = nums[1], inserting 2 at index 1 produces the sorted array [1, 2, 3, 5, 6].

Example 3
Input:  nums = [1, 3, 5, 6], target = 7
Output: 4
Explanation: Target 7 exceeds every element in nums, so it would be appended at index n = 4.

Example 4
Input:  nums = [1, 3, 5, 6], target = 0
Output: 0
Explanation: Target 0 is smaller than nums[0] = 1, so it would be prepended at index 0.
```

<figure>
<img src="../figures/ch01_search_insert_position.svg" alt="Search Insert Position diagram"/>
</figure>

## Intuition

Consider `nums = [1, 3, 5, 6]`. When `target = 2`, index `0` (`1 < 2`) is too small, while indices `1, 2, 3` (`3, 5, 6`) are all at least `2`; the first index where the array reaches or exceeds `2` is index `1`, which is the exact slot between `1` and `3`. When `target = 7`, every existing element is smaller than `7`, so the insertion slot falls one position past the last element at index `4` (`nums.size`).

A linear scan walks from index `0` to `n - 1` and stops at the first element satisfying `nums[i] >= target`, taking $O(n)$ time. Because `nums` is sorted in strictly increasing order, for any candidate index $i \in [0, n]$, the predicate $P(i) \equiv (\text{nums}[i] \ge \text{target})$ (with conceptual sentinel `nums[n] = +infinity`) is **monotone** across the index range: every index before the insertion point evaluates to `false`, and every index from the insertion point onward evaluates to `true`. In the loop, seeing `nums[mid] > target` (`P(mid)` is `true`) pulls the upper bound leftward (`end = mid`), while seeing `nums[mid] < target` (`P(mid)` is `false`) advances the lower bound rightward (`start = mid + 1`).

The required answer is therefore the **lower bound** of `target`, defined as the smallest index $i \in [0, n]$ where `nums[i] >= target`:

- If `target` is present in `nums`, the first index satisfying `nums[i] >= target` is its exact position.
- If `target` is absent from `nums`, that same index is the position of the first element strictly larger than `target`, which is the exact slot where inserting `target` preserves sorted order.

<div class="callout keyidea">
<span class="label">Key idea</span>

Extending the search domain from <code>[0, n - 1]</code> to the half-open interval <code>[0, n)</code> with a conceptual sentinel <code>nums[n] = +infinity</code> unifies lookup, prepend, interior insertion, and append into a single Template A lower-bound invariant.

</div>

At every iteration, the invariant guarantees that all indices strictly less than `start` satisfy `nums[i] < target`, while `end` satisfies `nums[end] >= target` (under the sentinel convention `nums[n] = +infinity`). When `start == end`, both boundaries converge to the exact lower bound.

The table below traces how the half-open interval `[start, end)` resolves both an interior insertion (`target = 2`) and an append past the last element (`target = 7`) on `nums = [1, 3, 5, 6]`:

| Case | Step | `start` | `end` | `mid` | `nums[mid]` | Update | Next `[start, end)` |
|---|---|---|---|---|---|---|---|
| `target = 2` | 1 | `0` | `4` | `2` | `5 > 2` | `end = 2` | `[0, 2)` |
| `target = 2` | 2 | `0` | `2` | `1` | `3 > 2` | `end = 1` | `[0, 1)` |
| `target = 2` | 3 | `0` | `1` | `0` | `1 < 2` | `start = 1` | `[1, 1)` -> return `1` |
| `target = 7` | 1 | `0` | `4` | `2` | `5 < 7` | `start = 3` | `[3, 4)` |
| `target = 7` | 2 | `3` | `4` | `3` | `6 < 7` | `start = 4` | `[4, 4)` -> return `4` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Initializing <code>end = nums.size</code> (rather than <code>nums.size - 1</code>) is mandatory so that the append index <code>n</code> belongs to the reachable convergence set. Because the loop executes only while <code>start &lt; end</code>, floor division guarantees <code>mid &lt; end &lt;= n</code>, so <code>nums[mid]</code> is always in bounds and the sentinel index <code>n</code> is never dereferenced.

</div>

## Approach 1: Linear Scan

A linear scan traverses the array from index `0` until `nums[i] >= target`, running in $O(n)$ time. Although acceptable for $n \le 10^4$, lower-bound lookup is a fundamental primitive used in binary insertion sort and ordered range structures, making the $O(\log n)$ solution the standard formulation.

## Approach 2: Lower-Bound Binary Search (Optimal)

```kotlin
/**
 * @param nums   the sorted array of distinct integers
 * @param target the value to find or insert
 * @return       the index of target if present, else the index where it would be inserted
 */
fun searchInsert(nums: IntArray, target: Int): Int {
    var start = 0
    var end = nums.size            // EXCLUSIVE upper bound: index n is the "append" sentinel

    while (start < end) {
        val mid = start + (end - start) / 2
        when {
            nums[mid] == target -> return mid
            nums[mid] > target  -> end = mid        // target would go before mid
            else                -> start = mid + 1  // target goes after mid
        }
    }
    return start
}
```

```java
public class SearchInsertPosition {
    /**
     * @param nums   the sorted array of distinct integers
     * @param target the value to find or insert
     * @return       the index of target if present, else the index where it would be inserted
     */
    public int searchInsert(int[] nums, int target) {
        int start = 0, end = nums.length;           // end is exclusive (append sentinel)

        while (start < end) {
            int mid = start + (end - start) / 2;
            if (nums[mid] == target) return mid;
            if (nums[mid] > target) end = mid;
            else start = mid + 1;
        }

        return start;
    }
}
```

```cpp
#include <vector>

class SearchInsertPosition {
public:
    /**
     * @param nums   the sorted array of distinct integers
     * @param target the value to find or insert
     * @return       the index of target if present, else the index where it would be inserted
     */
    int searchInsert(const std::vector<int>& nums, int target) {
        int start = 0, end = (int)nums.size();      // end is exclusive

        while (start < end) {
            int mid = start + (end - start) / 2;
            if (nums[mid] == target) return mid;
            if (nums[mid] > target) end = mid;
            else start = mid + 1;
        }

        return start;
    }
};
```

```python
def search_insert(nums: list[int], target: int) -> int:
    """
    @param nums:   the sorted array of distinct integers
    @param target: the value to find or insert
    @return:       the index of target if present, else the index where it would be inserted
    """
    start, end = 0, len(nums)         # end is exclusive (append sentinel)

    while start < end:
        mid = start + (end - start) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] > target:
            end = mid
        else:
            start = mid + 1

    return start
```

```rust
use std::cmp::Ordering;

impl Solution {
    /// @param nums   the sorted array of distinct integers
    /// @param target the value to find or insert
    /// @return       the index of target if present, else the index where it would be inserted
    pub fn search_insert(nums: Vec<i32>, target: i32) -> i32 {
        let (mut start, mut end) = (0usize, nums.len()); // end is exclusive

        while start < end {
            let mid = start + (end - start) / 2;
            match nums[mid].cmp(&target) {
                Ordering::Equal => return mid as i32,
                Ordering::Greater => end = mid,
                Ordering::Less => start = mid + 1,
            }
        }
        start as i32
    }
}
```

## Dry Run

**Input:** `nums = [1, 3, 5, 6]`, `target = 2`

```
start=0  end=4  mid=2  nums[2]=5 > 2 -> end=2
start=0  end=2  mid=1  nums[1]=3 > 2 -> end=1
start=0  end=1  mid=0  nums[0]=1 < 2 -> start=1
start=1  end=1  -> return 1 ✓   (between 1 and 3)
```

**Input:** `nums = [1, 3, 5, 6]`, `target = 7`

```
start=0  end=4  mid=2  nums[2]=5 < 7 -> start=3
start=3  end=4  mid=3  nums[3]=6 < 7 -> start=4
start=4  end=4  -> return 4 ✓   (append; the sentinel index was reached without ever reading out of bounds)
```

**Input:** `nums = [1, 3, 5, 6]`, `target = 0`

```
start=0  end=4  mid=2  nums[2]=5 > 0 -> end=2
start=0  end=2  mid=1  nums[1]=3 > 0 -> end=1
start=0  end=1  mid=0  nums[0]=1 > 0 -> end=0
start=0  end=0  -> return 0 ✓   (prepend)
```

The loop never dereferences `nums[end]`. Because `mid` is strictly less than `end` whenever `start < end`, the exclusive upper bound prevents out-of-bounds reads: in the append case (`target = 7`), the loop terminates with `start == end == 4` without accessing index `4`.

## Complexity

**Time.**

$$
T(n) = \lceil \log_2(n+1) \rceil = O(\log n)
$$

The `+1` inside the logarithm reflects the $n + 1$ possible insertion positions `[0, n]` (including appending after the last element), halved on every iteration.

**Space.** $O(1)$.

## Variants and Follow-Ups

- **Find First And Last Position** ([1.3](find-first-and-last-position.md)): applies two lower-bound searches (one for `>= target` and one for `> target`) using the same mechanism.
- **Kth Missing Positive Number** ([1.11](kth-missing-positive-number.md)): computes a lower bound on a derived monotone function (`arr[i] - i - 1`, representing the count of missing integers).
- **Follow-up question:** "How would the implementation change to find the *last* index where `nums[i] <= target`?" Invert the branch updates (`start = mid` when the predicate holds, biasing `mid` upward to avoid an infinite loop when `end == start + 1`). This yields the symmetric upper-bound formulation.
- **Follow-up question:** "Why does `end` never become strictly less than `start`?" Because `start < end` implies `start <= mid < end`. Setting `end = mid` preserves `start <= end`, and setting `start = mid + 1` preserves `start <= end` while guaranteeing strict progress on every iteration.
