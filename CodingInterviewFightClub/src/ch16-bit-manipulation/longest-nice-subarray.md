# 16.14 Longest Nice Subarray

> **Source**: [`src/main/kotlin/bitset/LongestNiceSubarray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/bitset/LongestNiceSubarray.kt)
> **Pattern**: sliding window with OR mask · **Core page**

## The Problem

Given an array `nums` of positive integers, return the length of the longest **nice** contiguous subarray. A contiguous subarray `nums[l..r]` is called **nice** if the bitwise AND of every pair of elements at distinct positions $i \ne j$ within the subarray equals `0` (that is, `(nums[i] & nums[j]) == 0`, meaning no two elements in the subarray share a set bit at the same bit position). Every subarray of length `1` has no distinct pairs and is therefore trivially nice.

- Constraints: $1 \le n \le 10^5$; $1 \le \text{nums}[i] \le 10^9$.

## Examples

**Example 1:**
- `Input:` `nums = [1, 3, 8, 48, 10]`
- `Output:` `3`
- `Explanation:` The contiguous subarray `[3, 8, 48]` has 6-bit binary representations `3 = 000011_2`, `8 = 001000_2`, and `48 = 110000_2`. Every pair is bit-disjoint (`3 & 8 = 0`, `3 & 48 = 0`, `8 & 48 = 0`), so `[3, 8, 48]` is nice with length `3`. Extending left to include `1` (`000001_2`) fails because `1 & 3 = 1 != 0`, and extending right to include `10` (`001010_2`) fails because `3 & 10 = 2 != 0` and `8 & 10 = 8 != 0`. No contiguous nice subarray has length 4 or greater, so the answer is `3`.

**Example 2:**
- `Input:` `nums = [3, 1, 5, 11, 13]`
- `Output:` `1`
- `Explanation:` In binary, the elements are `3 = 0011_2`, `1 = 0001_2`, `5 = 0101_2`, `11 = 1011_2`, and `13 = 1101_2`. Every value is odd (bit 0 is set in every element), so every pair of distinct elements has a bitwise AND of at least `1`. No contiguous subarray of length 2 or more is nice, leaving `1` (any single-element subarray) as the maximum length.

<figure>
<img src="../figures/ch16_longest_nice_subarray.svg" alt="Longest Nice Subarray diagram"/>
</figure>

## Intuition: Maintaining a Disjoint Bitmask Window

Consider `nums = [1, 3, 8, 48, 10]` in 6-bit binary (`000001`, `000011`, `001000`, `110000`, `001010`), and picture a single 32-bit board (`bitMask`) recording which bit slots are currently occupied by the active window. Once the window holds `[3, 8, 48]`, no two elements share a set bit, so the board reads `000011 | 001000 | 110000 = 111011` (`59`). When `10` (`001010`) arrives, it collides on bit 1 (held by `3`) and bit 3 (held by `8`). Evicting `3` from the left via XOR clears bits 0 and 1 (`111000`), and evicting `8` clears bit 3 (`110000`), freeing both colliding slots so `10` enters cleanly to form `[48, 10]`.

### Why the Baseline Fails

Checking every contiguous subarray `nums[l..r]` by verifying `(nums[i] & nums[j]) == 0` for all pairs $l \le i < j \le r$ requires $O(n^3)$ time (or $O(n^2)$ time by maintaining a fresh running OR mask from each starting index `l`). Because $n \le 10^5$, any quadratic scan performs up to $5 \times 10^9$ operations and times out.

### The Structural Invariant

Let `left` and `right` be the inclusive boundaries of the active window, and let `bitMask` be the bitwise OR of all elements currently inside `[left, right - 1]`. Pairwise bit-disjointness is **hereditary**: if a subarray `[left, right]` is nice, then every sub-window inside it is also nice. Conversely, if `nums[right]` shares a set bit with some element inside `[left, right - 1]`, no valid window ending at `right` can include that conflicting element.

Because all elements currently inside `[left, right - 1]` have mutually disjoint set bits, `bitMask` records the exact set of occupied bit positions across the entire window in a single 32-bit integer:
- **Collision test in $O(1)$:** `(bitMask & nums[right]) != 0` detects whether `nums[right]` collides with *any* element currently in the window, driving the `while` loop that shrinks from the left.
- **Exact eviction in $O(1)$:** Because no two elements in `[left, right - 1]` share a set bit, every `1` bit in `nums[left]` is owned exclusively by `nums[left]`. Executing `bitMask ^= nums[left]` and advancing `left++` clears those exact bits without disturbing any other element in the window.

<div class="callout keyidea">
<span class="label">Key idea</span>

A single integer `bitMask` compresses the entire active window's bit occupancy into $O(1)$ space. Because window elements are mutually bit-disjoint, bitwise OR inserts an element and bitwise XOR removes an element cleanly, turning pairwise compatibility testing into a linear sliding window ([Chapter 15](../ch15-sliding-window/pattern-primer.md)).

</div>

<div class="callout warn">
<span class="label">Watch out</span>

XOR eviction (`bitMask ^= nums[left]`) is valid **only** because the collision `while` loop runs *before* `bitMask |= nums[right]`. If `nums[right]` were ORed into `bitMask` first, a colliding bit would be shared by two elements, and XORing out `nums[left]` would erroneously clear that bit even though `nums[right]` still occupies it.

</div>

### Intermediate State Progression (`nums = [1, 3, 8, 48, 10]`, 6-bit view)

| `right` | `nums[right]` (bin) | `bitMask & nums[right]` | Shrink Actions (`XOR` Evictions) | Updated `bitMask` | Active Window `[left..right]` | `maxLen` |
|---------|---------------------|-------------------------|----------------------------------|-------------------|-------------------------------|----------|
| 0 | `1` (`000001`) | `0` | None | `000001` (1) | `[1]` | `1` |
| 1 | `3` (`000011`) | `000001` ($\ne 0$) | `mask ^= 1 -> 0`, `left = 1` | `000011` (3) | `[3]` | `1` |
| 2 | `8` (`001000`) | `0` | None | `001011` (11) | `[3, 8]` | `2` |
| 3 | `48` (`110000`) | `0` | None | `111011` (59) | `[3, 8, 48]` | `3` |
| 4 | `10` (`001010`) | `001010` ($\ne 0$) | `mask ^= 3 -> 56`, `mask ^= 8 -> 48`, `left = 3` | `111010` (58) | `[48, 10]` | `3` |

<figure>
<img src="../figures/ch16_longest_nice_subarray_trace.svg" alt="Longest Nice Subarray bitmask collision and XOR eviction trace"/>
</figure>

The sliding-window loop implements this invariant in 14 lines:

```kotlin
var left = 0
var bitMask = 0
var maxLen = 0

for (right in nums.indices) {
    while ((bitMask and nums[right]) != 0) {
        bitMask = bitMask xor nums[left]
        left++
    }

    bitMask = bitMask or nums[right]
    maxLen = maxOf(maxLen, right - left + 1)
}
return maxLen
```

**Correctness of XOR removal:** Because the window invariant guarantees that all elements in `[left, right - 1]` have mutually disjoint set bits, every bit set in `nums[left]` belongs uniquely to `nums[left]` within `bitMask`. Applying XOR clears those exact bits without disturbing any other element in the window. This is an instance of the variable-size sliding window pattern from [Chapter 15](../ch15-sliding-window/pattern-primer.md) with a bitmask payload.

## Approach 1: Sliding OR Window (Optimal)

```kotlin
class LongestNiceSubarray {
    /**
     * @param nums input array
     * @return     longest nice subarray
     */
    fun longestNiceSubarray(nums: IntArray): Int {
        var left = 0
        var bitMask = 0
        var maxLen = 0

        for (right in nums.indices) {
            while ((bitMask and nums[right]) != 0) {
                bitMask = bitMask xor nums[left]
                left++
            }

            bitMask = bitMask or nums[right]
            maxLen = maxOf(maxLen, right - left + 1)
        }
        return maxLen
    }
}
```

```java
public class LongestNiceSubarray {
    /**
     * @param nums input array
     * @return     longest nice subarray
     */
    public int longestNiceSubarray(int[] nums) {
        int left = 0, mask = 0, best = 0;

        for (int right = 0; right < nums.length; right++) {
            while ((mask & nums[right]) != 0) {
                mask ^= nums[left];
                left++;
            }

            mask |= nums[right];
            best = Math.max(best, right - left + 1);
        }

        return best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class LongestNiceSubarray {
public:
    /**
     * @param nums input array
     * @return     longest nice subarray
     */
    int longestNiceSubarray(std::vector<int>& nums) {
        int left = 0, mask = 0, best = 0;

        for (int right = 0; right < (int)nums.size(); right++) {
            while ((mask & nums[right]) != 0) {
                mask ^= nums[left];
                left++;
            }

            mask |= nums[right];
            best = std::max(best, right - left + 1);
        }

        return best;
    }
};
```

```python
def longest_nice_subarray(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     longest nice subarray
    """
    left = 0
    mask = 0
    best = 0

    for right, num in enumerate(nums):
        while mask & num:
            mask ^= nums[left]
            left += 1

        mask |= num
        best = max(best, right - left + 1)

    return best
```

```rust
impl Solution {
    /// @param nums input array
    /// @return     longest nice subarray
    pub fn longest_nice_subarray(nums: Vec<i32>) -> i32 {
        let (mut left, mut mask, mut best) = (0, 0, 0);

        for (right, &num) in nums.iter().enumerate() {
            while mask & num != 0 {
                mask ^= nums[left];
                left += 1;
            }

            mask |= num;
            best = best.max(right - left + 1);
        }
        best as i32
    }
}
```

## Dry Run

**Input:** `nums = [1,3,8,48,10]`.

```
1: mask 1.  3: 1&3 = 1? 1(01) & 3(11) = 1 != 0 -> shrink: mask ^= 1 -> 0, left 1.  mask 3.  len 1.
8: 3&8=0.  mask 11.  len 2.  48: 11&48 = 0? 11(01011) & 48(110000) = 0.  mask 59.  len 3.
10: 59&10 = 59(111011) & 10(001010) = 001010 = 10 != 0 -> shrink: mask ^= 3 (left=1): 59^3 = 56.
  still 56&10 = 8 != 0 -> mask ^= 8: 48.  48&10 = 0.  mask 58.  left 3.  len 2.
best = 3 ✓
```

## Complexity

**Time.** Each element enters and leaves the window at most once, yielding amortized linear time:

$$
T(n) = O(n)
$$

**Space.** Constant scalar state:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why does XOR remove exactly `nums[left]`?" The window invariant guarantees that all elements inside the window have mutually disjoint set bits. Because no bit position is shared by two elements in the window, toggling the bits of `nums[left]` restores the exact bitmask of the remaining elements.
