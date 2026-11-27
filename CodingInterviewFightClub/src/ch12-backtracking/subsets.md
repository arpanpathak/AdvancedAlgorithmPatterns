# 12.1 Subsets

> **Source:** [`src/main/kotlin/array/Combinatorics/Subsets.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/Combinatorics/Subsets.kt)
> **Pattern:** positional include/exclude · **Core page**

## The Problem

Given an array `nums` of `n` **distinct** integers, return **all possible subsets** (the power set) in any order. A subset may contain anywhere from `0` elements (the empty subset `[]`) to all `n` elements of `nums`, and element order does not distinguish subsets (`[1, 2]` and `[2, 1]` are identical). Because each distinct element is independently included or excluded, the output contains exactly $2^n$ subsets with no duplicates.

- Constraints: $1 \le n \le 10$; all elements of `nums` are distinct.

## Examples

```
Input:  nums = [1, 2, 3]
Output: [[], [1], [2], [1, 2], [3], [1, 3], [2, 3], [1, 2, 3]]
Explanation: With 3 distinct elements there are 2^3 = 8 subsets: 1 of size 0 ([]),
             3 of size 1 ([1], [2], [3]), 3 of size 2 ([1, 2], [1, 3], [2, 3]), and
             1 of size 3 ([1, 2, 3]).
```

```
Input:  nums = [0]
Output: [[], [0]]
Explanation: With 1 element there are 2^1 = 2 subsets: the empty subset [] and [0].
```

<figure>
<img src="../figures/ch12_subsets.svg" alt="Subsets diagram"/>
</figure>

## Intuition: Positional Include/Exclude Decisions

Picture building every subset of `nums = [1, 2, 3]` with one shared buffer `currentSubset`. Starting from `[]`, the algorithm records `[]`, appends `1` to record `[1]`, appends `2` to record `[1, 2]`, and appends `3` to record `[1, 2, 3]`. Unwinding pops `3` and `2`, then tries `3` after `1` to record `[1, 3]`, and finally pops `1` to explore subsets starting at `2` (`[2]`, `[2, 3]`) and `3` (`[3]`). Because choices always move strictly to the right in `nums`, unordered duplicates such as `[2, 1]` are never constructed.

By contrast, a brute-force enumeration that generates all ordered sequences of length $0$ through $n$ (where $n = \text{nums.size}$) and deduplicates them using a set performs $O(n!)$ work, spending most of its effort discarding equivalent reorderings such as `[1, 2]` and `[2, 1]`. Even an iterative bitmask loop over `0..(1 shl n) - 1` works for unconstrained power sets, yet it cannot prune infeasible branches early when subset problems add sum, cardinality, or duplicate constraints.

The structural invariant that unlocks optimal backtracking is **canonical index monotonicity**: for an array of length $n$, every subset of size $k$ ($0 \le k \le n$) corresponds to a unique strictly increasing sequence of chosen array indices $i_1, i_2, \dots, i_k$ satisfying:

$$
0 \le i_1 < i_2 < \dots < i_k < n
$$

In the algorithm, this inequality is enforced directly by the cursor `start`: after choosing `nums[i]`, the recursive call `backtrack(i + 1)` restricts all subsequent picks to indices strictly greater than `i`, guaranteeing that each of the $2^n$ subsets is visited along exactly one root-to-node path.

<div class="callout keyidea">
<span class="label">Key idea</span>

In positional subset backtracking, *every* recursion node (not only leaves) represents a complete valid subset of cardinality between $0$ and $n$. Advancing the loop lower bound to `i + 1` enforces strictly increasing index order, preventing duplicate reorderings structurally without a hash set.

</div>

```
backtrack(start):
    record the current subset (complete at every node)
    for i in start..n-1:
        add nums[i]
        backtrack(i + 1)      # all subsets that include nums[i]
        remove nums[i]        # undo, then try including nums[i+1] instead
```

For `nums = [1, 2, 3]`, the intermediate state transitions along the first six recursion frames show how the shared buffer `currentSubset` expands and contracts in lockstep with the `start` cursor:

| Step | Call Frame | Recorded Subset | Next Choice `i` | Buffer After Choose | Buffer After Undo |
|------|------------|-----------------|-----------------|---------------------|-------------------|
| 1 | `backtrack(0)` | `[]` | `i = 0` (`1`) | `[1]` | `[]` |
| 2 | `backtrack(1)` | `[1]` | `i = 1` (`2`) | `[1, 2]` | `[1]` |
| 3 | `backtrack(2)` | `[1, 2]` | `i = 2` (`3`) | `[1, 2, 3]` | `[1, 2]` |
| 4 | `backtrack(3)` | `[1, 2, 3]` | loop empty | `[1, 2, 3]` | returns |
| 5 | `backtrack(1)` | (already recorded) | `i = 2` (`3`) | `[1, 3]` | `[1]` |
| 6 | `backtrack(0)` | (already recorded) | `i = 1` (`2`) | `[2]` | `[]` |

<div class="callout warn">
<span class="label">Boundary trap</span>

Passing `start + 1` instead of `i + 1` to the recursive call breaks canonical monotonicity whenever `i > start`, allowing earlier elements to be re-selected and producing duplicate subsets such as `[2, 2]` and `[2, 3, 2]`. Likewise, omitting `removeAt(currentSubset.size - 1)` corrupts the shared mutable buffer for every subsequent sibling branch.

</div>

## Approach 1: Iterative Doubling

An iterative alternative initializes the result with `[[]]` and, for each element in `nums`, appends a copy of every existing subset extended by that element. This approach achieves the same $O(n \cdot 2^n)$ complexity, whereas positional backtracking generalizes directly to constrained subset, combination, and partitioning problems.

## Approach 2: Positional Backtracking (Optimal)

```kotlin
class Subsets {
    /**
     * @param nums array of distinct integers
     * @return     every subset of nums (the power set)
     */
    fun subsets(nums: IntArray): List<List<Int>> {
        val result = mutableListOf<List<Int>>()
        val currentSubset = mutableListOf<Int>()

        fun backtrack(start: Int) {
            result.add(ArrayList(currentSubset))     // record this node: it IS a subset

            for (i in start until nums.size) {
                currentSubset.add(nums[i])           // include nums[i]
                backtrack(i + 1)                     // all subsets containing it
                currentSubset.removeAt(currentSubset.size - 1)   // undo
            }
        }

        backtrack(0)
        return result
    }
}
```

```java
import java.util.*;

public class Subsets {
    /**
     * @param nums array of distinct integers
     * @return     every subset of nums (the power set)
     */
    public List<List<Integer>> subsets(int[] nums) {
        List<List<Integer>> result = new ArrayList<>();
        backtrack(0, nums, new ArrayList<>(), result);
        return result;
    }

    private void backtrack(int start, int[] nums, List<Integer> current, List<List<Integer>> result) {
        result.add(new ArrayList<>(current));        // record this node: it IS a subset

        for (int i = start; i < nums.length; i++) {
            current.add(nums[i]);                    // include nums[i]
            backtrack(i + 1, nums, current, result);
            current.remove(current.size() - 1);      // undo
        }
    }
}
```

```cpp
#include <vector>

class Subsets {
    void backtrack(int start, std::vector<int>& nums, std::vector<int>& cur,
                   std::vector<std::vector<int>>& result) {
        result.push_back(cur);                       // record this node: it IS a subset

        for (int i = start; i < (int)nums.size(); i++) {
            cur.push_back(nums[i]);                  // include nums[i]
            backtrack(i + 1, nums, cur, result);
            cur.pop_back();                          // undo
        }
    }

public:
    /**
     * @param nums array of distinct integers
     * @return     every subset of nums (the power set)
     */
    std::vector<std::vector<int>> subsets(std::vector<int>& nums) {
        std::vector<std::vector<int>> result;
        std::vector<int> cur;
        backtrack(0, nums, cur, result);
        return result;
    }
};
```

```python
def subsets(nums: list[int]) -> list[list[int]]:
    """
    @param nums: array of distinct integers
    @return:     every subset of nums (the power set)
    """
    result = []
    current = []

    def backtrack(start: int) -> None:
        result.append(current[:])              # record this node: it IS a subset

        for i in range(start, len(nums)):
            current.append(nums[i])            # include nums[i]
            backtrack(i + 1)
            current.pop()                      # undo

    backtrack(0)
    return result
```

```rust
impl Solution {
    /// @param nums array of distinct integers
    /// @return     every subset of nums (the power set)
    pub fn subsets(nums: Vec<i32>) -> Vec<Vec<i32>> {
        let mut result = Vec::new();
        let mut current = Vec::new();

        fn backtrack(start: usize, nums: &Vec<i32>, current: &mut Vec<i32>, result: &mut Vec<Vec<i32>>) {
            result.push(current.clone());      // record this node: it IS a subset

            for i in start..nums.len() {
                current.push(nums[i]);         // include nums[i]
                backtrack(i + 1, nums, current, result);
                current.pop();                 // undo
            }
        }

        backtrack(0, &nums, &mut current, &mut result);
        result
    }
}
```

## Dry run

**Input:** `nums = [1,2]`.

```
backtrack(0): record [].
  i=0: add 1 -> [1].  backtrack(1): record [1].
    i=1: add 2 -> [1,2].  backtrack(2): record [1,2].
      i=2 loop empty.  return.
    remove 2 -> [1].  loop ends.  return.
  remove 1 -> [].  loop ends.
  i=1: add 2 -> [2].  backtrack(2): record [2].
    i=2 loop empty.  return.
  remove 2 -> [].  loop ends.

result: [[], [1], [1,2], [2]] ✓  (all 4 subsets)
```

The `i + 1` index rule prevents `[2, 1]` from ever being generated: once `1` at index `0` is selected, only indices strictly greater than `0` remain eligible, so `2` can follow `1`, whereas `1` can never follow `2`. Every subset is constructed in strictly increasing index order exactly once.

## Complexity

Let $n$ denote the number of elements in `nums`.

**Time.** There are $2^n$ subsets, and copying `currentSubset` into `result` at record time takes up to $O(n)$ work per node:

$$
T(n) = O(n \cdot 2^n)
$$

This product reflects visiting $2^n$ recursion frames and cloning a buffer of length at most $n$ in each frame.

**Space.** Accounting for the recursion stack ($O(n)$) and the stored power set:

$$
S(n) = O(n \cdot 2^n)
$$

Excluding the returned output list, auxiliary memory for the recursion stack and shared `currentSubset` buffer is $O(n)$.

## Variants and Follow-Ups

This positional template serves as the foundation for several related combinatorial problems. **Subsets II** ([12.12](subsets-ii.md), [`src/main/kotlin/array/Combinatorics/Subsets_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/Combinatorics/Subsets_II.kt)) handles duplicate inputs by sorting `nums` and skipping any candidate `i` where `i > start` and `nums[i] == nums[i - 1]`. **Combinations** ([`src/main/kotlin/array/Combinatorics/Combinations.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/Combinatorics/Combinations.kt)) restricts the output to subsets of a fixed cardinality `k`, adding a `size == k` guard before recording. **Permutations** ([12.2](permutations.md)) shifts from unordered subsets to fixed-length orderings, moving the record step from every internal node to the leaves and replacing list append with an in-place swap.

The contrast between recording at every node for subsets and recording only at leaves for permutations reflects the structural definition of the output: a subset may have any cardinality from $0$ to $n$ (so every prefix of the decision path is valid), whereas a permutation is complete only when all $n$ positions are fixed.
