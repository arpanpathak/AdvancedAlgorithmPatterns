# 12.12 Subsets II

> **Source**: [`src/main/kotlin/array/Combinatorics/Subsets_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/Combinatorics/Subsets_II.kt)
> **Pattern**: sorted skip-duplicates subset · **Core page**

## The Problem

Given an integer array `nums` of length `n` that **may contain duplicate values**, return all **distinct** subsets (the unique power set) in any order. Each subset is an unordered multiset drawn from `nums` where each value appears at most as many times as it appears in `nums`. Subsets with identical elements and multiplicities must appear only once in the output.

- Constraints: $1 \le n \le 15$; $-10 \le \text{nums}[i] \le 10$.

## Examples

```
Input:  nums = [1, 2, 2]
Output: [[], [1], [1, 2], [1, 2, 2], [2], [2, 2]]
Explanation: Value 1 can be included 0 or 1 times (2 choices) and value 2 can be
             included 0, 1, or 2 times (3 choices), yielding 2 * 3 = 6 distinct
             subsets. Selecting indices {0, 1} and {0, 2} both yield [1, 2], which is
             emitted once.
```

```
Input:  nums = [0]
Output: [[], [0]]
Explanation: A 1-element array has 2 distinct subsets: the empty subset [] and [0].
```

<figure>
<img src="../figures/ch12_subsets_ii.svg" alt="Subsets II diagram"/>
</figure>

## Intuition: Sorted Backtracking with Sibling Duplicate Skipping

Consider `nums = [1, 2, 2]` after sorting so equal values sit adjacent at indices `1` and `2`. At the root frame (`start = 0`), choosing `1` (`i = 0`) leads into `backtrack(1)` where picking the first `2` (`i = 1`) and then recursing into `backtrack(2)` to pick the second `2` (`i = 2`) builds `[1, 2, 2]`. Once `backtrack(2)` unwinds back to `backtrack(1)`, the loop advances to `i = 2` (the second `2`); choosing it in that *same* frame would build a duplicate `[1, 2]`, so that sibling branch must be skipped.

Applying the distinct-element template of [12.1](subsets.md) directly to an input of length $n$ with duplicates generates `[1, 2]` twice (once using index `1`, once using index `2`) and `[2]` twice. Sorting every generated subset and inserting it into a hash set corrects the output, yet it still explores every redundant exponential subtree and pays $O(n \log n)$ sorting and hashing overhead per duplicate subset.

The structural invariant that eliminates duplicate subsets *during* traversal is **sorted sibling-only skipping**:
1. Sort `nums` ascending in $O(n \log n)$ time so all equal values occupy contiguous runs.
2. Within recursion frame `start` (the first eligible index at the current depth), skip candidate index `i` whenever:

$$
i > \text{start} \quad \land \quad \text{nums}[i - 1] = \text{nums}[i]
$$

In the algorithm, `i == start` allows a child frame to extend the current subset with another copy of the same value (preserving `[1, 2, 2]`), while `i > start` detects that the immediately preceding sibling iteration already explored every subset starting with `nums[i]` at this depth and skips `i` via `continue`.

<div class="callout keyidea">
<span class="label">Key idea</span>

The condition `i > start` distinguishes *child* extensions from *sibling* duplicates. When `i == start`, `nums[start]` is allowed even if `nums[start] == nums[start - 1]` (selected by a parent frame), so multi-copy subsets such as `[1, 2, 2]` are preserved. When `i > start`, the previous iteration in the *same* frame already explored the entire subtree beginning with that value, so skipping `i` prunes the duplicate branch completely.

</div>

```kotlin
fun backtrack(start: Int) {
    result.add(current.toList())

    for (i in start until nums.size) {
        if (i > start && nums[i - 1] == nums[i]) continue    // skip duplicates at this level

        current.add(nums[i])
        backtrack(i + 1)
        current.removeLast()
    }
}
```

For sorted `nums = [1, 2, 2]`, the state table below illustrates how `i == start` admits `[1, 2, 2]` while `i > start` prunes the duplicate `[2]`:

| Frame `start` | Recorded `current` | Loop `i` (`nums[i]`) | `i > start && nums[i-1] == nums[i]` | Action |
|---------------|--------------------|----------------------|-------------------------------------|--------|
| `0` | `[]` | `0` (`1`) | `false` (`i == start`) | Choose `1` -> `backtrack(1)` |
| `1` | `[1]` | `1` (`2`) | `false` (`i == start`) | Choose `2` -> `backtrack(2)` |
| `2` | `[1, 2]` | `2` (`2`) | `false` (`i == start`, parent picked `2`) | Choose `2` -> `backtrack(3)` records `[1, 2, 2]` |
| `1` | (already recorded) | `2` (`2`) | `true` (`2 > 1 && 2 == 2`) | **Pruned** (prevents second `[1, 2]`) |
| `0` | (already recorded) | `1` (`2`) | `false` (`1 != 2`) | Choose `2` -> `backtrack(2)` records `[2]`, `[2, 2]` |
| `0` | (already recorded) | `2` (`2`) | `true` (`2 > 0 && 2 == 2`) | **Pruned** (prevents second `[2]`) |

<div class="callout warn">
<span class="label">Guard-order trap</span>

Writing `i > 0` instead of `i > start` suppresses *every* second occurrence of a duplicate value across the entire recursion tree, erroneously omitting `[1, 2, 2]` and `[2, 2]`. Likewise, omitting `nums.sort()` before recursing breaks the contiguity invariant on unsorted inputs such as `[2, 1, 2]`.

</div>

## Approach 1: Set-Based Deduplication

Generating all $2^n$ index-based subsets and inserting each sorted subset into a hash set yields the correct unique collection, but it constructs and hashes every redundant branch instead of pruning duplicate subtrees structurally.

## Approach 2: Sorted Sibling-Skip Backtracking (Optimal)

```kotlin
class Subsets_II {
    /**
     * @param nums array with possible duplicates
     * @return     all distinct subsets
     */
    fun subsetsWithDup(nums: IntArray): List<List<Int>> {
        val result = mutableListOf<List<Int>>()
        val current = mutableListOf<Int>()
        nums.sort()

        fun backtrack(start: Int) {
            result.add(current.toList())

            for (i in start until nums.size) {
                if (i > start && nums[i - 1] == nums[i]) continue

                current.add(nums[i])
                backtrack(i + 1)
                current.removeLast()
            }
        }

        backtrack(0)
        return result
    }
}
```

```java
import java.util.*;

public class SubsetsII {
    /**
     * @param nums array with possible duplicates
     * @return     all distinct subsets
     */
    public List<List<Integer>> subsetsWithDup(int[] nums) {
        Arrays.sort(nums);
        List<List<Integer>> result = new ArrayList<>();

        backtrack(result, new ArrayList<>(), nums, 0);
        return result;
    }

    private void backtrack(List<List<Integer>> result, List<Integer> cur,
                           int[] nums, int start) {
        result.add(new ArrayList<>(cur));

        for (int i = start; i < nums.length; i++) {
            if (i > start && nums[i] == nums[i - 1]) continue;

            cur.add(nums[i]);
            backtrack(result, cur, nums, i + 1);
            cur.remove(cur.size() - 1);
        }
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class SubsetsII {
public:
    /**
     * @param nums array with possible duplicates
     * @return     all distinct subsets
     */
    std::vector<std::vector<int>> subsetsWithDup(std::vector<int>& nums) {
        std::sort(nums.begin(), nums.end());
        std::vector<std::vector<int>> result;

        std::vector<int> cur;
        std::function<void(int)> backtrack = [&](int start) {
            result.push_back(cur);

            for (int i = start; i < (int)nums.size(); i++) {
                if (i > start && nums[i] == nums[i - 1]) continue;

                cur.push_back(nums[i]);
                backtrack(i + 1);
                cur.pop_back();
            }
        };

        backtrack(0);
        return result;
    }
};
```

```python
def subsets_with_dup(nums: list[int]) -> list[list[int]]:
    """
    @param nums: array with possible duplicates
    @return:     all distinct subsets
    """
    nums.sort()
    result = []

    def backtrack(start: int, current: list[int]) -> None:
        result.append(current[:])

        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i - 1]:
                continue

            current.append(nums[i])
            backtrack(i + 1, current)
            current.pop()

    backtrack(0, [])
    return result
```

```rust
impl Solution {
    /// @param nums array with possible duplicates
    /// @return     all distinct subsets
    pub fn subsets_with_dup(mut nums: Vec<i32>) -> Vec<Vec<i32>> {
        nums.sort_unstable();
        let mut result = Vec::new();

        fn backtrack(nums: &Vec<i32>, start: usize, cur: &mut Vec<i32>, result: &mut Vec<Vec<i32>>) {
            result.push(cur.clone());

            for i in start..nums.len() {
                if i > start && nums[i] == nums[i - 1] { continue; }

                cur.push(nums[i]);
                backtrack(nums, i + 1, cur, result);
                cur.pop();
            }
        }

        backtrack(&nums, 0, &mut Vec::new(), &mut result);
        result
    }
}
```

## Dry run

**Input:** `nums = [1,2,2]` (sorted).

```
backtrack(0): add [].  i=0 (1): take 1 -> backtrack(1): add [1].
    i=1 (2): take -> backtrack(2): add [1,2].  i=2 (2): i>1 && 2==2 -> skip.
    i=2 (2): i>1 && 2==2 -> skip.
  i=1 (2): take 2 -> backtrack(2): add [2].  i=2: skip.
  i=2 (2): i>0 && 2==2? nums[1]==nums[2] and i=2>0 -> SKIP.  (avoids the duplicate [2])
Output: [[],[1],[1,2],[2],[2,2]] ✓
```

## Complexity

Let $n$ denote the number of elements in `nums`.

**Time.** Sorting takes $O(n \log n)$, and in the worst case (when all $n$ elements are distinct) there are $2^n$ subsets copied in $O(n)$ time each:

$$
T(n) = O(n \cdot 2^n)
$$

Sorting is dominated by cloning up to $2^n$ subsets of length at most $n$ into `result`.

**Space.** Accounting for the recursion stack ($O(n)$) and the output collection:

$$
S(n) = O(n \cdot 2^n)
$$

Excluding the returned list of subsets, auxiliary space for the call stack and `current` buffer is $O(n)$.

## Variants and Follow-Ups

This problem directly extends **Subsets** ([12.1](subsets.md)), which handles distinct elements without sorting or sibling pruning. **Combination Sum II** applies the identical sorted sibling-skip rule in the context of target-sum combinations.

Sorting makes the skip condition exact because it groups all equal values into contiguous runs. Within any recursion frame starting at `start`, the adjacency check `nums[i - 1] == nums[i]` combined with `i > start` detects precisely when a value has already been branched upon at that depth, ensuring that the first occurrence explores all multiplicities while later sibling occurrences are pruned without losing any valid subset.
