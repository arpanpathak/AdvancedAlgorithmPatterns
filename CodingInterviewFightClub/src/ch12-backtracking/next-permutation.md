# 12.10 Next Permutation

> **Source:** [`src/main/kotlin/array/Combinatorics/NextPermutation.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/Combinatorics/NextPermutation.kt)
> **Pattern:** Narayana-Pandita · **Core page**

## The Problem

Rearrange an integer array `nums` **in place** (using $O(1)$ extra memory) into its immediate next lexicographically greater permutation, where two permutations are compared element by element from index `0` to `n - 1`. If `nums` is already in non-increasing (lexicographically maximal) order, wrap around by rearranging it into the lowest possible (non-decreasing) order.

- Constraints: $1 \le n \le 100$; elements fit in 32-bit signed integers.

## Examples

```
Input:  nums = [1, 2, 3]
Output: [1, 3, 2]
Explanation: In lexicographic order, the permutations of [1, 2, 3] begin with
             [1, 2, 3], [1, 3, 2], [2, 1, 3], .... Swapping the trailing pair (2, 3)
             produces the immediate next permutation [1, 3, 2].
```

```
Input:  nums = [3, 2, 1]
Output: [1, 2, 3]
Explanation: [3, 2, 1] is already non-increasing (the maximal permutation), so it
             wraps around to the smallest sorted permutation [1, 2, 3].
```

```
Input:  nums = [1, 1, 5]
Output: [1, 5, 1]
Explanation: The rightmost ascent is index 1 (nums[1] = 1 < nums[2] = 5). Swapping
             indices 1 and 2 yields the immediate next distinct permutation [1, 5, 1].
```

<figure>
<img src="../figures/ch12_next_permutation.svg" alt="Next Permutation diagram"/>
</figure>

## Intuition: Locate the Rightmost Ascent, Swap, and Reverse

Walk through `nums = [1, 3, 5, 4, 2]` from right to left. The trailing block `[5, 4, 2]` is already in descending order, so no rearrangement of those three digits alone can produce a larger sequence. Stepping one slot left reaches `3` at index `1`, where `3 < 5`: index `1` is the rightmost position that can increase. To make the smallest possible increase at index `1`, swap `3` with the smallest element in `[5, 4, 2]` that is strictly larger than `3`, which is `4`, giving `[1, 4, 5, 3, 2]`. The tail `[5, 3, 2]` is still descending, so reversing it into `[2, 3, 5]` yields the exact next permutation `[1, 4, 2, 3, 5]`.

For an array of length $n$, generating all $n!$ permutations in sorted order to locate the successor of `nums` takes $O(n \cdot n!)$ time, which is completely infeasible for $n = 100$. Even sorting the suffix after finding the pivot costs $O(n \log n)$ unnecessary comparisons.

The mathematical invariant that enables an exact $O(n)$ in-place solution (the **Narayana-Pandita algorithm**) is the **maximal descending-suffix property**: letting $a_j = \text{nums}[j]$ denote the element at index $j$, a suffix starting at index $k$ ($0 \le k < n$) is already at its lexicographically greatest permutation if and only if its elements are non-increasing:

$$
a_k \ge a_{k+1} \ge \dots \ge a_{n-1}
$$

In the algorithm, this property drives three direct linear pointer operations to advance `nums` to its *immediate* lexicographic successor:

1. **Locate the pivot:** Scan right to left for the rightmost ascent `nums[i] < nums[i + 1]`. Every suffix strictly to the right of `i` satisfies the non-increasing invariant above and is therefore already maximal; index `i` is the rightmost position that *can* increase.
2. **Swap with the smallest larger successor:** Scan the non-increasing suffix from right to left for the first element strictly greater than `nums[i]` and swap it with `nums[i]`. Because the suffix is non-increasing, this yields the minimal possible increase at position `i` while *preserving* the non-increasing order of the suffix.
3. **Reverse the suffix:** Because the suffix after the swap remains non-increasing, a two-pointer reversal converts it into non-decreasing (minimal) order in $O(n)$ time without sorting.

<div class="callout keyidea">
<span class="label">Key idea</span>

Swapping the pivot `nums[i]` with the rightmost element strictly larger than `nums[i]` in the non-increasing suffix preserves the suffix's non-increasing invariant. Reversing `nums[i + 1..n - 1]` therefore sorts the suffix into its minimal arrangement in $O(n)$ time and $O(1)$ auxiliary space.

</div>

<figure>
<img src="../figures/ch12_next_permutation_trace.svg" alt="Next Permutation Narayana-Pandita Pivot, Swap, and Suffix Reversal"/>
</figure>

Tracing `nums = [1, 3, 5, 4, 2]` through all three phases demonstrates each invariant explicitly:

| Phase | Operation | Array State | Suffix `nums[pivot+1..]` | Invariant Held |
|-------|-----------|-------------|--------------------------|----------------|
| Initial | Input | `[1, 3, 5, 4, 2]` | `[5, 4, 2]` (non-increasing) | Rightmost ascent at `pivot = 1` (`3 < 5`) |
| Step 2 | Find rightmost `> 3` | `[1, 3, 5, 4, 2]` | `swapIdx = 3` (`4`) | Smallest element in suffix strictly greater than `3` |
| Step 2b | `swap(1, 3)` | `[1, 4, 5, 3, 2]` | `[5, 3, 2]` (still non-increasing) | Prefix `[1, 4]` increased minimally |
| Step 3 | `reverse(2..4)` | `[1, 4, 2, 3, 5]` | `[2, 3, 5]` (non-decreasing) | Minimal suffix for new prefix -> exact successor |

<div class="callout warn">
<span class="label">Duplicate and wrap-around traps</span>

Both scans must use strict/non-strict inequalities carefully: the pivot scan skips equal neighbors via `nums[i] >= nums[i + 1]`, and the swap scan skips elements `<= pivot`. Using strict `>` or `<` in the wrong direction fails on arrays with duplicates such as `[1, 1, 5]` or `[1, 5, 1]`. When no ascent exists (`pivot < 0`), the entire array is maximal and reversing `[0..n - 1]` wraps it to the smallest permutation.

</div>

**Index convention in the Kotlin reference:** After the scan loop terminates, `index++` advances `index` to the start of the descending suffix, so `pivot` is `nums[index - 1]` and the suffix to reverse is `[index..end]`. The Java, C++, Python, and Rust listings retain `pivot` directly.

## Approach 1: Exhaustive Permutation Enumeration

Generating all $n!$ permutations to locate the successor requires factorial time. The three-step in-place algorithm solves the problem directly in $O(n)$ time.

## Approach 2: In-Place Narayana-Pandita Algorithm (Optimal)

```kotlin
class NextPermutation {
    fun swap(nums: IntArray, i: Int, j: Int) {
        nums[j] = nums[i].also { nums[i] = nums[j] }
    }

    fun reverse(nums: IntArray, startIndex: Int) {
        var (left, right) = Pair(startIndex, nums.lastIndex)
        while (left < right) {
            swap(nums, left++, right--)
        }
    }

    /**
     * @param nums array to advance to its next permutation (in place)
     * @return     false if the array was maximal (wrapped to the smallest)
     */
    fun nextPermutation(nums: IntArray): Boolean {
        var index = nums.lastIndex - 1

        // Step 1: find the rightmost ascent (pivot): nums[index] < nums[index + 1]
        while (index >= 0 && nums[index] >= nums[index + 1]) {
            index--
        }

        // Already maximal: wrap to the smallest permutation
        if (index < 0) {
            reverse(nums, 0)
            return false
        }

        // Step 2: swap the pivot with the smallest larger element in the descending suffix
        index++
        val pivot = nums[index - 1]
        var indexToSwap = index
        while (indexToSwap < nums.size - 1 && nums[indexToSwap + 1] > pivot) {
            indexToSwap++
        }
        swap(nums, index - 1, indexToSwap)

        // Step 3: reverse the suffix (descending -> ascending = minimal)
        reverse(nums, index)
        return true
    }
}
```

```java
public class NextPermutation {
    /**
     * @param nums array to advance to its next permutation (in place)
     */
    public void nextPermutation(int[] nums) {
        int pivot = -1;

        for (int i = nums.length - 2; i >= 0; i--) {         // find the rightmost ascent
            if (nums[i] < nums[i + 1]) { pivot = i; break; }
        }

        if (pivot < 0) {                                     // maximal: wrap
            reverse(nums, 0);
            return;
        }

        int swapIdx = nums.length - 1;

        while (nums[swapIdx] <= nums[pivot]) swapIdx--;      // smallest larger element
        swap(nums, pivot, swapIdx);

        reverse(nums, pivot + 1);                            // suffix descending -> ascending
    }

    private void reverse(int[] nums, int start) {
        int l = start, r = nums.length - 1;

        while (l < r) swap(nums, l++, r--);
    }

    private void swap(int[] nums, int i, int j) {
        int t = nums[i]; nums[i] = nums[j]; nums[j] = t;
    }
}
```

```cpp
#include <algorithm>
#include <vector>

class NextPermutation {
public:
    /**
     * @param nums array to advance to its next permutation (in place)
     */
    void nextPermutation(std::vector<int>& nums) {
        int pivot = -1;

        for (int i = nums.size() - 2; i >= 0; i--) {         // find the rightmost ascent
            if (nums[i] < nums[i + 1]) { pivot = i; break; }
        }

        if (pivot < 0) {                                     // maximal: wrap
            std::reverse(nums.begin(), nums.end());
            return;
        }

        int swapIdx = nums.size() - 1;

        while (nums[swapIdx] <= nums[pivot]) swapIdx--;      // smallest larger element
        std::swap(nums[pivot], nums[swapIdx]);

        std::reverse(nums.begin() + pivot + 1, nums.end());  // suffix ascending
    }
};
```

```python
def next_permutation(nums: list[int]) -> None:
    """
    @param nums: array to advance to its next permutation (in place)
    """
    pivot = -1

    for i in range(len(nums) - 2, -1, -1):         # find the rightmost ascent
        if nums[i] < nums[i + 1]:
            pivot = i
            break

    if pivot < 0:                                  # maximal: wrap
        nums.reverse()
        return

    swap_idx = len(nums) - 1

    while nums[swap_idx] <= nums[pivot]:           # smallest larger element
        swap_idx -= 1
    nums[pivot], nums[swap_idx] = nums[swap_idx], nums[pivot]

    nums[pivot + 1:] = reversed(nums[pivot + 1:])  # suffix ascending
```

```rust
impl Solution {
    /// @param nums array to advance to its next permutation (in place)
    pub fn next_permutation(nums: &mut Vec<i32>) {
        let Some(pivot) = (0..nums.len().saturating_sub(1))
            .rposition(|i| nums[i] < nums[i + 1])
        else {
            nums.reverse();
            return;
        };

        let swap_idx = (pivot + 1..nums.len())
            .rfind(|&i| nums[i] > nums[pivot])
            .unwrap_or(pivot + 1);
        nums.swap(pivot, swap_idx);
        nums[pivot + 1..].reverse();
    }
}
```

### Generic Extension (`NextPermutationShorter.kt`)

Whereas the primary implementation operates on `IntArray`, `NextPermutationShorter.kt` generalizes the algorithm to any `MutableList<T : Comparable<T>>` as a Kotlin extension function and expresses the pivot scan with `firstOrNull`:

```kotlin
fun <T : Comparable<T>> MutableList<T>.nextPermutation(): Boolean {
    val pivotIndex = (size - 2 downTo 0).firstOrNull { this[it] < this[it + 1] } ?: run {
        this.reverse()          // already maximal: wrap
        return false
    }

    val swapIndex = (size - 1 downTo pivotIndex + 1).first { this[pivotIndex] < this[it] }

    this[pivotIndex] = this[swapIndex].also { this[swapIndex] = this[pivotIndex] }
    this.subList(pivotIndex + 1, size).reverse()

    return true
}
```

Combining `firstOrNull` with `run` handles the maximal wrap-around case inline, and parameterizing over `Comparable<T>` allows the same Narayana-Pandita procedure to advance lists of strings or custom comparable types in lexicographic order.

## Dry Run

**Input:** `nums = [1, 2, 3]`.

```
pivot scan: i=1: 2 < 3 -> pivot = 1.          (the rightmost ascent)
swap: smallest element > nums[1]=2 in the suffix [3] -> index 2.  swap(1,2) -> [1,3,2].
reverse suffix from index 2: [2..2] unchanged.

Output: [1,3,2] ✓
```

For `nums = [3, 2, 1]`, no index satisfies `nums[i] < nums[i + 1]`, so `pivot = -1` and reversing the entire array yields `[1, 2, 3]`. For `nums = [1, 1, 5]`, `pivot = 1` (`1 < 5`), the rightmost element strictly greater than `1` is `5` at index 2, and swapping indices 1 and 2 produces `[1, 5, 1]`.

## Complexity

Let $n$ denote the number of elements in `nums`.

**Time.** Two linear scans (pivot search and swap-partner search) plus one linear two-pointer suffix reversal:

$$
T(n) = O(n)
$$

Each element is inspected at most a constant number of times across the three passes.

**Space.** In-place mutation using only index variables:

$$
S(n) = O(1)
$$

Every swap and reversal operates directly on `nums` without allocating auxiliary arrays.

## Variants and Follow-Ups

- **Permutations** ([12.2](permutations.md)): Repeatedly invoking `nextPermutation` $n!$ times enumerates all permutations iteratively in lexicographic order.
- **Permutations II (Narayana-Pandita)** (`array/Combinatorics/Permutation_II_NarayanPandita.kt`): Deduplicates repeated values structurally because the strict inequality `nums[i] < nums[i + 1]` skips identical swaps.
- **Next Greater Element III** ([12.16](next-greater-element-iii.md)): Applies the same algorithm to the decimal digits of an integer.
- **Follow-up question:** Why is the suffix after the pivot reversed rather than sorted? By construction of the pivot scan, the suffix is already in non-increasing order, and swapping the pivot with the smallest larger element preserves that ordering. Reversing it therefore sorts the suffix in $O(n)$ time rather than $O(n \log n)$. Together, the minimal prefix increase and minimal suffix arrangement yield the exact lexicographic successor.
