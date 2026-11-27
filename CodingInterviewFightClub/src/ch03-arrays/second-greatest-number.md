# Second Greatest Number

> **Source:** [`src/main/kotlin/facebook/SecondGreatestNumber.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/facebook/SecondGreatestNumber.kt)
> **Pattern:** descending sort and rightmost adjacent swap · **Core page**

## The Problem

Given a mutable list `digits` containing decimal digits ($0$ through $9$), rearrange all digits to form the **second greatest** integer possible, that is, the largest integer strictly smaller than the maximum permutation of `digits`.

If no strictly smaller arrangement exists (for example, when fewer than two digits are given or all digits are identical), return `null` (or an empty optional / sentinel `-1`).

- Constraints: $0 \le n \le 9$ (so the resulting decimal number fits in a signed 32-bit integer), $0 \le \text{digits}[i] \le 9$.

## Examples

```
Example 1
Input:  digits = [1, 2, 3, 5, 6, 9]
Output: 965312
Explanation:
  Largest possible number:        965321
  Second largest possible number: 965312 (obtained by swapping the last two distinct digits 2 and 1).

Example 2
Input:  digits = [5, 5, 5]
Output: null
Explanation: All digits are equal, so only one distinct permutation (555) exists.

Example 3
Input:  digits = [1, 4, 4, 9]
Output: 9414
Explanation:
  Largest possible number:        9441
  Scanning from right to left, digits[3] = 1 < digits[2] = 4.
  Swapping positions 2 and 3 yields 9414, which is strictly smaller than 9441 and larger than 9144 or 4941.
```

<figure>
<img src="../figures/ch03_second_greatest_number.svg" alt="Second Greatest Number diagram"/>
</figure>

## Intuition

Consider `digits = [1, 4, 4, 9]`. Sorting the digits in descending order produces the unique largest permutation: `9, 4, 4, 1`, representing `9441`. To obtain the next smaller number, the decrease must occur at the **least significant** (rightmost) place value possible, because lowering a higher place value (such as the thousands digit `9` or hundreds digit `4`) reduces the number by hundreds or thousands, whereas swapping the rightmost pair of distinct digits reduces it by only a small multiple of a lower power of $10$.

Inspecting `9, 4, 4, 1` from right to left, the pair `(4, 1)` at indices `(2, 3)` satisfies `digits[3] < digits[2]`. Swapping them produces `9, 4, 1, 4` (`9414`). Now consider `digits = [1, 2, 2, 9]`, whose descending order is `9, 2, 2, 1`: swapping indices `(2, 3)` gives `9212`. What about `digits = [1, 1, 4, 9]`, whose descending order is `9, 4, 1, 1`? The rightmost pair `(1, 1)` at indices `(2, 3)` is equal, so swapping them leaves the number unchanged. Moving one step left reaches `(4, 1)` at indices `(1, 2)`, where `digits[2] = 1 < digits[1] = 4`. Swapping indices `1` and `2` produces `9, 1, 4, 1` (`9141`).

Formally, let $d_0 \ge d_1 \ge \dots \ge d_{n-1}$ be the digits sorted in non-increasing order. Let $i$ be the largest index in $\{1, \dots, n - 1\}$ such that $d_i < d_{i - 1}$:

- **Existence:** If no such $i$ exists, then $d_0 = d_1 = \dots = d_{n - 1}$, so every permutation is identical and no second greatest number exists.
- **Structure of the suffix:** Because $i$ is the *largest* index with $d_i < d_{i - 1}$, all digits in the suffix $d_i, d_{i + 1}, \dots, d_{n - 1}$ are equal to $d_i$ (if any adjacent pair in the suffix were strictly decreasing, it would have been chosen first).
- **Optimality of swapping $d_{i - 1}$ and $d_i$:** Any strictly smaller permutation must reduce some position $k \le i - 1$ (permuting the all-equal suffix $d_i \dots d_{n - 1}$ changes nothing). Reducing a position $k < i - 1$ leaves the prefix before $i - 1$ strictly smaller than keeping $d_0 \dots d_{i - 2}$ intact. Therefore, an optimal permutation must keep $d_0 \dots d_{i - 2}$ fixed and place the largest possible digit strictly less than $d_{i - 1}$ at position $i - 1$, which is $d_i$. Finally, the remaining suffix $\{d_{i - 1}, d_i, \dots, d_i\}$ must be arranged in descending order to maximize the tail, which places $d_{i - 1}$ immediately at index $i$ followed by the remaining copies of $d_i$. That exact configuration is achieved by a single adjacent swap between $d_{i - 1}$ and $d_i$.

<div class="callout keyidea">
<span class="label">Key idea</span>

After sorting <code>digits</code> in descending order, every digit after the rightmost strict drop <code>digits[i - 1] &gt; digits[i]</code> is identical to <code>digits[i]</code>. Consequently, swapping the single adjacent pair <code>(i - 1, i)</code> automatically places the largest valid replacement at <code>i - 1</code> and leaves the suffix <code>[i..n - 1]</code> sorted in descending order, producing the exact previous lexicographical permutation in one swap.

</div>

The table below traces the descending sort and right-to-left scan on `digits = [1, 1, 4, 9]`:

| Step | Action | `i` | Comparison | Array state | Outcome |
|---|---|---|---|---|---|
| 0 | Sort descending | `-` | `-` | `[9, 4, 1, 1]` | Maximum permutation `9411` |
| 1 | Scan right-to-left | `3` | `digits[3] < digits[2]` (`1 < 1`) | `[9, 4, 1, 1]` | `false`, continue left |
| 2 | Scan right-to-left | `2` | `digits[2] < digits[1]` (`1 < 4`) | `[9, 1, 4, 1]` | `true`, swap `(1, 2)` and return `9141` |

<div class="callout warn">
<span class="label">Leading Zeros and Integer Range</span>

If the input contains zeros such as <code>[0, 1]</code>, the largest permutation is <code>10</code> and swapping indices <code>(0, 1)</code> produces <code>[0, 1]</code>, which parses to integer <code>1</code> (dropping the leading zero). If the caller requires the result to preserve the exact digit count without leading zeros, an additional check <code>digits[0] != 0</code> is needed after the swap. Likewise, for lists with more than 9 digits, the decimal value can overflow a 32-bit signed integer and should be returned as a <code>String</code> or 64-bit integer.

</div>

## Approach 1: Baseline (Enumerate All Permutations)

Generating all unique permutations of `digits`, converting each to an integer, sorting them in descending order, and returning the second element guarantees correctness. However, an array of $n$ distinct digits has $n!$ permutations, taking $O(n \cdot n!)$ time and $O(n!)$ space. Because only the immediate predecessor of the maximum permutation is needed, full enumeration performs exponential unnecessary work.

## Approach 2: Descending Sort and Rightmost Drop Swap (Optimal)

```kotlin
class SecondGreatestNumber {

    fun secondGreatestNumber(digits: MutableList<Int>): Int? {
        digits.sortBy{ -it }
        for (i in digits.size - 1 downTo 1) {
            if (digits[i] < digits[i - 1]) {
                // Swap the values
                digits[i] = digits[i - 1].also { digits[i - 1] = digits[i] }
                return digits.joinToString("").toInt()
            }
        }

        return null
    }

    companion object {
        @JvmStatic
        fun main(args: Array<String>) {
            val test = SecondGreatestNumber()

            println(test.secondGreatestNumber(mutableListOf(1,2,3,5,6,9)))

        }
    }
}
```

```java
import java.util.Arrays;

public class SecondGreatestNumber {
    public Integer secondGreatestNumber(int[] digits) {
        Arrays.sort(digits);

        // Reverse in place to obtain descending order.
        for (int l = 0, r = digits.length - 1; l < r; l++, r--) {
            int tmp = digits[l];
            digits[l] = digits[r];
            digits[r] = tmp;
        }

        for (int i = digits.length - 1; i >= 1; i--) {
            if (digits[i] < digits[i - 1]) {
                int tmp = digits[i];
                digits[i] = digits[i - 1];
                digits[i - 1] = tmp;

                int value = 0;

                for (int d : digits) {
                    value = value * 10 + d;
                }

                return value;
            }
        }

        return null;
    }
}
```

```cpp
#include <algorithm>
#include <functional>
#include <optional>
#include <vector>

class SecondGreatestNumber {
public:
    std::optional<int> secondGreatestNumber(std::vector<int> digits) {
        std::sort(digits.begin(), digits.end(), std::greater<int>());

        for (std::size_t i = digits.size(); i-- > 1;) {
            if (digits[i] < digits[i - 1]) {
                std::swap(digits[i], digits[i - 1]);

                int value = 0;

                for (int d : digits) {
                    value = value * 10 + d;
                }

                return value;
            }
        }

        return std::nullopt;
    }
};
```

```python
from typing import Optional

def second_greatest_number(digits: list[int]) -> Optional[int]:
    digits = sorted(digits, reverse=True)

    for i in range(len(digits) - 1, 0, -1):
        if digits[i] < digits[i - 1]:
            digits[i], digits[i - 1] = digits[i - 1], digits[i]
            value = 0

            for d in digits:
                value = value * 10 + d

            return value

    return None
```

```rust
impl Solution {
    pub fn second_greatest_number(mut digits: Vec<i32>) -> Option<i32> {
        digits.sort_unstable_by(|a, b| b.cmp(a));

        for i in (1..digits.len()).rev() {
            if digits[i] < digits[i - 1] {
                digits.swap(i, i - 1);

                let mut value = 0;

                for d in digits {
                    value = value * 10 + d;
                }

                return Some(value);
            }
        }

        None
    }
}
```

## Dry Run

**Input:** `digits = [1, 2, 3, 5, 6, 9]`.

```
sort descending -> [9, 6, 5, 3, 2, 1]
i=5: digits[5]=1 < digits[4]=2 -> true
     swap(4, 5) -> [9, 6, 5, 3, 1, 2]
     build int  -> 965312
return 965312
```

**Input:** `digits = [1, 1, 4, 9]`.

```
sort descending -> [9, 4, 1, 1]
i=3: digits[3]=1 < digits[2]=1 -> false
i=2: digits[2]=1 < digits[1]=4 -> true
     swap(1, 2) -> [9, 1, 4, 1]
     build int  -> 9141
return 9141
```

## Complexity

**Time.** Sorting $n$ digits takes $O(n \log n)$ time, and the right-to-left scan plus integer construction takes $O(n)$ time:

$$
T(n) = O(n \log n)
$$

Because digits lie in the fixed alphabet $\{0, \dots, 9\}$, counting sort reduces the total runtime to $O(n)$.

**Space.** $O(1)$ auxiliary space beyond the mutable input list (or $O(n)$ if the input is copied or joined into a string).

## Variants and Follow-Ups

- **Linear-Time Counting Sort Variant:** Count frequencies of digits `0` through `9` in a 10-element array, reconstruct the descending digit sequence in $O(n)$ time, and perform the same rightmost swap for $O(n)$ total time.
- **$k$-th Greatest Number (Permutation Unranking):** Generalizing from $k = 2$ to arbitrary $k$ uses factoradic / multinomial counting to pick each digit from left to right in $O(n \cdot 10)$ time instead of enumerating $k$ permutations.
- **Previous Permutation with One Swap (LeetCode 1053):** Given an arbitrary (not necessarily sorted) array `arr`, finding the lexicographically largest permutation strictly smaller than `arr` obtainable in a single swap requires locating the rightmost descent `arr[i - 1] > arr[i]` and swapping `arr[i - 1]` with the leftmost occurrence of the largest value strictly less than `arr[i - 1]` to its right.
