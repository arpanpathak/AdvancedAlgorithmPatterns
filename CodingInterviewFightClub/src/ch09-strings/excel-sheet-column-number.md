# 9.35 Excel Sheet Column Number

> **Source**: [`src/main/kotlin/string/ExcelSheetToColumnNumber.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ExcelSheetToColumnNumber.kt)
> **Pattern**: base-26 decoding · **Core page**

## The Problem

Given a string `columnTitle` representing a spreadsheet column header (where `'A'` maps to 1, `'B'` to 2, ..., `'Z'` to 26, `'AA'` to 27, and `'AB'` to 28), return its corresponding positive integer column number.

- Constraints: $1 \le |columnTitle| \le 7$; uppercase English letters `'A'` through `'Z'` only; the result fits within a signed 32-bit integer.

## Examples

```
Input:  columnTitle = "AB"
Output: 28
Explanation: Each letter maps to 1..26 ('A' = 1, 'B' = 2).
             In bijective base 26: 1 * 26^1 + 2 * 26^0 = 26 + 2 = 28.
```

```
Input:  columnTitle = "ZY"
Output: 701
Explanation: 'Z' maps to 26 and 'Y' maps to 25.
             In bijective base 26: 26 * 26^1 + 25 * 26^0 = 676 + 25 = 701.
```

<figure>
<img src="../figures/ch09_excel_sheet_column_number.svg" alt="Excel Sheet Column Number diagram"/>
</figure>

## Intuition: Horner's Method in Bijective Base 26

Reading `columnTitle = "AB"` works just like reading a decimal number `"28"` from left to right, except each new letter shifts the running total by a factor of `26` instead of `10` and the letters `'A'` through `'Z'` represent digits `1` through `26` (with no zero). Starting from `0`, reading `'A'` (`1`) gives `0 * 26 + 1 = 1`; reading `'B'` (`2`) shifts `1` into the 26s place and adds `2`, producing `1 * 26 + 2 = 28`. On `"ZY"`, reading `'Z'` (`26`) gives `26`, and reading `'Y'` (`25`) yields `26 * 26 + 25 = 701`.

Let $n = |columnTitle|$ be the length of the header. A brute-force baseline that enumerates column titles in order (`"A"`, `"B"`, ..., `"Z"`, `"AA"`, ...) while incrementing a counter until the generated string matches `columnTitle` spans $O(26^n)$ values, requiring over $2.1 \times 10^9$ steps for 7-letter inputs such as `"FXSHRXW"`. Even a direct right-to-left positional expansion that maintains a running power `base *= 26` introduces an overflow hazard on 7-character titles: after processing index `0`, updating `base` computes $26^7 = 8{,}031{,}810{,}176$, which exceeds the signed 32-bit integer limit $2^{31} - 1 = 2{,}147{,}483{,}647$.

Spreadsheet column titles form a bijective base-26 positional numeral system without a zero digit. For each 0-based index $i \in \{0, \dots, n - 1\}$, let $c_i$ be the character `columnTitle[i]`, let $d_i = (c_i - \text{'A'} + 1) \in \{1, \dots, 26\}$ be its numeric digit value, and let $N$ be the decoded column number. The value $N$ equals the polynomial:

$$
N = \sum_{i=0}^{n-1} d_i \cdot 26^{n - 1 - i} = (\cdots((0 \cdot 26 + d_0) \cdot 26 + d_1)\cdots) \cdot 26 + d_{n-1}
$$

The left-hand sum adds each digit times an explicit power of 26 from right to left, whereas the nested Horner form on the right updates a single accumulator `result = result * 26 + d_i` as the pointer advances left to right.

Evaluating the positional polynomial from right to left multiplies each digit by an increasing power of 26:

```kotlin
var base = 1
var sum = 0

for (i in columnTitle.length - 1 downTo 0) {
    sum += (columnTitle[i] - 'A' + 1) * base
    base *= 26
}
return sum
```

Factoring the polynomial via Horner's method evaluates the same sum from left to right using the recurrence `result = result * 26 + (ch - 'A' + 1)`, eliminating the auxiliary `base` multiplier and avoiding any intermediate computation of $26^n$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Excel column titles are bijective base-26 numerals over $\{1, \dots, 26\}$. Left-to-right Horner evaluation (`result = result * 26 + (ch - 'A' + 1)`) decodes any $n$-character header in $O(n)$ time and $O(1)$ space without computing explicit powers of 26.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Mapping `'A'` to `0` instead of `1` treats the header as standard base 26, which incorrectly decodes `"AA"` as `0` rather than `27`. In the right-to-left expansion, executing `base *= 26` on the final iteration of a 7-character title overflows a signed 32-bit integer because $26^7 > 2^{31} - 1$; left-to-right Horner evaluation stays strictly within the final answer's magnitude.

</div>

The following table traces left-to-right Horner evaluation on `columnTitle = "ABC"`:

| Step | Index `i` | Character `ch` | Digit `ch - 'A' + 1` | Recurrence `result * 26 + digit` | Updated `result` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | `-` | `-` | `-` | initial state | `0` |
| 1 | `0` | `'A'` | `1` | `0 * 26 + 1` | `1` |
| 2 | `1` | `'B'` | `2` | `1 * 26 + 2` | `28` |
| 3 | `2` | `'C'` | `3` | `28 * 26 + 3` | `731` |

## Approach 1: Right-to-Left Positional Expansion

Let $n = |columnTitle|$ be the length of the column title. Iterate from the last character to the first, accumulating `(ch - 'A' + 1) * base` and scaling `base` by 26 on each step. This runs in $O(n)$ time and $O(1)$ space, though `base` can overflow a 32-bit integer on the final iteration when $n = 7$ if not guarded.

## Approach 2: Left-to-Right Horner's Rule (Optimal)

Update `result = result * 26 + (ch - 'A' + 1)` left to right across the string. This eliminates the auxiliary `base` variable and avoids intermediate power-of-26 overflow.

```kotlin
class ExcelSheetToColumnNumber {
    /**
     * @param columnTitle column title
     * @return            column number
     */
    fun titleToNumber(columnTitle: String): Int {
        var result = 0

        for (ch in columnTitle) {
            result = result * 26 + (ch - 'A' + 1)
        }
        return result
    }
}
```

```java
public class ExcelSheetColumnNumber {
    /**
     * @param columnTitle column title
     * @return            column number
     */
    public int titleToNumber(String columnTitle) {
        int result = 0;

        for (char c : columnTitle.toCharArray()) {
            result = result * 26 + (c - 'A' + 1);
        }

        return result;
    }
}
```

```cpp
#include <string>

class ExcelSheetColumnNumber {
public:
    /**
     * @param columnTitle column title
     * @return            column number
     */
    int titleToNumber(std::string columnTitle) {
        int result = 0;

        for (char c : columnTitle) {
            result = result * 26 + (c - 'A' + 1);
        }

        return result;
    }
};
```

```python
def title_to_number(column_title: str) -> int:
    """
    @param column_title: column title
    @return:             column number
    """
    result = 0

    for ch in column_title:
        result = result * 26 + (ord(ch) - ord("A") + 1)

    return result
```

```rust
impl Solution {
    /// @param column_title column title
    /// @return             column number
    pub fn title_to_number(column_title: String) -> i32 {
        column_title.bytes().fold(0, |acc, b| acc * 26 + (b - b'A' + 1) as i32)
    }
}
```

## Implementation Walkthrough

```kotlin
fun titleToNumber(columnTitle: String): Int {
    var result = 0
    for (ch in columnTitle) {
        result = result * 26 + (ch - 'A' + 1)
    }
    return result
}
```

Reading `"AB"` left to right parallels parsing a decimal integer digit by digit: each incoming symbol shifts the accumulated value by one positional place. Here the radix is 26 and the digit set is `{'A' = 1, 'B' = 2, ..., 'Z' = 26}`.

- **1-based digit offset (`ch - 'A' + 1`).** Subtracting `'A'` yields a 0-based index (`'C' - 'A' = 2`), and adding `1` shifts the range to $1 \dots 26$ because bijective base-26 has no zero symbol.
- **Horner's recurrence (`result = result * 26 + value`).** On `"AB"`, reading `'A'` updates `result` from `0` to `1`. Reading `'B'` shifts `1` into the 26s place and adds `2`, yielding `1 * 26 + 2 = 28`, matching decimal parsing (`2 * 10 + 8 = 28`).
- **Equivalence to right-to-left expansion.** Multiplying each letter from right to left by $26^0, 26^1, 26^2, \dots$ computes the same polynomial (`2 * 1 + 1 * 26 = 28`). Forward Horner's rule is preferred because it requires one accumulator variable and a single forward pass.

For `"ZY"`, reading `'Z'` yields `26`, and reading `'Y'` computes `26 * 26 + 25 = 701`.

## Dry Run

**Input:** `columnTitle = "AB"`.

```
step | ch  | digit (ch - 'A' + 1) | result * 26 + digit | result
-----+-----+----------------------+---------------------+-------
init |  -  |          -           |          -          |    0
  1  | 'A' |          1           |      0 * 26 + 1     |    1
  2  | 'B' |          2           |      1 * 26 + 2     |   28

Output: 28 ✓
```

For `columnTitle = "ZY"`, step 1 sets `result = 0 * 26 + 26 = 26` and step 2 sets `result = 26 * 26 + 25 = 701`.

## Complexity

Let $n = |columnTitle|$ be the length of the input string.

**Time.** The forward loop processes each character once with constant arithmetic work:

$$
T(n) = O(n)
$$

**Space.** Only the single integer accumulator `result` is stored:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Excel Sheet Column Title**: The inverse encoding problem, which converts a positive integer back to a column title by decrementing the number by 1 before taking modulo 26 at each step.
- **Interview follow-up:** "How does this differ from standard base-26 notation?" Standard base-26 uses digits $0 \dots 25$, whereas Excel column titles use bijective base-26 with digits $1 \dots 26$ and no zero digit. Horner's rule still applies directly because each position contributes $(c - \text{'A'} + 1)$ scaled by its positional weight.
