# 9.36 Maximum Value After Insertion

> **Source:** [`src/main/kotlin/string/MaximumValueAfterInsertion.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/MaximumValueAfterInsertion.kt)
> **Pattern:** insertion position scan · **Core page**

## The Problem

Given a string `n` representing a very large integer (which may be positive or negative, with a leading `'-'` sign if negative) and a single integer digit `x` ($1 \le x \le 9$), insert `x` anywhere among the digits of `n` so that the resulting integer value is maximized, and return the result as a string. If `n` is negative, `x` cannot be inserted to the left of the leading `'-'` sign.

- Constraints: $1 \le |n| \le 10^5$; $1 \le x \le 9$; `n` has no leading zeros and represents a valid non-zero integer.

## Examples

```
Input:  n = "99", x = 9
Output: "999"
Explanation: Because n is positive, inserting 9 at index 0, 1, or 2 all yield "999".
             No digit in "99" is strictly less than 9, so appending at the end gives "999".
```

```
Input:  n = "-13", x = 2
Output: "-123"
Explanation: Because n is negative, maximizing the value means minimizing the magnitude.
             The possible insertions after '-' are "-213", "-123", and "-132".
             Inserting 2 before the first digit strictly greater than 2 ('3' at index 2) gives the smallest magnitude 123, hence "-123".
```

<figure>
<img src="../figures/ch09_maximum_value_after_insertion.svg" alt="Maximum Value After Insertion diagram"/>
</figure>

## Intuition: Greedy Left-to-Right Placement

Consider inserting `x = 2` into `n = "-13"` versus inserting `x = 9` into `n = "99"`. For the negative input `"-13"`, minimizing the magnitude produces the largest signed integer: placing `'2'` before `'1'` yields `"-213"` (worse), whereas skipping `'1'` and placing `'2'` before `'3'` yields `"-123"` (better than `"-132"`). For the non-negative input `"99"` with `x = 9`, no existing digit is smaller than `'9'`, so `'9'` goes at the end to form `"999"` (whereas for `"73"` with `x = 5`, placing `'5'` before `'3'` lifts the tens place to give `"753"`).

Converting `n` into a fixed-width integer fails immediately because `n` can contain up to $10^5$ digits, overflowing every 64-bit integer type. Generating all $|n| + 1$ candidate strings and taking the maximum via string comparison avoids overflow, yet costs $O(|n|^2)$ time and space, which reaches $10^{10}$ operations for $|n| = 10^5$.

The mathematical invariant that reduces the search to a single linear scan is base-10 positional weight dominance. Let $k$ be the number of digits in the magnitude of `n`, let $i \in [0, k - 1]$ be a zero-based digit index from left to right, and let $m$ index the remaining less-significant powers of $10$. Increasing the digit at position $i$ by at least $1$ adds at least $10^{k - 1 - i}$, which strictly exceeds the maximum possible contribution $\sum_{m = 0}^{k - 2 - i} 9 \cdot 10^m = 10^{k - 1 - i} - 1$ of all less-significant positions combined. Physically, this inequality means that improving a more-significant digit always beats any possible gain further right, so the algorithm scans `n` left to right and stops at the very first position where placing `x` strictly improves that digit:

- If `n` is non-negative, insert `x` immediately before the first digit strictly smaller than `x`.
- If `n` is negative, minimizing the magnitude maximizes the signed value; insert `x` immediately before the first digit strictly larger than `x` (skipping the leading `'-'` sign).
- If no such digit exists, append `x` at the end of `n`.

```kotlin
val isNegative = n[0] == '-'
val xChar = x.digitToChar()

val insertIndex = when (isNegative) {
    true -> (1 until n.length).firstOrNull { n[it] > xChar }
    false -> n.indices.firstOrNull { n[it] < xChar }
} ?: n.length

return n.substring(0, insertIndex) + xChar + n.substring(insertIndex)
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Positional weight dominance implies that the leftmost digit where `x` yields a strict improvement determines the globally optimal insertion point. A single $O(|n|)$ scan finds the first `n[i] < xChar` for non-negative inputs and the first `n[i] > xChar` (from index `1`) for negative inputs.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two boundary conditions are critical. First, for negative numbers, the scan must begin at index `1` so that `x` is placed after the `'-'` sign rather than before it. Second, the comparison must be strict (`<` or `>`, not `<=` or `>=`). Stopping on an equal digit can produce a suboptimal result: for `n = "-102"` and `x = 1`, inserting before `'1'` yields `"-1102"`, whereas skipping `'1'` and inserting before `'2'` yields `"-1012"`, which is strictly larger.

</div>

The following table traces the scan on `n = "-102"` with `x = 1` (negative case, strict inequality `n[i] > '1'`):

| Step | Index `i` | `n[i]` | Condition `n[i] > '1'` | Action |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `'-'` | Skipped (sign) | Start digit scan at `i = 1` |
| 2 | `1` | `'1'` | `'1' > '1'` is `false` | Skip equal digit |
| 3 | `2` | `'0'` | `'0' > '1'` is `false` | Continue scan |
| 4 | `3` | `'2'` | `'2' > '1'` is `true` | Insert `'1'` at index `3` -> `"-1012"` |

## Approach 1: Position Scan (Optimal)

```kotlin
class MaximumValueAfterInsertion {
    /**
     * @param n number string
     * @param x digit to insert
     * @return  maximized string
     */
    fun maxValue(n: String, x: Int): String {
        val isNegative = n[0] == '-'
        val xChar = x.digitToChar()

        val insertIndex = when (isNegative) {
            true -> (1 until n.length).firstOrNull { n[it] > xChar }
            false -> n.indices.firstOrNull { n[it] < xChar }
        } ?: n.length

        return n.substring(0, insertIndex) + xChar + n.substring(insertIndex)
    }
}
```

```java
public class MaximumValueAfterInsertion {
    /**
     * @param n number string
     * @param x digit to insert
     * @return  maximized string
     */
    public String maxValue(String n, int x) {
        boolean negative = n.charAt(0) == '-';
        char xc = (char) ('0' + x);

        int index = n.length();
        int start = negative ? 1 : 0;

        for (int i = start; i < n.length(); i++) {
            boolean better = negative ? n.charAt(i) > xc : n.charAt(i) < xc;
            if (better) {
                index = i;
                break;
            }
        }

        return n.substring(0, index) + xc + n.substring(index);
    }
}
```

```cpp
#include <string>

class MaximumValueAfterInsertion {
public:
    /**
     * @param n number string
     * @param x digit to insert
     * @return  maximized string
     */
    std::string maxValue(std::string n, int x) {
        bool negative = n[0] == '-';
        char xc = '0' + x;

        int index = n.size();
        int start = negative ? 1 : 0;

        for (int i = start; i < (int)n.size(); i++) {
            bool better = negative ? n[i] > xc : n[i] < xc;
            if (better) { index = i; break; }
        }

        return n.substr(0, index) + xc + n.substr(index);
    }
};
```

```python
def max_value(n: str, x: int) -> str:
    """
    @param n: number string
    @param x: digit to insert
    @return:  maximized string
    """
    negative = n[0] == "-"
    xc = str(x)
    start = 1 if negative else 0

    for i in range(start, len(n)):
        if (n[i] > xc) if negative else (n[i] < xc):
            return n[:i] + xc + n[i:]

    return n + xc
```

```rust
impl Solution {
    /// @param n number string
    /// @param x digit to insert
    /// @return  maximized string
    pub fn max_value(n: String, x: i32) -> String {
        let negative = n.starts_with('-');
        let xc = (b'0' + x as u8) as char;
        let start = usize::from(negative);

        let idx = n
            .char_indices()
            .skip(start)
            .find(|&(_, c)| if negative { c > xc } else { c < xc })
            .map_or(n.len(), |(i, _)| i);

        format!("{}{}{}", &n[..idx], xc, &n[idx..])
    }
}
```

## Dry Run

**Input:** `n = "-13", x = 2`.

```
negative.  scan from 1: '1' > '2'? no.  '3' > '2'? yes -> index 2.
"-1" + "2" + "3" = "-123" ✓
```

## Complexity

Let $L = |n|$ denote the length of the input string (written $n$ in the asymptotic bounds below).

**Time.** One left-to-right scan to locate the insertion index, followed by one linear-time substring concatenation:

$$
T(n) = O(n)
$$

**Space.** Linear memory for the newly constructed output string:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why does the sign invert the comparison?" For positive integers, placing a larger digit at a more significant position increases the value. For negative integers, a smaller magnitude yields a larger signed value, so the optimal placement is before the first digit strictly larger than `x`.
