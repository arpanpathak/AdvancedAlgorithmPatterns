# 11.29 Maximum Swap

> **Source**: [`src/main/kotlin/array/greedy/MaximumSwap.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/greedy/MaximumSwap.kt)
> **Pattern**: last-position max swap · **Core page**

## The Problem

Given a non-negative base-10 integer `num`, perform **at most one** swap between two digits of `num` (choosing any two digit positions `i` and `j`, or performing zero swaps if `num` is already maximal) and return the **maximum possible integer** obtainable.

- Constraints: $0 \le \text{num} \le 10^8$.

## Examples

```
Example 1:
Input:  num = 2736
Output: 7236
Explanation:
  Swapping digit '2' (thousands place) with digit '7' (hundreds place) increases the value
  from 2736 to 7236. No other single swap produces a larger integer.

Example 2:
Input:  num = 9973
Output: 9973
Explanation:
  The digits are already in non-increasing order from left to right, so any swap would
  decrease the value. Performing zero swaps preserves the maximum value 9973.

Example 3:
Input:  num = 1993
Output: 9913
Explanation:
  Swapping index 0 ('1') with the earlier '9' at index 1 gives 9193, whereas swapping
  index 0 with the rightmost '9' at index 2 gives 9913. Choosing the rightmost occurrence
  of the largest digit maximizes the result.
```

<figure>
<img src="../figures/ch11_maximum_swap.svg" alt="Maximum Swap diagram"/>
</figure>

## Intuition: Swapping the Leftmost Improvable Digit

Start with `num = 2736`. Swapping the leftmost digit `'2'` with `'7'` immediately adds `5000` (yielding `7236`), whereas any swap among the remaining digits `'7'`, `'3'`, and `'6'` can alter at most the hundreds place. On `num = 98368`, the leading `'9'` and `'8'` already have no larger digit to their right, so the first improvable position is `'3'` at index `2`; the largest digit to its right is `'8'` at index `4`, so swapping indices `2` and `4` yields `98863`.

For a number with $m$ decimal digits, an exhaustive baseline tries all $\binom{m}{2}$ pairs of digit indices, swaps each pair, parses the resulting integer, and tracks the maximum, taking $O(m^3)$ time. While small for 32-bit integers, that approach ignores the strict positional dominance of base-10 notation.

In positional notation, increasing the digit at index `i` ($0 \le i < m$) by even $1$ adds $10^{m - 1 - i}$, which strictly exceeds any possible improvement obtainable by swapping digits strictly to the right of `i`. This positional dominance dictates a direct greedy scan: find the *leftmost* index `i` for which a strictly larger digit value $d > \text{digits}[i]$ exists in `digits[i + 1..m - 1]`, and promote the *largest* such digit $d \in \{0, \dots, 9\}$ into position `i`. When that largest digit $d$ occurs multiple times to the right of `i`, swapping `digits[i]` with its *rightmost* occurrence `last[d]` places the smaller displaced digit `digits[i]` at the lowest positional weight, maximizing the resulting integer.

Recording `last[d]` as the rightmost index of each decimal digit $d \in \{0, \dots, 9\}$ turns the search into a left-to-right scan over `i` that probes candidate digits $d$ from `9` down to `digits[i] + 1` and performs the swap on the first hit with `last[d] > i`. Tracing `num = 98368` (with `last`: `3 -> 2`, `6 -> 3`, `8 -> 4`, `9 -> 0`):

| Index `i` | `digits[i]` | Candidates `d` probed (`9` down to `digits[i] + 1`) | First `last[d] > i` | Decision | Resulting value |
| --- | --- | --- | --- | --- | --- |
| `0` | `'9'` | none | none | Already maximal; advance | `98368` |
| `1` | `'8'` | `9` (`last[9] = 0 <= 1`) | none | No larger digit to the right; advance | `98368` |
| `2` | `'3'` | `9` (`0 <= 2`), `8` (`last[8] = 4 > 2`) | `d = 8` at index `4` | Swap indices `2` and `4`; return | `98863` |

<div class="callout keyidea">
<span class="label">Key idea</span>

Positional weight strictly prioritizes the leftmost improvable index `i`. Pairing `i` with the *rightmost* occurrence of the largest digit $d > \text{digits}[i]$ maximizes both the positive gain at index `i` and the retained value at the lower-order position receiving `digits[i]`.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Tie-breaking among duplicate maximum digits is critical. For `num = 1993`, swapping index `0` (`'1'`) with the earlier `'9'` at index `1` yields `9193`, whereas swapping with the rightmost `'9'` at index `2` yields `9913`. The lookup table `last[d]` must store the *last* occurrence of each digit rather than the first.

</div>

The last-index lookup reduces the swap search to at most $10$ constant-time checks per digit:

```kotlin
fun maximumSwap(num: Int): Int {
    val digits = num.toString().toCharArray()
    val last = IntArray(10)

    for (i in digits.indices) last[digits[i] - '0'] = i

    for (i in digits.indices) {
        for (d in 9 downTo digits[i] - '0' + 1) {
            if (last[d] > i) {
                swap(digits, i, last[d])
                return digits.concatToString().toInt()
            }
        }
    }
    return num
}
```

## Approach 1: Last-Index Greedy Swap (Optimal)

Store the rightmost index of every digit `0..9`, then scan from the most significant digit to the least significant digit and perform the first valid swap with the largest available digit to the right.

```kotlin
class MaximumSwap {
    /**
     * @param num input number
     * @return    max after one swap
     */
    fun maximumSwap(num: Int): Int {
        val digits = num.toString().toCharArray()
        val last = IntArray(10)

        for (i in digits.indices) last[digits[i] - '0'] = i

        for (i in digits.indices) {
            for (d in 9 downTo digits[i] - '0' + 1) {
                if (last[d] > i) {
                    val tmp = digits[i]
                    digits[i] = digits[last[d]]
                    digits[last[d]] = tmp

                    return digits.concatToString().toInt()
                }
            }
        }
        return num
    }
}
```

```java
public class MaximumSwap {
    /**
     * @param num input number
     * @return    max after one swap
     */
    public int maximumSwap(int num) {
        char[] digits = String.valueOf(num).toCharArray();
        int[] last = new int[10];

        for (int i = 0; i < digits.length; i++) last[digits[i] - '0'] = i;

        for (int i = 0; i < digits.length; i++) {
            for (int d = 9; d > digits[i] - '0'; d--) {
                if (last[d] > i) {
                    char tmp = digits[i];
                    digits[i] = digits[last[d]];
                    digits[last[d]] = tmp;
                    return Integer.parseInt(new String(digits));
                }
            }
        }

        return num;
    }
}
```

```cpp
#include <string>
#include <vector>

class MaximumSwap {
public:
    /**
     * @param num input number
     * @return    max after one swap
     */
    int maximumSwap(int num) {
        std::string digits = std::to_string(num);
        std::vector<int> last(10, -1);

        for (int i = 0; i < (int)digits.size(); i++) last[digits[i] - '0'] = i;

        for (int i = 0; i < (int)digits.size(); i++) {
            for (int d = 9; d > digits[i] - '0'; d--) {
                if (last[d] > i) {
                    std::swap(digits[i], digits[last[d]]);
                    return std::stoi(digits);
                }
            }
        }

        return num;
    }
};
```

```python
def maximum_swap(num: int) -> int:
    """
    @param num: input number
    @return:    max after one swap
    """
    digits = list(str(num))
    last = {int(d): i for i, d in enumerate(digits)}

    for i, d in enumerate(digits):
        for candidate in range(9, int(d), -1):
            if last.get(candidate, -1) > i:
                j = last[candidate]
                digits[i], digits[j] = digits[j], digits[i]
                return int("".join(digits))

    return num
```

```rust
impl Solution {
    /// @param num input number
    /// @return    max after one swap
    pub fn maximum_swap(num: i32) -> i32 {
        let mut digits = num.to_string().into_bytes();
        let mut last = [None; 10];

        for (i, &b) in digits.iter().enumerate() {
            last[(b - b'0') as usize] = Some(i);
        }

        for i in 0..digits.len() {
            let curr = (digits[i] - b'0') as usize;

            for d in ((curr + 1)..=9).rev() {
                if let Some(j) = last[d].filter(|&j| j > i) {
                    digits.swap(i, j);
                    return String::from_utf8(digits)
                        .ok()
                        .and_then(|s| s.parse().ok())
                        .unwrap_or(num);
                }
            }
        }

        num
    }
}
```

## Dry Run

**Input:** `num = 2736`.

```
last: 2→0, 7→1, 3→2, 6→3.
i=0 ('2'): d=9..3: last[7]=1 > 0 -> swap digits[0] with digits[1] -> "7236" ✓
```

## Complexity

Let $m$ be the number of decimal digits in `num` ($m = O(\log_{10} \text{num})$).

**Time.** One pass to populate `last`, followed by at most $10$ constant-time candidate checks per digit:

$$
T(m) = O(m)
$$

**Space.** The digit array of length $m$ and the fixed 10-element index table:

$$
S(m) = O(m)
$$

## Variants and Follow-Ups

- **Choice of rightmost occurrence:** When the maximum available digit appears multiple times to the right of index `i`, swapping with its rightmost occurrence places the smaller displaced digit `digits[i]` at the lowest positional weight, yielding a strictly larger result than swapping with an earlier duplicate.
