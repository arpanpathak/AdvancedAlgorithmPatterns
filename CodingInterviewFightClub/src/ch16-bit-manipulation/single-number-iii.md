# 16.4 Single Number III

> **Source:** [`src/main/kotlin/bitset/SingleNumber3.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/bitset/SingleNumber3.kt) (the repository file contains a bug on the lowbit line; the corrected version is shown below)
> **Pattern:** XOR + lowbit split · **Core page**

## The Problem

Given an integer array `nums` of length $n$ in which every element appears **exactly twice** except for **two distinct elements** that each appear **exactly once**, return a 2-element array containing those two single elements in any order.

- Constraints: $2 \le n \le 3 \times 10^4$; $-2^{31} \le \text{nums}[i] \le 2^{31} - 1$; linear $O(n)$ time and constant $O(1)$ auxiliary space are required.

## Examples

**Example 1:**
- `Input:` `nums = [1, 2, 1, 3, 2, 5]`
- `Output:` `[3, 5]`
- `Explanation:` In `nums`, `1` appears twice (indices 0 and 2) and `2` appears twice (indices 1 and 4), while `3` (index 3) and `5` (index 5) each appear once. Either `[3, 5]` or `[5, 3]` is a valid answer.

**Example 2:**
- `Input:` `nums = [-1, 0]`
- `Output:` `[-1, 0]`
- `Explanation:` No element is duplicated; both `-1` and `0` appear once. Their XOR is `-1 ^ 0 = -1` (all 32 bits set in two's complement), whose rightmost set bit `lowbit = 1` separates `-1` (bit 0 set) from `0` (bit 0 clear) into distinct buckets, yielding `[-1, 0]` (or `[0, -1]`).

<figure>
<img src="../figures/ch16_single_number_iii.svg" alt="Single Number III diagram"/>
</figure>

## Intuition: XOR Accumulation Followed by Lowbit Partitioning

Consider `nums = [1, 2, 1, 3, 2, 5]`. XORing every element cancels the duplicate `1`s and `2`s, leaving `3 ^ 5 = 011_2 ^ 101_2 = 110_2` (`6`). Each `1` in `110_2` marks a bit position where `3` and `5` disagree; picking the rightmost disagreement (bit 1, mask `010_2 = 2`) splits the array into two rooms: elements with bit 1 set (`[2, 3, 2]`) and elements with bit 1 clear (`[1, 1, 5]`). Every duplicate pair shares identical bits and enters the same room, while `3` and `5` land in opposite rooms, so running a separate XOR in each room recovers `3` and `5` cleanly.

### Why the Baseline Fails

A hash set tracks elements with odd multiplicity in $O(n)$ time, but it requires $O(n)$ auxiliary space to store up to $n / 2 + 1$ entries. Running a single XOR pass as in [16.3](single-number.md) uses $O(1)$ space, yet it collapses the two distinct answers $a$ and $b$ into a single combined value `xorSum = a ^ b`, from which $a$ and $b$ cannot be directly separated without additional structure.

### The Mathematical Invariant

Let $a$ and $b$ denote the two unique elements in `nums`, and let $\text{xorSum} = a \oplus b$ be the XOR of the entire array. Because $a \ne b$, $\text{xorSum}$ is strictly nonzero, meaning $a$ and $b$ differ in at least one bit position. Any bit position where $\text{xorSum}$ has a `1` guarantees that one of $\{a, b\}$ has a `1` at that position while the other has a `0`. Under two's complement arithmetic, negating $\text{xorSum}$ inverts every bit and adds 1, which flips all trailing zeros back to zero and restores only the rightmost set bit. Defining $\text{lowbit}$ as the single-bit power-of-two mask isolating that **rightmost set bit** requires one constant-time expression:

$$
\text{lowbit} = \text{xorSum} \,\&\, (-\text{xorSum})
$$

In the second pass, testing `(num & lowbit) != 0` uses this mask as a one-bit router that directs every element into one of two independent XOR accumulators (`a` or `b`), enforcing two simultaneous guarantees:
1. Every paired element appears twice with identical bits, so both copies always enter the same bucket and cancel under XOR.
2. The two unique elements $a$ and $b$ differ at the lowbit position, so they enter opposite buckets and survive independently.

```
a = 0; b = 0
for num in nums:
    if num and lowbit != 0: a = a xor num
    else:                   b = b xor num
```

<div class="callout keyidea">
<span class="label">Key idea</span>

The two's complement identity `lowbit = xorSum & (-xorSum)` isolates a guaranteed distinguishing bit between $a$ and $b$ in $O(1)$ time, reducing the two-singleton problem into two independent instances of Single Number ([16.3](single-number.md)).

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Two traps arise in implementation. First, the original repository file writes `xorSum and xorSum`, which returns `xorSum` itself rather than a single-bit mask and fails whenever $a \oplus b$ has multiple set bits; the correct expression is `xorSum and -xorSum`. Second, in languages with checked signed negation (such as Rust in debug builds), `-xorSum` overflows if `xorSum == i32::MIN` ($-2^{31}$); using `xor.wrapping_neg()` avoids overflow while preserving the exact two's complement bit pattern.

</div>

### Intermediate State Progression (`nums = [1, 2, 1, 3, 2, 5]`)

Pass 1 yields `xorSum = 1 ^ 2 ^ 1 ^ 3 ^ 2 ^ 5 = 3 ^ 5 = 6` (`110` in binary), and `lowbit = 6 & (-6) = 2` (`010`, bit 1).

| Pass 2 Element (`num`) | Binary | `(num & 010) != 0` | Target Bucket | `a` (bit 1 set) | `b` (bit 1 clear) |
|------------------------|--------|--------------------|---------------|-----------------|-------------------|
| `1` | `001` | No | Bucket B | `0` | `0 ^ 1 = 1` |
| `2` | `010` | Yes | Bucket A | `0 ^ 2 = 2` | `1` |
| `1` | `001` | No | Bucket B | `2` | `1 ^ 1 = 0` |
| `3` | `011` | Yes | Bucket A | `2 ^ 3 = 1` | `0` |
| `2` | `010` | Yes | Bucket A | `1 ^ 2 = 3` | `0` |
| `5` | `101` | No | Bucket B | `3` | `0 ^ 5 = 5` |

<figure>
<img src="../figures/ch16_single_number_iii_trace.svg" alt="Single Number III lowbit extraction and disjoint bucket partition trace"/>
</figure>

## Approach 1: Hash Set ($O(n)$ Space)

Inserting unseen elements and removing previously seen elements leaves the two unique values in the set, but requires $O(n)$ auxiliary memory.

## Approach 2: XOR and Lowbit Partition (Optimal)

```kotlin
class SingleNumber3 {
    /**
     * @param nums every element appears twice except two
     * @return     the two elements that appear once
     */
    fun singleNumber(nums: IntArray): IntArray {
        var xorSum = 0
        for (num in nums) {
            xorSum = xorSum.xor(num)               // a xor b (pairs cancel)
        }

        // Rightmost set bit of a xor b — where a and b differ.
        // (The repo file writes `xorSum and xorSum`, which is a bug: it must be `-xorSum`.)
        val rightmostSetBit = xorSum and -xorSum

        var (a, b) = listOf(0, 0)
        for (num in nums) {
            if (num and rightmostSetBit != 0) {
                a = a.xor(num)                     // group with the bit set
            } else {
                b = b.xor(num)                     // group without it
            }
        }
        return intArrayOf(a, b)
    }
}
```

```java
public class SingleNumberIII {
    /**
     * @param nums every element appears twice except two
     * @return     the two elements that appear once
     */
    public int[] singleNumber(int[] nums) {
        int xor = 0;

        for (int num : nums) xor ^= num;           // a xor b

        int lowbit = xor & -xor;                   // rightmost set bit where a and b differ
        int a = 0, b = 0;

        for (int num : nums) {
            if ((num & lowbit) != 0) a ^= num;     // group with the bit set
            else b ^= num;                         // group without it
        }

        return new int[]{a, b};
    }
}
```

```cpp
#include <vector>

class SingleNumberIII {
public:
    /**
     * @param nums every element appears twice except two
     * @return     the two elements that appear once
     */
    std::vector<int> singleNumber(std::vector<int>& nums) {
        int xorSum = 0;

        for (int num : nums) xorSum ^= num;        // a xor b

        int lowbit = xorSum & -xorSum;             // rightmost set bit where a and b differ
        int a = 0, b = 0;

        for (int num : nums) {
            if (num & lowbit) a ^= num;            // group with the bit set
            else b ^= num;                         // group without it
        }

        return {a, b};
    }
};
```

```python
def single_number(nums: list[int]) -> list[int]:
    """
    @param nums: every element appears twice except two
    @return:     the two elements that appear once
    """
    xor = 0

    for num in nums:
        xor ^= num                          # a xor b

    lowbit = xor & -xor                     # rightmost set bit where a and b differ
    a = b = 0

    for num in nums:
        if num & lowbit:
            a ^= num                        # group with the bit set
        else:
            b ^= num                        # group without it

    return [a, b]
```

```rust
impl Solution {
    /// @param nums every element appears twice except two
    /// @return     the two elements that appear once
    pub fn single_number(nums: Vec<i32>) -> Vec<i32> {
        let xor = nums.iter().fold(0, |acc, &x| acc ^ x);  // a xor b

        let lowbit = xor & xor.wrapping_neg();             // rightmost set bit (i32::MIN safe)
        let (mut a, mut b) = (0, 0);

        for &num in &nums {
            if num & lowbit != 0 {
                a ^= num;                                  // group with the bit set
            } else {
                b ^= num;                                  // group without it
            }
        }
        vec![a, b]
    }
}
```

## Dry Run

**Input:** `nums = [1,2,1,3,2,5]`.

```
xor pass: 1^2^1^3^2^5 = 3^5 = 6 (binary 110).
lowbit = 6 & -6 = 6 & 2 = 2 (binary 010)   # bit 1 is where 3 (011) and 5 (101) differ

partition by bit 1 set:
  with bit 1 set:  2 (010), 3 (011), 2 (010)  -> xor = 2^3^2 = 3
  without bit 1:   1 (001), 1 (001), 5 (101)  -> xor = 1^1^5 = 5

Output: [3, 5] ✓
```

In this partition, both copies of `2` fall into the first group and cancel, while the two unique elements (`3` and `5`) are separated by bit 1. Each group's XOR therefore yields one of the two answers.

## Complexity

**Time.** Two linear passes over the input array:

$$
T(n) = O(n)
$$

**Space.** Three scalar variables:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Single Number** ([16.3](single-number.md)): Single unique element, corresponding to the first pass without partitioning.
- **Single Number II:** Every element appears three times except one, solved by counting set bits modulo 3.
- **Two Missing Numbers:** Applies the same XOR and lowbit partition over both the array elements and the complete range $1 \dots n$.
- **Interview follow-up:** "Why does the lowbit partition keep every pair together?" Both occurrences of any paired value have identical bit representations, so both test the same way against `lowbit` and cancel within the same group. Conversely, the two unique elements differ at the lowbit position, guaranteeing that they enter opposite groups and survive independently.
