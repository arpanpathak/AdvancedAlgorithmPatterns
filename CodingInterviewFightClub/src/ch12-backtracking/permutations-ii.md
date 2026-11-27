# 12.11 Permutations II

> **Source:** [`src/main/kotlin/array/Combinatorics/Permutation_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/Combinatorics/Permutation_II.kt) (+ `Permutation_II_Backtracking.kt`, `Permutation_II_NarayanPandita.kt`)
> **Pattern:** dedupe guard on [12.2](permutations.md) · **Core page**

## The Problem

Given an integer array `nums` of length `n` that **may contain duplicate values**, return **all unique permutations** of `nums` in any order. Every permutation has length `n` and uses each element with its original multiplicity; two permutations are identical if they contain the exact same value at every position `0..n - 1`, so duplicates must appear only once in the returned list.

- Constraints: $1 \le n \le 8$; values fit in `Int`.

## Examples

```
Input:  nums = [1, 1, 2]
Output: [[1, 1, 2], [1, 2, 1], [2, 1, 1]]
Explanation: Although 3 elements have 3! = 6 index orderings, the two 1s are
             indistinguishable, leaving 3! / 2! = 3 unique permutations determined by
             which of the 3 positions holds 2.
```

```
Input:  nums = [1, 2, 3]
Output: [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]
Explanation: All 3 elements are distinct, so all 3! = 6 orderings are unique (the
             duplicate-free case from 12.2).
```

<figure>
<img src="../figures/ch12_permutations_ii.svg" alt="Permutations II diagram"/>
</figure>

## Intuition: Swap Recursion with Per-Frame Duplicate Pruning

Walk through `nums = [1, 1, 2]` when filling slot `0`. Swapping index `0` (value `1`) into slot `0` leaves `[1, 2]` in the suffix and generates `[1, 1, 2]` and `[1, 2, 1]`. When the loop moves to index `1` (the second `1`), swapping it into slot `0` would leave the exact same remaining multiset `[1, 2]` and regenerate the same two permutations. Recording `1` in a local `seen` set for slot `0` skips index `1` immediately, then admits index `2` (value `2`) to build `[2, 1, 1]`.

Applying the swap template of [12.2](permutations.md) directly to an $n$-element input with repeated values such as `[1, 1, 1, 1, 2]` generates all $5! = 120$ index permutations even though only $5$ distinct permutations exist. Deduplicating at the leaves with a hash set still pays the full $O(n \cdot n!)$ cost of constructing and hashing every redundant subtree.

The structural invariant that eliminates redundant subtrees at their root is **per-slot value uniqueness**: within a single recursion frame fixing slot `index` ($0 \le \text{index} < n$), choosing any two candidate indices `i` and `j` ($\text{index} \le i, j < n$) that hold the same value `nums[i] == nums[j]` leaves the exact same multiset of remaining elements for indices `index + 1..n - 1`. Consequently, both swaps root isomorphic subtrees. In the algorithm, creating a fresh `seen` set inside each call frame and executing `if (nums[i] in seen) continue` guarantees that each distinct value is swapped into slot `index` at most once.

<div class="callout keyidea">
<span class="label">Key idea</span>

A local per-frame `seen` set prunes duplicate values at the exact slot `index` where isomorphic subtrees would diverge. Unlike a global set, a per-frame set allows the same value to appear at *different* positions in the same permutation (such as `[1, 1, 2]`) while blocking repeated placements at the *same* position.

</div>

```
fun permute(i):
    if i == n: record
    else:
        seen = empty set
        for j in i..n-1:
            if nums[j] in seen: continue     # duplicate value: same subtree already explored
            seen.add(nums[j])
            swap(i, j); permute(i+1); swap(i, j)
```

For `nums = [1, 1, 2]`, the state progression table below shows exactly which candidate swaps are admitted versus pruned by each frame's local `seen` set:

| Frame `index` | Array on Entry | Loop `i` (`nums[i]`) | Local `seen` Before | Action | Resulting Subtree |
|---------------|----------------|----------------------|---------------------|--------|-------------------|
| `0` | `[1, 1, 2]` | `0` (`1`) | `{}` | Insert `1`, `swap(0, 0)` | Recurse on `[1 \| 1, 2]` -> `[1,1,2], [1,2,1]` |
| `0` | `[1, 1, 2]` | `1` (`1`) | `{1}` | `1 in seen` -> **pruned** | Entire duplicate `[1 \| ...]` subtree skipped |
| `0` | `[1, 1, 2]` | `2` (`2`) | `{1}` | Insert `2`, `swap(0, 2)` | Recurse on `[2 \| 1, 1]` |
| `1` | `[2, 1, 1]` | `1` (`1`) | `{}` | Insert `1`, `swap(1, 1)` | Recurse `index = 2` -> record `[2, 1, 1]` |
| `1` | `[2, 1, 1]` | `2` (`1`) | `{1}` | `1 in seen` -> **pruned** | Duplicate `[2, 1, 1]` skipped |

<div class="callout warn">
<span class="label">Sorted-adjacency trap</span>

Unlike Subsets II ([12.12](subsets-ii.md)), sorting `nums` and checking `if (i > index && nums[i] == nums[i - 1])` is *not* safe with in-place swaps: swapping `nums[index]` with `nums[i]` breaks the sorted order of the suffix `nums[index + 1..n - 1]`. Swap-based recursion therefore requires a per-frame `seen` set (or an iterative Narayana-Pandita loop as in [12.10](next-permutation.md)).

</div>

The companion repository includes three implementations of this problem: `Permutation_II.kt` (Narayana-Pandita lexicographic enumeration, which sorts the array and invokes `nextPermutation` iteratively as in [12.10](next-permutation.md)), `Permutation_II_Backtracking.kt` (the swap recursion with a per-frame `seen` set shown below), and `Permutation_II_NarayanPandita.kt` (an explicit iterative generator).

## Approach 1: Generating All Permutations and Deduplicating at the End

Generating all $n!$ index permutations and inserting them into a hash set produces the correct output, but it still constructs every duplicate branch before discarding it, incurring exponential wasted work when repeated values are frequent.

## Approach 2: Swap Recursion with a Per-Frame Seen Set (Optimal)

```kotlin
class Permutation_II_Backtracking {
    private val result = mutableListOf<List<Int>>()

    /**
     * @param nums array with possible duplicates
     * @return     all unique permutations
     */
    fun permuteUnique(nums: IntArray): List<List<Int>> {
        backtrack(nums, 0)
        return result
    }

    private fun backtrack(nums: IntArray, index: Int) {
        if (index == nums.size) {
            result.add(nums.toList())
            return
        }

        val seen = mutableSetOf<Int>()          // values already placed at this slot
        for (i in index until nums.size) {
            if (nums[i] in seen) continue       // duplicate: same subtree already explored
            seen.add(nums[i])

            swap(nums, index, i)
            backtrack(nums, index + 1)
            swap(nums, index, i)                // undo
        }
    }

    private fun swap(nums: IntArray, i: Int, j: Int) {
        nums[i] = nums[j].also { nums[j] = nums[i] }
    }
}
```

```java
import java.util.*;

public class PermutationsII {
    private final List<List<Integer>> result = new ArrayList<>();

    /**
     * @param nums array with possible duplicates
     * @return     all unique permutations
     */
    public List<List<Integer>> permuteUnique(int[] nums) {
        backtrack(nums, 0);
        return result;
    }

    private void backtrack(int[] nums, int index) {
        if (index == nums.length) {
            List<Integer> perm = new ArrayList<>();

            for (int v : nums) perm.add(v);
            result.add(perm);
            return;
        }

        Set<Integer> seen = new HashSet<>();          // values already placed at this slot

        for (int i = index; i < nums.length; i++) {
            if (seen.contains(nums[i])) continue;     // duplicate subtree
            seen.add(nums[i]);

            swap(nums, index, i);
            backtrack(nums, index + 1);
            swap(nums, index, i);                     // undo
        }
    }

    private void swap(int[] nums, int i, int j) {
        int t = nums[i]; nums[i] = nums[j]; nums[j] = t;
    }
}
```

```cpp
#include <set>
#include <vector>

class PermutationsII {
    std::vector<std::vector<int>> result;

    void backtrack(std::vector<int>& nums, int index) {
        if (index == (int)nums.size()) {
            result.push_back(nums);
            return;
        }

        std::set<int> seen;                              // values already placed at this slot

        for (int i = index; i < (int)nums.size(); i++) {
            if (seen.count(nums[i])) continue;           // duplicate subtree
            seen.insert(nums[i]);

            std::swap(nums[index], nums[i]);
            backtrack(nums, index + 1);
            std::swap(nums[index], nums[i]);             // undo
        }
    }

public:
    /**
     * @param nums array with possible duplicates
     * @return     all unique permutations
     */
    std::vector<std::vector<int>> permuteUnique(std::vector<int>& nums) {
        backtrack(nums, 0);
        return result;
    }
};
```

```python
def permute_unique(nums: list[int]) -> list[list[int]]:
    """
    @param nums: array with possible duplicates
    @return:     all unique permutations
    """
    result = []

    def backtrack(index: int) -> None:
        if index == len(nums):
            result.append(nums[:])
            return

        seen = set()                            # values already placed at this slot

        for i in range(index, len(nums)):
            if nums[i] in seen:
                continue                        # duplicate subtree
            seen.add(nums[i])

            nums[index], nums[i] = nums[i], nums[index]
            backtrack(index + 1)
            nums[index], nums[i] = nums[i], nums[index]   # undo

    backtrack(0)
    return result
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param nums array with possible duplicates
    /// @return     all unique permutations
    pub fn permute_unique(mut nums: Vec<i32>) -> Vec<Vec<i32>> {
        let mut result = Vec::new();

        fn backtrack(nums: &mut Vec<i32>, index: usize, result: &mut Vec<Vec<i32>>) {
            if index == nums.len() {
                result.push(nums.clone());
                return;
            }

            let mut seen: HashSet<i32> = HashSet::new();   // values already placed at this slot

            for i in index..nums.len() {
                if !seen.insert(nums[i]) { continue; }     // duplicate subtree

                nums.swap(index, i);
                backtrack(nums, index + 1, result);
                nums.swap(index, i);                       // undo
            }
        }

        backtrack(&mut nums, 0, &mut result);
        result
    }
}
```

## Dry run

**Input:** `nums = [1,1,2]`.

```
backtrack(0): seen={}.  i=0: nums[0]=1 not in seen -> add 1.  swap(0,0).  backtrack(1).
  backtrack(1): seen={}.  i=1: nums[1]=1 -> add.  swap(1,1).  backtrack(2).
    backtrack(2): index == 3 -> record [1,1,2] ✓.  undo.
    i=2: nums[2]=2 -> add.  swap(1,2) -> [1,2,1].  backtrack(2) -> record [1,2,1] ✓.  undo -> [1,1,2].
  undo -> [1,1,2].
