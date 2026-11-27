# 16.6 Sum Of All Subset XOR Totals

> **Source:** [`src/main/kotlin/bitset/SumOfAllSubsetXorTotal.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/bitset/SumOfAllSubsetXorTotal.kt)
> **Pattern:** bit-count formula · **Core page**

## The Problem

Given an array of positive integers `nums` of length $n$, define the **XOR total** of a subset as the bitwise XOR of all elements in that subset (with the XOR total of the empty subset defined as `0`). Return the **sum of the XOR totals across all $2^n$ subsets** of `nums`. Subsets selected from distinct index sets $S \subseteq \{0, 1, \dots, n - 1\}$ are counted separately even when they contain identical values.

- Constraints: $1 \le n \le 12$; $1 \le \text{nums}[i] \le 20$ (values fit in at most 20 bits).

## Examples

**Example 1:**
- `Input:` `nums = [1, 3]`
- `Output:` `6`
- `Explanation:` There are $2^2 = 4$ subsets of `[1, 3]`:
  - `{}` has XOR total `0`.
  - `{1}` has XOR total `1`.
  - `{3}` has XOR total `3`.
  - `{1, 3}` has XOR total `1 ^ 3 = 01_2 ^ 11_2 = 10_2 = 2`.
  Summing all four XOR totals yields `0 + 1 + 3 + 2 = 6`.

**Example 2:**
- `Input:` `nums = [5, 1, 6]`
- `Output:` `28`
- `Explanation:` There are $2^3 = 8$ subsets of `[5, 1, 6]`:
  - `{}`: `0`
  - `{5}`: `5`, `{1}`: `1`, `{6}`: `6`
  - `{5, 1}`: `5 ^ 1 = 4`, `{5, 6}`: `5 ^ 6 = 3`, `{1, 6}`: `1 ^ 6 = 7`
  - `{5, 1, 6}`: `5 ^ 1 ^ 6 = 2`
  Summing all eight XOR totals gives `0 + 5 + 1 + 6 + 4 + 3 + 7 + 2 = 28`.

<figure>
<img src="../figures/ch16_sum_of_all_subset_xor_totals.svg" alt="Sum Of All Subset XOR Totals diagram"/>
</figure>

## Intuition: Counting Per-Bit Contributions Without Enumeration

Consider `nums = [1, 3]` (`01_2`, `11_2`), which has $2^2 = 4$ subsets: `{}` (XOR `0`), `{1}` (XOR `1`), `{3}` (XOR `3`), and `{1, 3}` (XOR `2`), summing to `6`. Inspecting one bit column at a time reveals a clean symmetry: bit 0 (value `1`) is set in exactly half of the subsets (`{1}` and `{3}`), contributing $1 \times 2 = 2$; bit 1 (value `2`) is also set in exactly half of the subsets (`{3}` and `{1, 3}`), contributing $2 \times 2 = 4$. Adding those per-bit contributions yields $2 + 4 = 6$ without listing a single subset.

### Why the Baseline Fails

An $n$-element array possesses $2^n$ subsets. Enumerating every subset via backtracking or bitmask iteration requires $\Theta(2^n)$ time (or $\Theta(n \cdot 2^n)$ if each subset XOR is recomputed from scratch). While $n \le 12$ permits exponential enumeration in small benchmarks, the exponential baseline fails to exploit linearity across bit positions and becomes intractable as soon as $n > 25$.

### The Mathematical Invariant

Let $n$ be the length of `nums`, let $S \subseteq \text{nums}$ range over all $2^n$ subsets, let $\bigoplus_{x \in S} x$ denote the XOR total of the elements in $S$, and let $\bigvee_{x \in \text{nums}} x$ denote the bitwise OR of all elements in `nums`. Because addition is linear and XOR operates independently on each bit position $i$, the total sum equals the sum over all bit positions $i$ of $2^i$ multiplied by the number of subsets whose XOR total has bit $i$ set:

> If at least one element of `nums` has bit $i$ set, then **exactly half** of all subsets ($2^{n-1}$) have bit $i$ set in their XOR total. If no element has bit $i$ set, then zero subsets have bit $i$ set.

**Proof by pairing (involution):** Fix one element $e \in \text{nums}$ that has bit $i$ set. Partition all $2^n$ subsets into $2^{n-1}$ disjoint pairs $(S, S \cup \{e\})$ where $e \notin S$. Because XORing with $e$ flips bit $i$, exactly one subset in each pair has bit $i$ set in its XOR total. Consequently, every bit $i$ present in the bitwise OR of all elements contributes exactly $2^i \times 2^{n-1}$ to the final sum:

$$
\sum_{S \subseteq \text{nums}} \bigoplus_{x \in S} x \;=\; \left(\bigvee_{x \in \text{nums}} x\right) \cdot 2^{n-1}
$$

In the algorithm, this closed form collapses exponential subset enumeration into one linear pass that accumulates the bitwise OR into `result`, followed by a single left shift `result << (n - 1)` that scales every active bit position by $2^{n-1}$ at once.

<div class="callout keyidea">
<span class="label">Key idea</span>

Taking the bitwise OR of every element captures every bit position that appears at least once. Shifting that union left by $n - 1$ multiplies every active bit weight $2^i$ by $2^{n-1}$ simultaneously, collapsing an $O(2^n)$ enumeration into a single $O(n)$ scan.

</div>

### Intermediate State Progression (`nums = [5, 1, 6]`, $n = 3$)

| Step | Element (`num`) | Binary (`num`) | Running OR (`result`) | Active Bit Positions |
|------|-----------------|----------------|-----------------------|----------------------|
| Init | - | - | `000` (0) | $\emptyset$ |
| 1 | `5` | `101` | `101` (5) | $\{0, 2\}$ |
| 2 | `1` | `001` | `101` (5) | $\{0, 2\}$ |
| 3 | `6` | `110` | `111` (7) | $\{0, 1, 2\}$ |
| Final | Shift left by $n - 1 = 2$ | `7 << 2` | `11100` (28) | Each active bit appears in $2^2 = 4$ subsets |

```kotlin
var result = 0
for (num in nums) result = result or num    // which bits appear at all
return result shl (nums.size - 1)           // each such bit is set in 2^(n-1) subsets
```

**Role of `shl (n - 1)`:** If bit $i$ is set in `result`, its contribution to the sum is $2^i \cdot 2^{n-1} = 2^{i + n - 1}$, which equals placing that bit at position $i + n - 1$. Shifting `result` left by $n - 1$ computes the combined contribution of all active bits in a single instruction.

## Approach 1: Enumerate All $2^n$ Subsets ($O(2^n)$)

Recursive backtracking (include or exclude each element while maintaining a running XOR) computes the answer directly in $O(2^n)$ time, serving as the exponential baseline replaced by the closed-form formula.

## Approach 2: Per-Bit Contribution Formula (Optimal)

```kotlin
class SumOfAllSubsetXorTotal {
    /**
     * @param nums input array
     * @return     sum of XOR totals over all subsets
     */
    fun subsetXORSum(nums: IntArray): Int {
        var result = 0
        // Capture each bit that is set in any of the elements
        for (num in nums) {
            result = result or num
        }
        // Each such bit is set in exactly 2^(n-1) subset XOR totals
        return result shl (nums.size - 1)
    }
}
```

```java
public class SumOfAllSubsetXorTotals {
    /**
     * @param nums input array
     * @return     sum of XOR totals over all subsets
     */
    public int subsetXORSum(int[] nums) {
        int result = 0;

        for (int num : nums) result |= num;        // which bits appear at all
        return result << (nums.length - 1);        // each is set in 2^(n-1) subsets
    }
}
```

```cpp
#include <vector>

class SumOfAllSubsetXorTotals {
public:
    /**
     * @param nums input array
     * @return     sum of XOR totals over all subsets
     */
    int subsetXORSum(std::vector<int>& nums) {
        int result = 0;

        for (int num : nums) result |= num;        // which bits appear at all
        return result << (nums.size() - 1);        // each is set in 2^(n-1) subsets
    }
};
```

```python
def subset_xor_sum(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     sum of XOR totals over all subsets
    """
    result = 0

    for num in nums:
        result |= num                  # which bits appear at all

    return result << (len(nums) - 1)   # each is set in 2^(n-1) subsets
```

```rust
impl Solution {
    /// @param nums input array
    /// @return     sum of XOR totals over all subsets
    pub fn subset_xor_sum(nums: Vec<i32>) -> i32 {
        let result = nums.iter().fold(0, |acc, &x| acc | x); // which bits appear at all
        result << (nums.len() - 1)                           // each is set in 2^(n-1) subsets
    }
}
```

## Step-by-Step Analysis

```kotlin
var result = 0
for (num in nums) {
    result = result or num
}
return result shl (nums.size - 1)
```

- **Bitwise OR union (`result = result or num`):** Accumulates every bit position that is set in at least one input element. Any bit position that is 0 across all elements remains 0 in every subset XOR and contributes nothing.
- **Simultaneous scaling (`shl (nums.size - 1)`):** Each active bit $i$ appears in $2^{n-1}$ subset XOR totals, contributing $2^i \cdot 2^{n-1} = 2^{i+n-1}$. Left-shifting `result` by $n - 1$ multiplies the sum of all active bit weights by $2^{n-1}$ in one operation.
- **Pairing invariant:** Fixing one element $e$ containing bit $i$ partitions all $2^n$ subsets into $2^{n-1}$ pairs $(S, S \cup \{e\})$, with exactly one subset per pair having bit $i$ set in its XOR total.

For `nums = [1, 3]`, both bit 0 and bit 1 are active (`result = 3`), and $n - 1 = 1$, yielding `3 << 1 = 6`, which matches the explicit enumeration $0 + 1 + 3 + 2 = 6$.

## Dry Run

**Input:** `nums = [1,3]` (binary `01`, `11`), `n = 2`.

```
OR = 1 | 3 = 3 (bits 0 and 1 both appear).
answer = 3 << (2 - 1) = 3 << 1 = 6 ✓
```

Verification by enumeration: the subsets are `{}` (0), `{1}` (1), `{3}` (3), and `{1, 3}` ($1 \oplus 3 = 2$), giving a total of $0 + 1 + 3 + 2 = 6$. Bit 0 is set in `{1}` and `{3}` (2 of 4 subsets, or $2^{n-1}$), and bit 1 is set in `{3}` and `{1, 3}` (also 2 of 4 subsets). Each active bit contributes $2^{n-1}$ times its place value.

## Complexity

**Time.** One linear pass over the array:

$$
T(n) = O(n)
$$

**Space.** One scalar accumulator:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Subsets and Combination Sum** ([12.1](../ch12-backtracking/subsets.md)): Backtracking enumeration patterns that serve as the exponential baseline when a closed-form per-bit decomposition does not exist.
- **Per-bit contribution decomposition:** Many problems asking for a sum of bitwise operations over all pairs or subsets decompose linearly by analyzing each bit position independently.
- **Interview follow-up:** "Why do exactly $2^{n-1}$ subsets have bit $i$ set in their XOR total?" Select any single element $e$ with bit $i$ set and pair every subset $S$ (not containing $e$) with $S \cup \{e\}$. Because adding $e$ toggles bit $i$ in the XOR total, exactly one subset in each of the $2^{n-1}$ pairs has bit $i$ set.
