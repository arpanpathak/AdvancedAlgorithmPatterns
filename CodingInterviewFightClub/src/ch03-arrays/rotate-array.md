# 3.13 Rotate Array

> **Source:** [`src/main/kotlin/array/twopointer/RotateArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/RotateArray.kt)
> **Pattern:** reverse, reverse, reverse · **Core page**

## The Problem

Given an integer array `nums` of length $n$ and a non-negative integer `k`, rotate the elements of `nums` to the right by `k` steps in place using $O(1)$ auxiliary space. A right rotation by `1` moves `nums[n - 1]` to index `0` and shifts every other element one index right; after `k` steps, each original element at index `i` lands at index `(i + k) % n`.

- Constraints: $1 \le n \le 10^5$; $0 \le k \le 10^5$ (`k` may be `0` or exceed `n`).

## Examples

```
Example 1
Input:  nums = [1, 2, 3, 4, 5, 6, 7], k = 3
Output: [5, 6, 7, 1, 2, 3, 4]
Explanation: Rotating right by 3 moves the last 3 elements [5, 6, 7] to indices 0..2
  and shifts [1, 2, 3, 4] right by 3 slots to indices 3..6.

Example 2
Input:  nums = [-1, -100, 3, 99], k = 2
Output: [3, 99, -1, -100]
Explanation: Rotating right by 2 places [3, 99] at indices 0..1 and [-1, -100] at indices 2..3.
```

<figure>
<img src="../figures/ch03_rotate_array.svg" alt="Rotate Array diagram"/>
</figure>

## Intuition: Three Reversals Decompose Cyclic Rotation

Consider rotating `nums = [1, 2, 3, 4, 5, 6, 7]` right by `k = 3` positions to obtain `[5, 6, 7, 1, 2, 3, 4]`. The trailing three elements `[5, 6, 7]` belong at the front, while the leading four elements `[1, 2, 3, 4]` shift behind them. Reversing the entire array in place produces `[7, 6, 5, 4, 3, 2, 1]`, which immediately moves both groups into their exact destination index ranges, only inverted. Reversing the first three slots restores `[5, 6, 7]`, and reversing the remaining four slots restores `[1, 2, 3, 4]`, producing `[5, 6, 7, 1, 2, 3, 4]` without allocating a second array.

Rotating an array of length $n$ right by one step at a time $k$ times requires $O(n \cdot k)$ element moves, which degrades to $O(n^2)$ when $k$ is proportional to $n$. Allocating an auxiliary array of size $n$ and placing each `nums[i]` at `(i + k) % n` achieves $O(n)$ time, but uses $O(n)$ extra memory and violates the $O(1)$ space constraint.

The optimal $O(1)$-space algorithm formalizes the three-step picture using a block-reversal identity from elementary string algebra. Let $n$ be the length of `nums` and let $k' = k \bmod n$ be the effective right shift (stored as `steps` in code). Partition `nums` into a prefix block $A$ of length $n - k'$ and a suffix block $B$ of length $k'$, so the initial array is the concatenation $AB$ and the rotated result is $BA$. Denoting contiguous reversal of a block by a superscript $R$:

$$
(AB)^R = B^R A^R \quad \Longrightarrow \quad (B^R)^R (A^R)^R = BA
$$

Physically, the first call `reverse(nums, 0, n - 1)` performs $(AB)^R = B^R A^R$ to place both blocks in their final spans, and the next two calls `reverse(nums, 0, k' - 1)` and `reverse(nums, k', n - 1)` independently invert each block back to $B$ and $A$ in three in-place passes:

```
reverse(nums, 0, n-1)      # whole array:   [7,6,5,4,3,2,1]
reverse(nums, 0, k-1)      # first k:       [5,6,7,4,3,2,1]
reverse(nums, k, n-1)      # the rest:      [5,6,7,1,2,3,4]
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Representing the array as $AB$ where $|B| = k \bmod n$, the identity $( (AB)^R ) = B^R A^R$ moves both blocks into their target spans in a single full reversal, after which reversing each block individually yields $(B^R)^R (A^R)^R = BA$ in $O(n)$ time and $O(1)$ space.

</div>

**Modular normalization (`k % n`).** Rotating an array of length $n$ by any multiple of $n$ produces the identity permutation, so `steps = k % n` captures the exact effective displacement. Normalizing `k` before invoking the reversal routine guarantees that the partition boundary lies within $[0, n - 1]$ even when $k > n$ (for example, $k = 10^5$ on a short array), preventing out-of-bounds indices and misaligned block sizes.

**Idiomatic in-place exchange.** In the Kotlin reference implementation, the reversal helper advances inward using left and right boundary pointers `s` and `e`, exchanging `nums[s]` and `nums[e]` via `nums[s] = nums[e].also { nums[e] = nums[s] }`, which evaluates `nums[e]` as the return value while assigning the prior value of `nums[s]` into `nums[e]` without declaring an explicit temporary variable.

<div class="callout warn">
<span class="label">Boundary Condition</span>

When <code>k % n == 0</code> (including $k = 0$, $k = n$, or $n = 1$), the second call invokes <code>reverse(nums, 0, -1)</code>. Because the reversal loop executes only while <code>s &lt; e</code>, this call is a safe no-op, and the third call <code>reverse(nums, 0, n - 1)</code> undoes the first full reversal, restoring the original array intact.

</div>

Tracing the three reversal phases on `nums = [1, 2, 3, 4, 5, 6, 7]` with `k = 3` (`steps = 3 % 7 = 3`) shows how blocks $A = [1, 2, 3, 4]$ and $B = [5, 6, 7]$ move into place:

| Phase | Operation | Range | Block Structure | Array State |
| :---: | :--- | :---: | :---: | :--- |
| `0` | initial state | - | $A \cdot B$ | `[1, 2, 3, 4, 5, 6, 7]` |
| `1` | reverse whole array | `0..6` | $B^R \cdot A^R$ | `[7, 6, 5, 4, 3, 2, 1]` |
| `2` | reverse first `steps` | `0..2` | $B \cdot A^R$ | `[5, 6, 7, 4, 3, 2, 1]` |
| `3` | reverse remaining `n - steps` | `3..6` | $B \cdot A$ | `[5, 6, 7, 1, 2, 3, 4]` |

Every element participates in at most two swaps across all three phases, bounding total work tightly by $n$ exchanges.

## Approach 1: Auxiliary Array ($O(n)$ Space)

Allocating a second array of length $n$ and placing each element `nums[i]` at index `(i + k) % n` (equivalently reading from `(i - k) mod n`) achieves $O(n)$ time complexity. However, the additional $O(n)$ buffer violates the $O(1)$ in-place space constraint.

## Approach 2: Three Reversals (Reference Implementation, Optimal)

```kotlin
class RotateArray {
    /**
     * @param nums array to rotate (in place)
     * @param k    steps to rotate right
     */
    fun rotate(nums: IntArray, k: Int) {
        val n = nums.size
        val steps = k % n                    // effective shift

        reverse(nums, 0, n - 1)
        reverse(nums, 0, steps - 1)
        reverse(nums, steps, n - 1)
    }

    private fun reverse(nums: IntArray, start: Int, end: Int) {
        var s = start
        var e = end
        while (s < e) {
            nums[s] = nums[e].also { nums[e] = nums[s] }
            s++
            e--
        }
    }
}
```

```java
public class RotateArray {
    /**
     * @param nums array to rotate (in place)
     * @param k    steps to rotate right
     */
    public void rotate(int[] nums, int k) {
        int n = nums.length;
        k %= n;                              // effective shift

        reverse(nums, 0, n - 1);
        reverse(nums, 0, k - 1);
        reverse(nums, k, n - 1);
    }

    private void reverse(int[] a, int l, int r) {
        while (l < r) {
            int t = a[l]; a[l] = a[r]; a[r] = t;
            l++; r--;
        }
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class RotateArray {
public:
    /**
     * @param nums array to rotate (in place)
     * @param k    steps to rotate right
     */
    void rotate(std::vector<int>& nums, int k) {
        int n = nums.size();
        k %= n;                              // effective shift

        std::reverse(nums.begin(), nums.end());
        std::reverse(nums.begin(), nums.begin() + k);
        std::reverse(nums.begin() + k, nums.end());
    }
};
```

```python
def rotate(nums: list[int], k: int) -> None:
    """
    @param nums: array to rotate (in place)
    @param k:    steps to rotate right
    """
    n = len(nums)
    k %= n                                  # effective shift

    nums.reverse()
    nums[:k] = reversed(nums[:k])
    nums[k:] = reversed(nums[k:])
```

```rust
impl Solution {
    /// @param nums array to rotate (in place)
    /// @param k    steps to rotate right
    pub fn rotate(nums: &mut Vec<i32>, k: i32) {
        let n = nums.len();
        let k = (k as usize) % n;           // effective shift

        nums.reverse();
        nums[..k].reverse();
        nums[k..].reverse();
    }
}
```

## Dry Run

**Input:** `nums = [1,2,3,4,5,6,7]`, `k = 3`.

```
reverse all:  [7,6,5,4,3,2,1]
reverse 0..2: [5,6,7,4,3,2,1]     (the last-3 elements, now in order, at the front)
reverse 3..6: [5,6,7,1,2,3,4]     (the first-4 elements restored)

Output: [5,6,7,1,2,3,4] ✓
```

The three reversals compose sequentially: the full-array reversal brings the trailing `k` elements to the front in inverted order, and the subsequent two block reversals restore the original relative ordering within each partition. When $k = 10$ on this seven-element array, normalizing via $10 \bmod 7 = 3$ produces the exact same partition boundaries and final output, keeping both subarray ranges within array bounds.

## Complexity

**Time.** Let $n$ denote the length of `nums`. The full reversal swaps $\lfloor n / 2 \rfloor$ pairs and the two subarray reversals together swap at most another $\lfloor n / 2 \rfloor$ pairs, yielding linear total work:

$$
T(n) = O(n)
$$

Every element participates in at most two swaps across all three reversal passes.

**Space.** All swaps occur in place using a constant number of index variables (`s`, `e`, `n`, and `steps`):

$$
S(n) = O(1)
$$

No auxiliary array is allocated.

## Variants and Follow-Ups

- **Rotate List** (`linkedlist/RotateList.kt`): the singly linked list counterpart locates the new tail node and rewires pointers directly rather than performing subarray reversals.
- **Reverse Words In A String** ([9.6](../ch09-strings/reverse-words-in-a-string.md)): applies the same three-reversal decomposition to reorder space-delimited words in place.
- **Interview follow-up:** "Why is `k % n` required before reversing?" Rotating by a full cycle of length $n$ leaves the array unchanged, so `k % n` yields the effective displacement. Normalizing $k$ also guarantees that the subarray ranges `0..steps - 1` and `steps..n - 1` remain valid, in-bounds intervals for every non-negative integer $k$.