backtrack(0): i=1: nums[1]=1 IS in seen -> SKIP (no [2,1,1]-from-this-frame duplicates).
            i=2: nums[2]=2 -> add.  swap(0,2) -> [2,1,1].  backtrack(1).
  backtrack(1): seen={}.  i=1: 1 -> add.  swap(1,1).  backtrack(2) -> record [2,1,1] ✓.
                i=2: 1 in seen -> SKIP.   (the duplicate 1 in slot 1 is pruned)
  undo -> [1,1,2].

Output: [[1,1,2],[1,2,1],[2,1,1]] ✓
```

The per-frame `seen` set prevents two duplicate subtrees in this execution: at `backtrack(0)` when `i = 1`, the second `1` would re-explore the entire `[1, ...]` subtree and is skipped; at `backtrack(1)` when `i = 2` inside the `[2, ...]` branch, the second `1` would duplicate `[2, 1, 1]` and is skipped. Each skipped branch corresponds to placing an identical value into the same slot, while distinct values continue to branch normally.

## Complexity

Let $n$ denote the number of elements in `nums`.

**Time.** Generating each unique permutation requires $O(n)$ work to copy `nums` at the leaf and perform swap checks:

$$
T(n) = O(n! \cdot n) \text{ over distinct permutations}
$$

In the worst case (all $n$ elements distinct), the tree reaches $n!$ leaves and copies a length-$n$ list at each leaf; repeated values reduce the visited tree to the multinomial count of unique permutations.

**Space.** Excluding the output list, the recursion stack depth is $O(n)$ (with up to $O(n^2)$ total entries across active per-frame `seen` sets along one root-to-leaf path):

$$
S(n) = O(n)
$$

The recursion depth tracks one frame per array slot from `index = 0` to `n`.

## Variants and Follow-Ups

This problem extends **Permutations** ([12.2](permutations.md)), which provides the duplicate-free swap template. **Next Permutation** ([12.10](next-permutation.md)) offers an iterative alternative: sorting the input and repeatedly invoking the lexicographic successor generates all unique permutations without recursion, which is the exact strategy used in `Permutation_II_NarayanPandita.kt`. In the subsets and combinations family, **Subsets II** ([12.12](subsets-ii.md)) and **Combination Sum II** (`array/backtracking/CombinationSum_II.kt`) achieve the analogous structural deduplication by sorting and skipping adjacent equal siblings.

A frequent design question concerns why a per-frame set is used instead of a single global set. The uniqueness invariant of the swap template is strictly local to a given slot: a frame at depth `index` must ensure that it does not place the same value into position `index` twice. A global set would erroneously prevent the same value from appearing in different positions within the same permutation, such as the two occurrences of `1` in `[1, 1, 2]`.
