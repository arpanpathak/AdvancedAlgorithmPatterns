# 16.3 Single Number

> **Source:** [`src/main/kotlin/bitset/SingleNumber.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/bitset/SingleNumber.kt)
> **Pattern:** XOR cancellation · **Core page**

## The Problem

Given a non-empty integer array `nums` of length $n$ in which every element appears **exactly twice** except for **one** element that appears **exactly once**, return that single element.

- Constraints: $1 \le n \le 3 \times 10^4$; $-3 \times 10^4 \le \text{nums}[i] \le 3 \times 10^4$; linear $O(n)$ time and **constant $O(1)$ auxiliary space** are required.

## Examples

**Example 1:**
- `Input:` `nums = [2, 2, 1]`
- `Output:` `1`
- `Explanation:` The value `2` appears twice and cancels itself under XOR (`2 ^ 2 = 0`), while `1` appears once. Folding the array with XOR yields `2 ^ 2 ^ 1 = 0 ^ 1 = 1`.

**Example 2:**
- `Input:` `nums = [4, 1, 2, 1, 2]`
- `Output:` `4`
- `Explanation:` The values `1` and `2` each appear twice, whereas `4` appears once. By commutativity and associativity of XOR, `4 ^ 1 ^ 2 ^ 1 ^ 2 = 4 ^ (1 ^ 1) ^ (2 ^ 2) = 4 ^ 0 ^ 0 = 4`.

<figure>
<img src="../figures/ch16_single_number.svg" alt="Single Number diagram"/>
</figure>

## Intuition: Algebraic Pair Cancellation with XOR

Consider `nums = [4, 1, 2, 1, 2]` and picture 32 independent light switches (one per bit position), all initially off (`0`). Processing `1` (`001_2`) flips switch 0 on; seeing the second `1` flips switch 0 back off. Processing `2` (`010_2`) flips switch 1 on; seeing the second `2` flips switch 1 back off. Only `4` (`100_2`) appears once, so switch 2 stays on and the final switch pattern reads `100_2` (`4`), regardless of how the elements are interleaved.

### Why the Baseline Fails

A hash map or hash set counts element frequencies in $O(n)$ time, but it stores up to $\lceil n / 2 \rceil$ distinct keys in memory, violating the $O(1)$ auxiliary space requirement. Sorting the array in place groups duplicates adjacently in $O(1)$ extra space (for heapsort), but it requires $O(n \log n)$ time and mutates the input array.

### The Mathematical Invariant

For any fixed-width integers $x$, $y$, and $z$, bitwise XOR ($\oplus$) forms an abelian group with identity element $0$ in which every element is its own inverse:

$$
x \oplus x = 0, \qquad x \oplus 0 = x, \qquad x \oplus y = y \oplus x, \qquad (x \oplus y) \oplus z = x \oplus (y \oplus z)
$$

In the algorithm, these four identities mean a single scalar accumulator (`xorSum`) can fold the entire array in one left-to-right pass while cancelling every matching pair in place as if duplicates were adjacent in memory. Every pair collapses to $0$, leaving the sole unpaired element intact:

```
xorSum = 0
for num in nums: xorSum = xorSum xor num
return xorSum
```

<div class="callout keyidea">
<span class="label">Key idea</span>

XOR accumulates the modulo-2 parity of every bit position simultaneously across all 32 bits in a single register. Any integer occurring an even number of times contributes 0 to every bit's parity, so the accumulator converges to the unique odd-multiplicity element in $O(n)$ time and $O(1)$ space.

</div>

### Intermediate State Progression (`nums = [4, 1, 2, 1, 2]`)

| Step | Element (`num`) | Binary (`num`) | Accumulator (`xorSum`) | Binary (`xorSum`) | Active Unpaired Set |
|------|-----------------|----------------|------------------------|-------------------|---------------------|
| Init | - | - | `0` | `000` | $\emptyset$ |
| 1 | `4` | `100` | `0 ^ 4 = 4` | `100` | $\{4\}$ |
| 2 | `1` | `001` | `4 ^ 1 = 5` | `101` | $\{4, 1\}$ |
| 3 | `2` | `010` | `5 ^ 2 = 7` | `111` | $\{4, 1, 2\}$ |
| 4 | `1` | `001` | `7 ^ 1 = 6` | `110` | $\{4, 2\}$ (pair `1` cancelled) |
| 5 | `2` | `010` | `6 ^ 2 = 4` | `100` | $\{4\}$ (pair `2` cancelled) |

Although intermediate values (`5`, `7`, `6`) do not equal any input element, the accumulator always encodes the exact XOR of the currently unpaired elements.

## Approach 1: Hash Map or Set ($O(n)$ Space)

Tracking frequencies or inserting and removing elements in a hash set finds the unique element in $O(n)$ time, but violates the $O(1)$ auxiliary space constraint.

## Approach 2: XOR Accumulation (Optimal)

```kotlin
class SingleNumber {
    /**
     * @param nums every element appears twice except one
     * @return     the element that appears once
     */
    fun singleNumber(nums: IntArray): Int {
        var xorSum = 0
        nums.forEach { xorSum = xorSum xor it }   // pairs cancel, singleton survives
        return xorSum
    }
}
```

```java
public class SingleNumber {
    /**
     * @param nums every element appears twice except one
     * @return     the element that appears once
     */
    public int singleNumber(int[] nums) {
        int xor = 0;

        for (int num : nums) xor ^= num;          // pairs cancel, singleton survives
        return xor;
    }
}
```

```cpp
#include <vector>

class SingleNumber {
public:
    /**
     * @param nums every element appears twice except one
     * @return     the element that appears once
     */
    int singleNumber(std::vector<int>& nums) {
        int xorSum = 0;

        for (int num : nums) xorSum ^= num;       // pairs cancel, singleton survives
        return xorSum;
    }
};
```

```python
def single_number(nums: list[int]) -> int:
    """
    @param nums: every element appears twice except one
    @return:     the element that appears once
    """
    xor = 0

    for num in nums:
        xor ^= num                   # pairs cancel, singleton survives

    return xor
```

```rust
impl Solution {
    /// @param nums every element appears twice except one
    /// @return     the element that appears once
    pub fn single_number(nums: Vec<i32>) -> i32 {
        nums.into_iter().fold(0, |acc, x| acc ^ x) // pairs cancel, singleton survives
    }
}
```

## Step-by-Step Analysis

```kotlin
var xorSum = 0
nums.forEach { xorSum = xorSum xor it }
return xorSum
```

- **Identity initialization (`xorSum = 0`):** Zero is the additive identity for XOR ($0 \oplus x = x$), so the first element is stored unaltered.
- **Pair cancellation (`xorSum = xorSum xor it`):** Because $x \oplus x = 0$, every value appearing twice cancels its own bit contributions without explicit tracking or removal structures.
- **Order independence:** Commutativity and associativity guarantee that $4 \oplus 1 \oplus 2 \oplus 1 \oplus 2 = 4 \oplus (1 \oplus 1) \oplus (2 \oplus 2) = 4$. Any value with even multiplicity cancels to 0, while the sole value with odd multiplicity remains.
- **Constant state:** A single integer accumulator captures the entire parity state across all bit positions simultaneously, converging to the unique element regardless of how pairs are distributed.

Because XOR performs bitwise addition modulo 2 without carries, identical values cancel each other in place until only the unpaired element remains.

## Dry Run

**Input:** `nums = [4,1,2,1,2]`.

```
xor = 0
4  -> xor = 0 ^ 4  = 4
1  -> xor = 4 ^ 1  = 5
2  -> xor = 5 ^ 2  = 7
1  -> xor = 7 ^ 1  = 6
2  -> xor = 6 ^ 2  = 4

Output: 4 ✓
```

Although intermediate values fluctuate, associativity guarantees that the paired terms cancel ($4 \oplus (1 \oplus 1) \oplus (2 \oplus 2) = 4$) regardless of interleaving.

## Complexity

**Time.** A single linear pass:

$$
T(n) = O(n)
$$

**Space.** One scalar accumulator:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Single Number II:** Every element appears three times except one, solved by accumulating per-bit counts modulo 3.
- **Single Number III** ([16.4](single-number-iii.md)): Two unique elements, solved by XOR followed by a lowbit partition.
- **Missing Number:** Computing the XOR of all array elements together with all indices $0 \dots n$ cancels present values and isolates the missing integer.
- **Interview follow-up:** "Why does XOR satisfy the constant-space requirement when a hash map does not?" A hash map must store every unseen element until its duplicate arrives, requiring $O(n)$ memory. XOR encodes the bitwise parity of all elements seen so far inside a single integer register, cancelling duplicates algebraically with $O(1)$ space.
