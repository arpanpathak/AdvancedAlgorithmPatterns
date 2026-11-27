# 3.25 Plus One

> **Source:** [`src/main/kotlin/math/PlusOne.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/PlusOne.kt)
> **Pattern:** right-to-left carry propagation · **Core page**

## The Problem

Given a non-negative integer represented as a big-endian array `digits` of decimal digits (most significant digit at index `0`, least significant digit at index `n - 1`, with no leading zeros except for `0` itself), increment the integer by `1` and return the resulting array of digits. If adding `1` propagates a carry past index `0`, prepend `1` so the returned array has length $n + 1$.

- Constraints: $1 \le n \le 100$; $0 \le \text{digits}[i] \le 9$.

## Examples

```
Example 1
Input:  digits = [1, 2, 3]
Output: [1, 2, 4]
Explanation: The array represents 123. Adding 1 to the least significant digit 3 gives 4
  with no carry, producing [1, 2, 4].

Example 2
Input:  digits = [9, 9, 9]
Output: [1, 0, 0, 0]
Explanation: Adding 1 to 999 produces a carry at every position (9 + 1 = 10), turning all
  three 9s into 0 and prepending a new leading digit 1 to represent 1000.
```

<figure>
<img src="../figures/ch03_plus_one.svg" alt="Plus One diagram"/>
</figure>

## Intuition: Carry Termination at the First Non-Nine Digit

Think of incrementing `digits` as advancing a mechanical odometer from right to left. On `[1, 2, 3]`, adding `1` to the rightmost wheel turns `3` into `4` and stops immediately, returning `[1, 2, 4]`. On `[9, 9, 9]`, the rightmost `9` rolls over to `0` and pushes a carry of `1` one wheel to the left; the middle `9` and leftmost `9` each roll over to `0` in turn, leaving `[0, 0, 0]` with a leftover carry that forces a new leading `1` to produce `[1, 0, 0, 0]`.

For an input array `digits` of length $n$, a baseline strategy that converts `digits` into a native integer, adds `1`, and splits the result back into decimal digits fails under the problem constraints. Because `digits` can hold up to $n = 100$ decimal digits, the represented value reaches $10^{100} - 1$, far exceeding the range of a 64-bit unsigned integer ($\approx 1.84 \times 10^{19}$). Arithmetic must therefore operate directly on the base-10 positional representation.

Adding `1` to a big-endian decimal array is a restricted case of elementary addition in which the incoming carry at the rightmost position (`digits.lastIndex`) is `1` and no second multi-digit operand exists. As the scan moves from right to left across index `i` (from `n - 1` down to `0`):

- **Case 1 (`digits[i] < 9`):** Adding the carry `1` produces `digits[i] + 1 <= 9`, so the outgoing carry becomes `0`. Because no further position to the left can change, the algorithm increments `digits[i]` in place and returns immediately.
- **Case 2 (`digits[i] == 9`):** Adding the carry `1` produces `10`, so `digits[i]` wraps to `0` and an outgoing carry of `1` propagates to position `i - 1`.
- **Loop exhaustion (all digits were `9`):** If the loop finishes index `0` without returning, every digit in the $n$-digit input was `9` and has now been reset to `0`. The original value was $10^n - 1$, so the incremented value is $10^n$: the algorithm allocates an array of length $n + 1$ with a leading `1` followed by $n$ zeros.

<div class="callout keyidea">
<span class="label">Key idea</span>

When adding <code>1</code> to a base-10 array, an explicit <code>carry</code> variable is unnecessary: the carry remains identically <code>1</code> for as long as the loop continues, and drops to <code>0</code> at the first digit strictly smaller than <code>9</code>, triggering an immediate return.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

The all-nines input (such as <code>[9]</code> or <code>[9, 9, 9]</code>) is the sole case where the output length increases from <code>n</code> to <code>n + 1</code>. Because every element in <code>digits</code> has already been zeroed by the loop, allocating an array of length <code>n + 1</code> with index <code>0</code> set to <code>1</code> (or prepending <code>1</code>) produces the exact result without copying non-zero digits.

</div>

The table below traces two contrasting inputs: a partial carry (`[1, 2, 9]`) and a full-length overflow (`[9, 9, 9]`):

| Input | Step (`i`) | `digits[i]` (before) | Branch Taken | Array State (after) | Status |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `[1, 2, 9]` | `i = 2` | `9` | `== 9`: set to `0`, carry `1` | `[1, 2, 0]` | continue |
| `[1, 2, 9]` | `i = 1` | `2` | `< 9`: increment to `3` | `[1, 3, 0]` | return immediately |
| `[9, 9, 9]` | `i = 2` | `9` | `== 9`: set to `0`, carry `1` | `[9, 9, 0]` | continue |
| `[9, 9, 9]` | `i = 1` | `9` | `== 9`: set to `0`, carry `1` | `[9, 0, 0]` | continue |
| `[9, 9, 9]` | `i = 0` | `9` | `== 9`: set to `0`, carry `1` | `[0, 0, 0]` | loop ends |
| `[9, 9, 9]` | Post-loop | - | prepend `1` | `[1, 0, 0, 0]` | return |

This right-to-left termination logic translates directly to the following loop:

```kotlin
for (i in digits.lastIndex downTo 0) {
    if (digits[i] < 9) {
        digits[i]++
        return digits
    }
    digits[i] = 0
}
return intArrayOf(1) + digits     // all 9s: [9,9,9] -> [1,0,0,0]
```

## Approach 1: Integer Conversion (Overflow Risk)

Parsing the digit array into a fixed-width integer type, adding one, and converting back fails for arrays of length up to 100 because the value exceeds 64-bit integer limits.

## Approach 2: In-Place Carry Propagation (Optimal)

```kotlin
class PlusOne {
    /**
     * @param digits digit array
     * @return      digits + 1
     */
    fun plusOne(digits: IntArray): IntArray {
        for (i in digits.lastIndex downTo 0) {
            if (digits[i] < 9) {
                digits[i]++
                return digits
            }
            digits[i] = 0
        }
        return intArrayOf(1) + digits
    }
}
```

```java
public class PlusOne {
    /**
     * @param digits digit array
     * @return      digits + 1
     */
    public int[] plusOne(int[] digits) {
        for (int i = digits.length - 1; i >= 0; i--) {
            if (digits[i] < 9) {
                digits[i]++;
                return digits;
            }
            digits[i] = 0;
        }

        int[] result = new int[digits.length + 1];
        result[0] = 1;
        return result;
    }
}
```

```cpp
#include <vector>

class PlusOne {
public:
    /**
     * @param digits digit array
     * @return      digits + 1
     */
    std::vector<int> plusOne(std::vector<int>& digits) {
        for (int i = digits.size() - 1; i >= 0; i--) {
            if (digits[i] < 9) {
                digits[i]++;
                return digits;
            }
            digits[i] = 0;
        }

        digits.insert(digits.begin(), 1);
        return digits;
    }
};
```

```python
def plus_one(digits: list[int]) -> list[int]:
    """
    @param digits: digit array
    @return:       digits + 1
    """

    for i in range(len(digits) - 1, -1, -1):
        if digits[i] < 9:
            digits[i] += 1
            return digits
        digits[i] = 0

    return [1] + digits
```

```rust
impl Solution {
    /// @param digits digit array
    /// @return      digits + 1
    pub fn plus_one(mut digits: Vec<i32>) -> Vec<i32> {
        for d in digits.iter_mut().rev() {
            if *d < 9 {
                *d += 1;
                return digits;
            }
            *d = 0;
        }

        digits.insert(0, 1);
        digits
    }
}
```

## Execution Walkthrough

```kotlin
for (i in digits.lastIndex downTo 0) {
    if (digits[i] < 9) {
        digits[i]++
        return digits
    }
    digits[i] = 0
}
return intArrayOf(1) + digits
```

Incrementing an integer stored as decimal digits mirrors manual addition: start at the units place on the right and propagate a carry of `1` leftward only when a digit rolls over from `9`.

- **Right-to-left traversal (`lastIndex downTo 0`):** The increment applies at the least significant digit, and any resulting carry propagates toward more significant positions.
- **Carry termination (`if (digits[i] < 9)`):** Any digit strictly below `9` absorbs the carry without overflow. Incrementing it and returning immediately handles the common case in $O(1)$ time, since most inputs do not end in a long sequence of `9`s.
- **Carry propagation (`digits[i] = 0`):** When a digit equals `9`, adding `1` produces `10`, setting the current position to `0` and carrying `1` to the next position on the left.
- **Overflow allocation (`intArrayOf(1) + digits`):** If the loop completes without returning, every digit was `9` and has been reset to `0`. Prepending a leading `1` produces the exact result (for example, `[9,9,9]` becomes `[1,0,0,0]`). This is the sole case requiring an allocation of size $n + 1$.

For `[9,9,9]`, indices 2, 1, and 0 each roll over from `9` to `0`, and prepending `1` yields `[1,0,0,0]`. For `[1,2,3]`, index 2 increments from `3` to `4` and returns `[1,2,4]` in a single iteration.

## Dry Run

**Input:** `digits = [9,9,9]`.

```
i=2: 9 -> 0.  i=1: 9 -> 0.  i=0: 9 -> 0.  loop ends -> [1,0,0,0] ✓
Input: [1,2,3]: i=2: 3 -> 4.  return [1,2,4] ✓
```

## Complexity

**Time.** Letting $n$ denote the length of `digits`, the scan runs in $O(n)$ time in the worst case (when all digits are `9`), and $O(1)$ amortized across uniform inputs:

$$
T(n) = O(n)
$$

Each iteration either terminates immediately at the first digit below `9` or zeroes a `9` and moves one index left, visiting at most $n$ positions.

**Space.** $O(1)$ auxiliary space in place, or $O(n)$ when all digits are `9` and a new array of length $n + 1$ must be allocated:

$$
S(n) = O(1)
$$

In-place updates modify `digits` directly without extra buffers, reserving the $n + 1$ output allocation exclusively for the all-nines overflow case.

## Variants and Follow-Ups

- **Add Two Numbers** ([Section 4.7](../ch04-linked-lists/add-two-numbers.md)): Generalizes digit-by-digit carry propagation to two arbitrary-length operands stored in linked lists.
- **Interview follow-up:** "Why does the loop return early in most executions?" Only a `9` propagates a carry. Any digit smaller than `9` absorbs the increment locally and terminates the scan. The all-nines input is the only case requiring a new leading digit.
