# 12.16 Next Greater Element III

> **Source**: [`src/main/kotlin/array/Combinatorics/NextGreaterElement_III.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/Combinatorics/NextGreaterElement_III.kt)
> **Pattern**: next-permutation in digits · **Core page**

## The Problem

Given a positive 32-bit integer `n`, find the smallest 32-bit integer strictly greater than `n` that uses the exact same digits. Return `-1` if no such 32-bit integer exists.

- Constraints: $1 \le n \le 2^{31} - 1$.

## Examples

```
Input:  n = 12         -> Output: 21
Input:  n = 21         -> Output: -1
Input:  n = 1999999999 -> Output: -1   (next permutation 9199999999 exceeds 32-bit signed Int)
```

<figure>
<img src="../figures/ch12_next_greater_element_iii.svg" alt="Next Greater Element III diagram"/>
</figure>

## Intuition: Next Permutation on the Digit Sequence

Generating all permutations of the $d = \lfloor \log_{10} n \rfloor + 1$ decimal digits of `n` and selecting the smallest integer strictly greater than `n` inspects up to $10! = 3{,}628{,}800$ arrangements for a 10-digit integer. Even sorting the digit permutations requires $O(d! \log(d!))$ work.

The mathematical invariant that reduces this to $O(\log n)$ time is the **order isomorphism between positive fixed-length decimal strings and integers**: among integers with the same digit multiset (and hence the same digit count), numerical order is identical to lexicographic order of their digit arrays. Therefore, the smallest integer strictly greater than `n` with the same digits is precisely the Narayana-Pandita lexicographic successor of `n`'s digit array ([12.10](next-permutation.md)), subject to a 32-bit signed overflow bound.

<div class="callout keyidea">
<span class="label">Key idea</span>

Applying the three-step Narayana-Pandita procedure to the decimal digit array of `n` finds the rightmost ascent `digits[i] < digits[i + 1]`, swaps `digits[i]` with the rightmost strictly larger digit in the non-increasing suffix, and reverses the suffix. If no ascent exists, `n` is already the maximum permutation of its digits and the answer is `-1`.

</div>

```kotlin
val digits = n.toString().toCharArray()

var i = digits.size - 2
while (i >= 0 && digits[i] >= digits[i + 1]) i--      // the descent
if (i < 0) return -1                                   // already max permutation

var j = digits.size - 1
while (digits[j] <= digits[i]) j--                     // the next-larger digit
swap(digits, i, j)

digits.reverse(i + 1, digits.size)                     // smallest suffix

val result = digits.concatToString().toLong()
return if (result > Int.MAX_VALUE) -1 else result.toInt()
```

Tracing `n = 230241` alongside the overflow boundary `n = 1999999999` illustrates every phase of the algorithm:

| Input `n` | Step 1: Pivot `i` | Step 2: Swap `j` | After Swap | Step 3: Reverse Suffix | 32-Bit Range Check | Output |
|-----------|-------------------|------------------|------------|------------------------|--------------------|--------|
| `230241` | `i = 3` (`2 < 4`) | `j = 4` (`4 > 2`) | `230421` | `230412` | `<= 2147483647` | `230412` |
| `21` | `i = -1` (none) | N/A | N/A | N/A | Already maximal | `-1` |
| `1999999999` | `i = 0` (`1 < 9`) | `j = 9` (`9 > 1`) | `9999999991` | `9199999999` | `> 2147483647` | `-1` |

<div class="callout warn">
<span class="label">32-bit overflow trap</span>

A valid 32-bit signed integer can have a lexicographic digit successor that exceeds $2^{31} - 1 = 2{,}147{,}483{,}647$ (for example, `1999999999` advances to `9199999999`). Parsing directly into a 32-bit `Int` throws a `NumberFormatException` or overflows; parsing into a 64-bit `Long` (or using Rust's checked `s.parse::<i32>().ok()`) handles the overflow boundary cleanly and returns `-1`.

</div>

## Approach 1: Next Permutation on Digits (Optimal)

```kotlin
class NextGreaterElement_III {
    /**
     * @param n input number
     * @return  next number with the same digits, or -1
     */
    fun nextGreaterElement(n: Int): Int {
        val digits = n.toString().toCharArray()

        var i = digits.size - 2
        while (i >= 0 && digits[i] >= digits[i + 1]) i--
        if (i < 0) return -1

        var j = digits.size - 1
        while (digits[j] <= digits[i]) j--

        val tmp = digits[i]
        digits[i] = digits[j]
        digits[j] = tmp

        digits.reverse(i + 1, digits.size)

        val result = digits.concatToString().toLong()
        return if (result > Int.MAX_VALUE) -1 else result.toInt()
    }
}
```

```java
public class NextGreaterElementIII {
    /**
     * @param n input number
     * @return  next number with the same digits, or -1
     */
    public int nextGreaterElement(int n) {
        char[] digits = String.valueOf(n).toCharArray();

        int i = digits.length - 2;
        while (i >= 0 && digits[i] >= digits[i + 1]) i--;
        if (i < 0) return -1;

        int j = digits.length - 1;
        while (digits[j] <= digits[i]) j--;

        char tmp = digits[i];
        digits[i] = digits[j];
        digits[j] = tmp;

        reverse(digits, i + 1, digits.length - 1);

        long result = Long.parseLong(new String(digits));
        return result > Integer.MAX_VALUE ? -1 : (int) result;
    }

    private void reverse(char[] a, int l, int r) {
        while (l < r) {
            char t = a[l];
            a[l++] = a[r];
            a[r--] = t;
        }
    }
}
```

```cpp
#include <string>
#include <algorithm>
#include <climits>

class NextGreaterElementIII {
public:
    /**
     * @param n input number
     * @return  next number with the same digits, or -1
     */
    int nextGreaterElement(int n) {
        std::string digits = std::to_string(n);

        int i = digits.size() - 2;
        while (i >= 0 && digits[i] >= digits[i + 1]) i--;
        if (i < 0) return -1;

        int j = digits.size() - 1;
        while (digits[j] <= digits[i]) j--;

        std::swap(digits[i], digits[j]);
        std::reverse(digits.begin() + i + 1, digits.end());

        long result = std::stol(digits);
        return result > INT_MAX ? -1 : (int)result;
    }
};
```

```python
def next_greater_element(n: int) -> int:
    """
    @param n: input number
    @return:  next number with the same digits, or -1
    """
    digits = list(str(n))

    i = len(digits) - 2
    while i >= 0 and digits[i] >= digits[i + 1]:
        i -= 1
    if i < 0:
        return -1

    j = len(digits) - 1
    while digits[j] <= digits[i]:
        j -= 1

    digits[i], digits[j] = digits[j], digits[i]
    digits[i + 1:] = reversed(digits[i + 1:])

    result = int("".join(digits))
    return result if result <= 2**31 - 1 else -1
```

```rust
impl Solution {
    /// @param n input number
    /// @return  next number with the same digits, or -1
    pub fn next_greater_element(n: i32) -> i32 {
        let mut digits = n.to_string().into_bytes();

        let Some(i) = (0..digits.len().saturating_sub(1))
            .rposition(|k| digits[k] < digits[k + 1])
        else {
            return -1;
        };

        let j = (i + 1..digits.len())
            .rfind(|&k| digits[k] > digits[i])
            .unwrap_or(i + 1);

        digits.swap(i, j);
        digits[i + 1..].reverse();

        String::from_utf8(digits)
            .ok()
            .and_then(|s| s.parse::<i32>().ok())
            .unwrap_or(-1)
    }
}
```

## Dry Run

**Input:** `n = 12`.

```
digits [1,2].  i: 1 >= 2? no -> i=0.  j: 2 <= 1? no -> j=1.
swap(0,1) -> [2,1].  reverse(1..) -> [2,1].  result 21 ✓

Input: n = 21: i: 2 >= 1 -> i=0.  1 >= 2? no -> i=-1 -> return -1 ✓
Input: n = 1999999999: next is 9199999999 > Int.MAX -> -1 ✓
```

## Complexity

**Time.** Proportional to the number of decimal digits:

$$
T = O(\log n)
$$

**Space.** Storage for the digit array:

$$
S = O(\log n)
$$

## Variants and Follow-Ups

- **Next Permutation** ([12.10](next-permutation.md)): The underlying general-purpose array algorithm reused here.
- **Follow-up question:** Why perform the 32-bit overflow check after computing the permutation? The next lexicographic permutation of a valid 32-bit integer may exceed $2^{31} - 1$ (for example, `1999999999` advances to `9199999999`). Parsing into a 64-bit integer (or using a checked 32-bit parse) detects overflow cleanly and returns `-1`.
