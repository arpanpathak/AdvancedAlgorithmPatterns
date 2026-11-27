# 12.8 Combination Sum

> **Source:** [`src/main/kotlin/array/backtracking/CombinationSum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/backtracking/CombinationSum.kt)
> **Pattern:** include/exclude with repetition · **Core page**

## The Problem

Given an array of distinct positive integers `candidates` and a `target` integer, return all unique combinations of `candidates` whose elements sum to `target`. Each candidate may be selected an unlimited number of times, and element order does not distinguish combinations (`[2, 2, 3]` and `[3, 2, 2]` are considered identical).

- Constraints: $1 \le \text{candidates.length} \le 30$; $1 \le \text{target} \le 40$.

## Examples

```
Input:  candidates = [2, 3, 6, 7], target = 7
Output: [[2, 2, 3], [7]]
Explanation: Candidate 2 may be chosen multiple times, giving 2 + 2 + 3 = 7, and
             candidate 7 alone satisfies 7 = 7. No other multiset from {2, 3, 6, 7}
             sums to 7.
```

```
Input:  candidates = [2, 3, 5], target = 8
Output: [[2, 2, 2, 2], [2, 3, 3], [3, 5]]
Explanation: Three distinct multisets sum to 8: 2 + 2 + 2 + 2 = 8, 2 + 3 + 3 = 8,
             and 3 + 5 = 8. Permutations such as [3, 2, 3] are identical to [2, 3, 3]
             and are not repeated.
```

<figure>
<img src="../figures/ch12_combination_sum.svg" alt="Combination Sum diagram"/>
</figure>

## Intuition: The Subsets Template with Unbounded Inclusion

Walk through `candidates = [2, 3, 6, 7]` with `target = 7`. Starting at index `0` (value `2`), the algorithm may include `2` repeatedly: `[2]` (`remaining = 5`), `[2, 2]` (`remaining = 3`), and `[2, 2, 2]` (`remaining = 1`), where another `2` pushes `remaining` to `-1` and prunes the branch. Backtracking to `[2, 2]` (`remaining = 3`) and choosing to *exclude* `2` advances `start` permanently from `0` to `1` (value `3`), where including `3` hits `remaining = 0` and records `[2, 2, 3]`. Because `start` never moves backward to index `0`, reorderings such as `[3, 2, 2]` are never generated.

By contrast, an unconstrained search that tries every element of `candidates` at every recursion depth produces all ordered *permutations* summing to `target`, generating `[2, 2, 3]`, `[2, 3, 2]`, and `[3, 2, 2]` as distinct branches and forcing expensive post-hoc sorting and hash-set deduplication. Without a remaining-sum guard, branches also continue recursing even after exceeding `target`.

Two invariants from [12.1](subsets.md) adapt directly to unbounded repetition, where `start` is the current candidate index and `remaining` is the leftover sum needed to reach `target`:
1. **Non-decreasing index monotonicity:** On the *include* branch, the recursion keeps `start` unchanged so `candidates[start]` can be selected repeatedly; on the *exclude* branch, the recursion advances permanently to `start + 1`. Because `start` never decreases, every multiset is built in one canonical index order.
2. **Positive-sum monotonicity:** Because every candidate satisfies `candidates[start] > 0`, once `remaining < 0` holds, no further additions can restore `remaining` to `0`, so the guard `remaining > 0` prunes the branch immediately.

<div class="callout keyidea">
<span class="label">Key idea</span>

Passing `start` (unchanged) on the include branch and `start + 1` on the exclude branch allows unlimited reuse of `candidates[start]` while guaranteeing that once a candidate is bypassed, it is never revisited. This structurally eliminates permutation duplicates such as `[3, 2, 2]` without sorting or a hash set.

</div>

```
findCombinations(current, start, remaining):
    remaining == 0          -> record (a valid combination)
    remaining > 0 && start < size:
        include candidates[start]: recurse(start, remaining - candidates[start])   # same index
        removeLast
        exclude: recurse(start + 1, remaining)                                     # next index
```

For `candidates = [2, 3, 6, 7]` and `target = 7`, the state table below traces how same-index inclusion and next-index exclusion converge on `[2, 2, 3]` and `[7]`:

| Step | `start` (Value) | `current` | `remaining` | Decision | Resulting State |
|------|-----------------|-----------|-------------|----------|-----------------|
| 1 | `0` (`2`) | `[]` | `7` | Include `2` | `([2], start=0, rem=5)` |
| 2 | `0` (`2`) | `[2]` | `5` | Include `2` | `([2, 2], start=0, rem=3)` |
| 3 | `0` (`2`) | `[2, 2]` | `3` | Include `2` | `([2, 2, 2], start=0, rem=1)` -> all next < 0, prune |
| 4 | `0` (`2`) | `[2, 2]` | `3` | Exclude `2` | `([2, 2], start=1, rem=3)` |
| 5 | `1` (`3`) | `[2, 2]` | `3` | Include `3` | `([2, 2, 3], start=1, rem=0)` -> **record `[2, 2, 3]`** |
| 6 | `3` (`7`) | `[]` | `7` | Include `7` | `([7], start=3, rem=0)` -> **record `[7]`** |

<div class="callout warn">
<span class="label">Termination trap</span>

If `candidates` could contain `0` or negative values, keeping `start` unchanged on the include branch would cause infinite recursion (`remaining` would never strictly decrease). The problem's constraint that all candidates are strictly positive guarantees strict termination along every include chain.

</div>

## Approach 1: Generate All Subsets and Filter by Sum

Enumerating all multisets up to a depth bound and filtering for those summing to `target` explores many infeasible branches and produces duplicate orderings unless deduplicated.

## Approach 2: Include/Exclude Backtracking with Same-Index Recursion (Optimal)

```kotlin
class CombinationSum {
    /**
     * @param candidates distinct positive numbers (unlimited use each)
     * @param target     sum to reach
     * @return           all combinations summing to target
     */
    fun combinationSum(candidates: IntArray, target: Int): List<List<Int>> {
        val result = mutableListOf<List<Int>>()

        fun findCombinations(current: MutableList<Int>, start: Int, remaining: Int) {
            when {
                remaining == 0 -> result.add(ArrayList(current))          // valid combination
                remaining > 0 && start < candidates.size -> {
                    current.add(candidates[start])
                    findCombinations(current, start, remaining - candidates[start])  // include: same index
                    current.removeLast()
                    findCombinations(current, start + 1, remaining)                  // exclude: next index
                }
            }
        }

        findCombinations(mutableListOf(), 0, target)
        return result
    }
}
```

```java
import java.util.*;

public class CombinationSum {
    /**
     * @param candidates distinct positive numbers (unlimited use each)
     * @param target     sum to reach
     * @return           all combinations summing to target
     */
    public List<List<Integer>> combinationSum(int[] candidates, int target) {
        List<List<Integer>> result = new ArrayList<>();
        dfs(0, target, new ArrayList<>(), candidates, result);
        return result;
    }

    private void dfs(int start, int remaining, List<Integer> current,
                     int[] candidates, List<List<Integer>> result) {
        if (remaining == 0) { result.add(new ArrayList<>(current)); return; }   // valid
        if (remaining < 0 || start >= candidates.length) return;

        current.add(candidates[start]);
        dfs(start, remaining - candidates[start], current, candidates, result); // include: same index
        current.remove(current.size() - 1);
        dfs(start + 1, remaining, current, candidates, result);                 // exclude: next index
    }
}
```

```cpp
#include <vector>

class CombinationSum {
    void dfs(int start, int remaining, std::vector<int>& cur,
             std::vector<int>& candidates, std::vector<std::vector<int>>& result) {
        if (remaining == 0) { result.push_back(cur); return; }     // valid combination
        if (remaining < 0 || start >= (int)candidates.size()) return;

        cur.push_back(candidates[start]);
        dfs(start, remaining - candidates[start], cur, candidates, result);   // include: same index
        cur.pop_back();
        dfs(start + 1, remaining, cur, candidates, result);                   // exclude: next index
    }

public:
    /**
     * @param candidates distinct positive numbers (unlimited use each)
     * @param target     sum to reach
     * @return           all combinations summing to target
     */
    std::vector<std::vector<int>> combinationSum(std::vector<int>& candidates, int target) {
        std::vector<std::vector<int>> result;
        std::vector<int> cur;
        dfs(0, target, cur, candidates, result);
        return result;
    }
};
```

```python
def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
    """
    @param candidates: distinct positive numbers (unlimited use each)
    @param target:     sum to reach
    @return:           all combinations summing to target
    """
    result = []
    current = []

    def dfs(start: int, remaining: int) -> None:
        if remaining == 0:
            result.append(current[:])            # valid combination
            return
        if remaining < 0 or start >= len(candidates):
            return

        current.append(candidates[start])
        dfs(start, remaining - candidates[start])   # include: same index (repetition allowed)
        current.pop()
        dfs(start + 1, remaining)                   # exclude: next index

    dfs(0, target)
    return result
```

```rust
impl Solution {
    /// @param candidates distinct positive numbers (unlimited use each)
    /// @param target     sum to reach
    /// @return           all combinations summing to target
    pub fn combination_sum(candidates: Vec<i32>, target: i32) -> Vec<Vec<i32>> {
        let mut result = Vec::new();
        let mut current = Vec::new();

        fn dfs(start: usize, remaining: i32, candidates: &[i32],
               current: &mut Vec<i32>, result: &mut Vec<Vec<i32>>) {
            if remaining == 0 {
                result.push(current.clone());
                return;
            }
            if remaining < 0 || start >= candidates.len() {
                return;
            }

            current.push(candidates[start]);
            dfs(start, remaining - candidates[start], candidates, current, result);
            current.pop();
            dfs(start + 1, remaining, candidates, current, result);
        }

        dfs(0, target, &candidates, &mut current, &mut result);
        result
    }
}
```

## Dry Run

**Input:** `candidates = [2, 3, 6, 7]`, `target = 7`.

```
dfs([], start=0, rem=7):
  include 2: [2] rem 5.
    include 2: [2,2] rem 3.
      include 2: [2,2,2] rem 1.
        include 2: rem -1 -> dead.  exclude -> start 1:
          include 3: [2,2,2,3] rem -2 dead.  exclude -> 6, 7: dead.
      exclude 2: include 3: [2,2,3] rem 0 -> RECORD [2,2,3] ✓
        exclude 3 -> 6, 7: dead (rem < 0).
      exclude: include 6: [2,6] rem -1 dead.  include 7: [2,7] dead.
    exclude 2: include 3: [3] rem 4 -> include 3: [3,3] rem 1 -> include 3: [3,3,3] dead...
                include 6: [3,6] dead.  include 7: [3,7] dead.
              exclude 3: include 6: [6] rem 1 -> include 6: [6,6] dead.  include 7: [6,7] dead.
                            exclude 6: include 7: [7] rem 0 -> RECORD [7] ✓

result: [[2,2,3],[7]] ✓
```

The `remaining < 0` check prunes every branch that exceeds `target`. For instance, `[2, 2, 2]` with `remaining = 1` attempts to include `2`, reaches `remaining = -1`, and terminates immediately before backtracking to exclude `2` and test `3`. Because `start` never decreases, permutations such as `[3, 2, 2]` are never generated.

## Complexity

Let $n$ denote the number of elements in `candidates`, $t$ denote `target`, and $\min$ denote the smallest value in `candidates`.

**Time.** The longest include chain picks the smallest candidate at most $t / \min$ times, giving an exponential worst-case bound heavily reduced by `remaining > 0` pruning:

$$
T(n, t) = O(t^{t/\min}) \text{ worst}, \text{ pruned heavily}
$$

Each recursive branch either decreases `remaining` by at least $\min$ or advances `start` by `1`, so branches exceeding `target` terminate well before reaching the worst-case depth.

**Space.** Recursion stack depth (at most $O(t / \min) \subseteq O(t)$) plus output storage:

$$
S = O(t) + O(\text{output})
$$

The shared `current` list and call stack grow only as deep as the longest combination summing to `target`.

## Variants and Follow-Ups

- **Combination Sum II** (`array/backtracking/CombinationSum_II.kt`): Disallows element reuse and permits duplicate values in the input. Sorting the array and skipping `i` when `nums[i] == nums[i - 1] && i > start` deduplicates sibling branches, as in [12.12 Subsets II](subsets-ii.md).
- **Combination Sum III** ([12.13](combination-sum-iii.md)): Restricts combinations to exactly `k` distinct elements from `1..9`, adding a size condition to the same template.
- **Follow-up question:** Why does using the same index on inclusion and the next index on exclusion prevent duplicates? Every combination is built in non-decreasing index order: the include branch may repeat the current candidate, while the exclude branch permanently moves past it. Consequently, alternative permutations such as `[3, 2, 2]` are structurally excluded.
