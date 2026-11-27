# 12.2 Permutations

> **Source:** [`src/main/kotlin/array/Combinatorics/Permutations.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/Combinatorics/Permutations.kt)
> **Pattern:** swap-based · **Core page**

## The Problem

Given an array `nums` of `n` **distinct** integers, return **all possible permutations** (all distinct linear orderings of the `n` elements) in any order. Each permutation has length `n` and uses every element of `nums` exactly once, producing $n!$ permutations in total.

- Constraints: $1 \le n \le 6$; all elements of `nums` are distinct.

## Examples

```
Input:  nums = [1, 2, 3]
Output: [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]
Explanation: With 3 distinct integers there are 3! = 6 orderings: 2 starting with 1
             ([1, 2, 3], [1, 3, 2]), 2 starting with 2 ([2, 1, 3], [2, 3, 1]), and 2
             starting with 3 ([3, 1, 2], [3, 2, 1]).
```

```
Input:  nums = [0, 1]
Output: [[0, 1], [1, 0]]
Explanation: With 2 distinct integers there are 2! = 2 orderings: [0, 1] and [1, 0].
```

<figure>
<img src="../figures/ch12_permutations.svg" alt="Permutations diagram"/>
</figure>

## Intuition: Fixing One Position at a Time via In-Place Swaps

Start with `nums = [1, 2, 3]` and imagine filling index `0` first. Any of the three elements can occupy index `0`: swapping index `0` with `0` keeps `[1 | 2, 3]`, swapping `0` with `1` yields `[2 | 1, 3]`, and swapping `0` with `2` yields `[3 | 2, 1]`. Once `2` is locked into index `0`, only the remaining suffix `[1, 3]` is swapped to fill index `1`, producing `[2, 1, 3]` and `[2, 3, 1]`; reversing the swap restores `[1, 2, 3]` before index `0` tries `3`.

For an input of length $n$, a direct baseline generates all $n^n$ length-$n$ tuples over `nums` and filters out tuples with repeated elements; even at $n = 6$, that baseline inspects $6^6 = 46{,}656$ tuples to retain only $6! = 720$ valid permutations. A second baseline maintains a separate `path` list and a `used: BooleanArray`, scanning all $n$ elements at every depth to locate unused candidates.

The structural invariant that eliminates auxiliary membership tracking is **in-place prefix/suffix partitioning**. At recursion depth `start` (the index currently being fixed, $0 \le \text{start} < n$), the input array `nums` is partitioned into two disjoint contiguous regions:
- `nums[0..start - 1]` holds the elements already fixed in the current prefix.
- `nums[start..n - 1]` holds the exact set of elements still available.

In the algorithm, the loop iterates candidate index `i` from `start` to `n - 1`, swaps `nums[start]` with `nums[i]` to move `nums[i]` into the fixed prefix, recurses on `start + 1` to shrink the available suffix by one, and swaps them back on return to restore the partition.

<div class="callout keyidea">
<span class="label">Key idea</span>

In swap-based permutation backtracking, the index `start` serves as the boundary between fixed prefix elements and remaining candidates. Swapping `nums[start]` with `nums[i]` before recursing and swapping them back upon return is an exact, reversible choice operator that requires $O(1)$ extra state beyond the recursion stack.

</div>

```
permute(start):
    if start == last index: record the whole array (one permutation) and return
    for i in start..last:
        swap(nums[start], nums[i])     # nums[i] occupies position start
        permute(start + 1)             # fix the remaining suffix
        swap(nums[start], nums[i])     # undo (the backtrack)
```

Tracing `nums = [1, 2, 3]` through the first branch (`start = 0, i = 0`) and the transition to the second top-level branch (`start = 0, i = 1`) illustrates how the prefix/suffix boundary evolves:

| Depth `start` | Fixed Prefix | Available Suffix | Loop `i` | Swap Applied | Array After Swap | Action |
|---------------|--------------|------------------|----------|--------------|------------------|--------|
| `0` | `[]` | `[1, 2, 3]` | `0` | `swap(0, 0)` | `[1, 2, 3]` | recurse `start = 1` |
| `1` | `[1]` | `[2, 3]` | `1` | `swap(1, 1)` | `[1, 2, 3]` | recurse `start = 2` -> record `[1, 2, 3]` |
| `1` | `[1]` | `[2, 3]` | `2` | `swap(1, 2)` | `[1, 3, 2]` | recurse `start = 2` -> record `[1, 3, 2]`, then undo |
| `0` | `[]` | `[1, 2, 3]` | `1` | `swap(0, 1)` | `[2, 1, 3]` | recurse `start = 1` |
| `1` | `[2]` | `[1, 3]` | `1` | `swap(1, 1)` | `[2, 1, 3]` | recurse `start = 2` -> record `[2, 1, 3]` |
| `1` | `[2]` | `[1, 3]` | `2` | `swap(1, 2)` | `[2, 3, 1]` | recurse `start = 2` -> record `[2, 3, 1]`, then undo |

<div class="callout warn">
<span class="label">Boundary trap</span>

Recording must occur only at the leaves (`start == lastIndex`) using a snapshot copy (`nums.copyOf().toList()`). Appending a reference to `nums` without copying would cause all $n!$ entries in `result` to point to the same array, which returns to its original state after the final undo swap.

</div>

## Approach 1: Path Building with a Used-Element Array

An alternative formulation maintains a separate `path` list alongside a `used: BooleanArray`, attempting every unused element at each position. This method achieves the same $O(n \cdot n!)$ time complexity and is straightforward to read, though it requires auxiliary membership tracking in addition to the output copies. The in-place swap formulation avoids that extra state.

## Approach 2: Swap-Based Backtracking (Optimal)

```kotlin
class Permutations {
    /**
     * @param nums array of distinct integers
     * @return     every permutation of nums
     */
    fun permute(nums: IntArray): List<List<Int>> {
        val result = mutableListOf<List<Int>>()

        fun permute(nums: IntArray, start: Int) {
            if (start == nums.lastIndex) {                 // one element left: a complete permutation
                result.add(nums.copyOf().toList())
                return
            }

            for (i in start..nums.lastIndex) {
                nums[start] = nums[i].also { nums[i] = nums[start] }   // swap: choose for position start
                permute(nums, start + 1)                               // fix the rest
                nums[start] = nums[i].also { nums[i] = nums[start] }   // swap back: undo
            }
        }

        permute(nums, 0)
        return result
    }
}
```

```java
import java.util.*;

public class Permutations {
    /**
     * @param nums array of distinct integers
     * @return     every permutation of nums
     */
    public List<List<Integer>> permute(int[] nums) {
        List<List<Integer>> result = new ArrayList<>();
        backtrack(0, nums, result);
        return result;
    }

    private void backtrack(int start, int[] nums, List<List<Integer>> result) {
        if (start == nums.length - 1) {                    // one element left: complete
            List<Integer> perm = new ArrayList<>();

            for (int x : nums) perm.add(x);
            result.add(perm);
            return;
        }

        for (int i = start; i < nums.length; i++) {
            swap(nums, start, i);                          // choose for position start
            backtrack(start + 1, nums, result);            // fix the rest
            swap(nums, start, i);                          // swap back: undo
        }
    }

    private void swap(int[] nums, int i, int j) {
        int tmp = nums[i]; nums[i] = nums[j]; nums[j] = tmp;
    }
}
```

```cpp
#include <vector>

class Permutations {
    void backtrack(int start, std::vector<int>& nums, std::vector<std::vector<int>>& result) {
        if (start == (int)nums.size() - 1) {               // one element left: complete
            result.push_back(nums);
            return;
        }

        for (int i = start; i < (int)nums.size(); i++) {
            std::swap(nums[start], nums[i]);               // choose for position start
            backtrack(start + 1, nums, result);            // fix the rest
            std::swap(nums[start], nums[i]);               // swap back: undo
        }
    }

public:
    /**
     * @param nums array of distinct integers
     * @return     every permutation of nums
     */
    std::vector<std::vector<int>> permute(std::vector<int>& nums) {
        std::vector<std::vector<int>> result;
        backtrack(0, nums, result);
        return result;
    }
};
```

```python
def permute(nums: list[int]) -> list[list[int]]:
    """
    @param nums: array of distinct integers
    @return:     every permutation of nums
    """
    result = []

    def backtrack(start: int) -> None:
        if start == len(nums) - 1:           # one element left: a complete permutation
            result.append(nums[:])
            return

        for i in range(start, len(nums)):
            nums[start], nums[i] = nums[i], nums[start]   # swap: choose for position start
            backtrack(start + 1)                          # fix the rest
            nums[start], nums[i] = nums[i], nums[start]   # swap back: undo

    backtrack(0)
    return result
```

```rust
impl Solution {
    /// @param nums array of distinct integers
    /// @return     every permutation of nums
    pub fn permute(nums: Vec<i32>) -> Vec<Vec<i32>> {
        let mut nums = nums;
        let mut result = Vec::new();

        fn backtrack(start: usize, nums: &mut Vec<i32>, result: &mut Vec<Vec<i32>>) {
            if start == nums.len() - 1 {               // one element left: a complete permutation
                result.push(nums.clone());
                return;
            }

            for i in start..nums.len() {
                nums.swap(start, i);                   // swap: choose for position start
                backtrack(start + 1, nums, result);    // fix the rest
                nums.swap(start, i);                   // swap back: undo
            }
        }

        backtrack(0, &mut nums, &mut result);
        result
    }
}
```

## Dry run

**Input:** `nums = [1,2,3]`.

```
permute(0):
  i=0: swap(0,0) -> [1,2,3].  permute(1):
         i=1: swap(1,1) -> [1,2,3].  permute(2): start==2 -> record [1,2,3].
              swap(1,1) back.
         i=2: swap(1,2) -> [1,3,2].  permute(2): record [1,3,2].
              swap(1,2) back -> [1,2,3].
    swap(0,0) back.
  i=1: swap(0,1) -> [2,1,3].  permute(1):
         i=1: swap(1,1) -> record [2,1,3].
         i=2: swap(1,2) -> [2,3,1] -> record.
    swap(0,1) back -> [1,2,3].
  i=2: swap(0,2) -> [3,2,1].  permute(1):
         i=1: record [3,2,1].
         i=2: swap -> [3,1,2] -> record.
    swap(0,2) back -> [1,2,3].

result: [1,2,3], [1,3,2], [2,1,3], [2,3,1], [3,2,1], [3,1,2] ✓  (all 6)
```

Every reverse swap restores the array to the exact state expected by its caller, enforcing the backtracking undo invariant. Omitting any single reverse swap causes subsequent iterations to operate on a corrupted array state, leading to omitted or duplicated permutations.

## Complexity

Let $n$ denote the number of elements in `nums`.

**Time.** There are $n!$ permutations, and each leaf copies the length-$n$ array into `result`:

$$
T(n) = O(n \cdot n!)
$$

Each of the $n!$ leaves reached at `start == nums.lastIndex` pays $O(n)$ time for `nums.copyOf().toList()`, which dominates the $O(1)$ swaps at internal nodes.

**Space.** Accounting for the recursion stack ($O(n)$) and the stored output ($O(n \cdot n!)$):

$$
S(n) = O(n \cdot n!)
$$

Because swaps mutate `nums` in place, auxiliary space excluding the output list is strictly the $O(n)$ recursion stack.

## Variants and Follow-Ups

Several canonical combinatorics problems extend or complement this template. **Permutations II** ([12.11](permutations-ii.md), [`src/main/kotlin/array/Combinatorics/Permutation_II_Backtracking.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/Combinatorics/Permutation_II_Backtracking.kt)) handles duplicate input elements by guarding each frame against swapping the same value into a given slot more than once. **Next Permutation** ([12.10](next-permutation.md), [`src/main/kotlin/array/Combinatorics/NextPermutation.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/Combinatorics/NextPermutation.kt)) provides the iterative Narayana-Pandita lexicographic successor, advancing one ordering per call without recursion. **Permutation Sequence** computes the $k$-th lexicographic permutation directly via factorial counting, avoiding full enumeration when only a single target ordering is required.

A standard conceptual question asks why the swap-based algorithm requires no explicit `visited` structure. The index `start` partitions `nums` into two disjoint regions: indices strictly less than `start` hold fixed prefix elements, and indices greater than or equal to `start` hold available candidates. Swapping a candidate into position `start` removes it from the available region, and swapping it back restores it, encoding the used-element set implicitly within the array itself.
