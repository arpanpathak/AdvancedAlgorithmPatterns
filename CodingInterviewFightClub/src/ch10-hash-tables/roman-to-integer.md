# 10.7 Roman To Integer

> **Source:** [`src/main/kotlin/hashtable/RomanToInteger.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/hashtable/RomanToInteger.kt)
> **Pattern:** right-to-left accumulation · **Core page**

## The Problem

Given a valid Roman numeral string `s` representing an integer in the range $[1, 3999]$, convert `s` into its corresponding decimal integer value. Roman numerals combine seven symbols (`I = 1`, `V = 5`, `X = 10`, `L = 50`, `C = 100`, `D = 500`, `M = 1000`) under the *subtractive rule*: whenever a symbol of smaller value immediately precedes a symbol of larger value, the smaller value is subtracted rather than added (for example, `IV = 4`, `IX = 9`, `XL = 40`). Input strings have length $1 \le n \le 15$.

## Examples

```
Example 1
Input:  s = "III"
Output: 3
Explanation:
  Each 'I' has value 1 and no smaller symbol precedes a larger one:
  1 + 1 + 1 = 3.

Example 2
Input:  s = "LVIII"
Output: 58
Explanation:
  Symbols appear in non-increasing order: L = 50, V = 5, I = 1, I = 1, I = 1.
  Summing gives 50 + 5 + 1 + 1 + 1 = 58.

Example 3
Input:  s = "MCMXCIV"
Output: 1994
Explanation:
  Grouping subtractive pairs gives M (1000) + CM (1000 - 100 = 900)
  + XC (100 - 10 = 90) + IV (5 - 1 = 4) = 1000 + 900 + 90 + 4 = 1994.
```

<figure>
<img src="../figures/ch10_roman_to_integer.svg" alt="Roman To Integer diagram"/>
</figure>

## Intuition: Local Sign Determination via Right-to-Left Traversal

Consider scanning `s = "MCMXCIV"` from right to left while remembering the value of the previous symbol in `prevVal` (starting at `0`). At `'V'` (`5 >= 0`), add `5` (`sum = 5`). Moving left to `'I'` (`1 < 5`), the smaller symbol sits immediately before a larger one, so subtract `1` (`sum = 4`, resolving `IV`). Continuing left: `'C'` (`100 >= 1`) adds `100` (`104`), `'X'` (`10 < 100`) subtracts `10` (`94`, resolving `XC`), `'M'` (`1000 >= 10`) adds `1000` (`1094`), `'C'` (`100 < 1000`) subtracts `100` (`994`, resolving `CM`), and `'M'` (`1000 >= 100`) adds `1000` (`1994`).

Summing symbol values independently fails on subtractive pairs such as `IV` ($4$ rather than $6$) and `CM` ($900$ rather than $1100$). A left-to-right parser backed by an explicit table of all six subtractive two-character pairs (`IV`, `IX`, `XL`, `XC`, `CD`, `CM`) works in linear time, but hardcodes grammar special cases, allocates two-character substrings, and requires variable cursor strides (`i += 2` versus `i += 1`) with end-of-string boundary checks.

The structural invariant underlying valid Roman numerals is a local sign rule. Let $s = c_0 c_1 \dots c_{n-1}$ be a valid numeral of length $n$, let $v(c_i)$ denote the integer weight of symbol $c_i$ at index $i$, and let $\sigma_i \in \{-1, +1\}$ denote its sign. The numeral's decimal value is the signed sum:

$$
\sum_{i=0}^{n-1} \sigma_i \cdot v(c_i), \quad \sigma_i = \begin{cases} -1 & \text{if } i < n - 1 \text{ and } v(c_i) < v(c_{i+1}), \\\\ +1 & \text{otherwise.} \end{cases}
$$

In the algorithm, because $\sigma_i$ depends exclusively on the immediately following symbol $v(c_{i+1})$, scanning from right to left caches $v(c_{i+1})$ in a single scalar `prevVal` (initialized to `0`): at each index `i`, `cur >= prevVal` adds `cur` to `sum`, while `cur < prevVal` subtracts `cur`, then `prevVal` updates to `cur`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Traversing the numeral from right to left caches the decoded right neighbor in `prevVal`, reducing the entire Roman numeral grammar to a single local comparison (`cur >= prevVal` adds; `cur < prevVal` subtracts) with zero look-ahead bounds checks and zero hardcoded pair entries.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

The additive branch must test non-strict inequality (`cur >= prevVal`) rather than strict inequality (`cur > prevVal`). Repeated identical symbols such as `"III"` or `"XXX"` are always additive; using strict `>` would erroneously subtract every repeated symbol after the rightmost copy.

</div>

Tracing `s = "MCMXCIV"` from right to left (`i = 6` down to `0`) shows how `prevVal` resolves all three subtractive pairs (`IV`, `XC`, `CM`) using the single comparison:

| `i` | `s[i]` | `current` | `prevVal` (before) | `current >= prevVal` | Operation | `sum` (after) | `prevVal` (after) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `6` | `'V'` | `5` | `0` | `true` | `+5` | `5` | `5` |
| `5` | `'I'` | `1` | `5` | `false` | `-1` | `4` | `1` |
| `4` | `'C'` | `100` | `1` | `true` | `+100` | `104` | `100` |
| `3` | `'X'` | `10` | `100` | `false` | `-10` | `94` | `10` |
| `2` | `'M'` | `1000` | `10` | `true` | `+1000` | `1094` | `1000` |
| `1` | `'C'` | `100` | `1000` | `false` | `-100` | `994` | `100` |
| `0` | `'M'` | `1000` | `100` | `true` | `+1000` | `1994` | `1000` |

Left-to-right scanning with a one-character look-ahead is mathematically equivalent, but right-to-left traversal maintains a single scalar state variable `prevVal` without index-out-of-bounds guards. The constant symbol-to-integer dictionary (`I -> 1`, `V -> 5`, ..., `M -> 1000`) exemplifies the fixed lookup-table pattern introduced in [pattern-primer.md](pattern-primer.md), decoupling numeral semantics from control flow.

## Approach 1: Explicit Subtractive-Pair Table

A left-to-right parser can inspect two-character substrings against an explicit table of the six subtractive pairs (`IV`, `IX`, `XL`, `XC`, `CD`, `CM`), advancing the cursor by $2$ on a match and by $1$ otherwise. Although linear in time, this formulation requires two-character slicing, boundary checks, and hardcoded pair entries.

## Approach 2: Right-to-Left Accumulation with Previous-Value Comparison (Optimal)

```kotlin
class RomanToInteger {
    /**
     * @param s a valid Roman numeral
     * @return  the integer value
     */
    fun romanToInt(s: String): Int {
        val romanMap = mapOf(
            'I' to 1, 'V' to 5, 'X' to 10, 'L' to 50,
            'C' to 100, 'D' to 500, 'M' to 1000
        )

        var sum = 0
        var prevVal = 0
        for (i in s.length - 1 downTo 0) {        // right to left
            val current = romanMap[s[i]]!!

            if (current >= prevVal) sum += current      // normal: add
            else sum -= current                         // subtractive: subtract

            prevVal = current
        }
        return sum
    }
}
```

```java
import java.util.*;

public class RomanToInteger {
    private static final Map<Character, Integer> VALUES = Map.of(
        'I', 1, 'V', 5, 'X', 10, 'L', 50, 'C', 100, 'D', 500, 'M', 1000);

    /**
     * @param s a valid Roman numeral
     * @return  the integer value
     */
    public int romanToInt(String s) {
        int sum = 0;
        int prev = 0;

        for (int i = s.length() - 1; i >= 0; i--) {    // right to left
            int cur = VALUES.get(s.charAt(i));
            if (cur >= prev) sum += cur;               // normal: add
            else sum -= cur;                           // subtractive: subtract
            prev = cur;
        }

        return sum;
    }
}
```

```cpp
#include <string>
#include <unordered_map>

class RomanToInteger {
    const std::unordered_map<char, int> VALUES = {
        {'I', 1}, {'V', 5}, {'X', 10}, {'L', 50},
        {'C', 100}, {'D', 500}, {'M', 1000}
    };

public:
    /**
     * @param s a valid Roman numeral
     * @return  the integer value
     */
    int romanToInt(std::string s) {
        int sum = 0;
        int prev = 0;

        for (int i = (int)s.size() - 1; i >= 0; i--) {  // right to left
            int cur = VALUES.at(s[i]);
            if (cur >= prev) sum += cur;               // normal: add
            else sum -= cur;                           // subtractive: subtract
            prev = cur;
        }

        return sum;
    }
};
```

```python
def roman_to_int(s: str) -> int:
    """
    @param s: a valid Roman numeral
    @return:  the integer value
    """
    values = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}

    total = 0
    prev = 0

    for c in reversed(s):            # right to left
        cur = values[c]
        if cur >= prev:
            total += cur             # normal: add
        else:
            total -= cur             # subtractive: subtract
        prev = cur

    return total
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param s a valid Roman numeral
    /// @return  the integer value
    pub fn roman_to_int(s: String) -> i32 {
        let values: HashMap<char, i32> = [
            ('I', 1), ('V', 5), ('X', 10), ('L', 50),
            ('C', 100), ('D', 500), ('M', 1000),
        ].into_iter().collect();

        let mut total = 0;
        let mut prev = 0;

        for c in s.chars().rev() {       // right to left
            let cur = values[&c];
            if cur >= prev { total += cur; }   // normal: add
            else { total -= cur; }             // subtractive: subtract
            prev = cur;
        }

        total
    }
}
```

## Dry run

**Input:** `s = "MCMXCIV"`.

```
values: M=1000 C=100 X=10 I=1 V=5

right to left:
'V' (5)   >= prev 0    -> sum = 5.        prev=5
'I' (1)   <  5         -> sum = 4.        prev=1   (subtractive: IV = 4)
'C' (100) >= 1         -> sum = 104.      prev=100
'X' (10)  <  100       -> sum = 94.       prev=10   (subtractive: XC = 90)
'M' (1000) >= 10       -> sum = 1094.     prev=1000
'C' (100) <  1000      -> sum = 994.      prev=100   (subtractive: CM = 900)
'M' (1000) >= 100      -> sum = 1994.     prev=1000

Output: 1994 ✓
```

Each subtractive symbol (`I`, `X`, or `C`) reverses its sign solely from comparing against the immediately preceding right-hand value `prev`, requiring neither a pair table nor look-ahead indexing. The single predicate `cur >= prev` captures the full semantics of valid Roman numerals.

## Complexity

**Time Complexity.** The loop visits each character of `s` once and performs one $O(1)$ table lookup and comparison:

$$
T(n) = O(n)
$$

**Space Complexity.** The symbol lookup table has a fixed cardinality of $7$ entries independent of input length:

$$
S(n) = O(1)
$$

## Variants & Follow-Ups

**Integer To Roman ([`src/main/kotlin/hashtable/IntegerToRoman.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/hashtable/IntegerToRoman.kt)).** The inverse conversion greedily subtracts the largest fitting value from a descending table of $13$ canonical symbols and subtractive pairs (`M`, `CM`, `D`, `CD`, ..., `I`), emitting the corresponding token at each step.

**Integer To English Words ([`src/main/kotlin/array/hashtable/IntegerToEnglishWords.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/IntegerToEnglishWords.kt)).** Converting integers into English words generalizes table-driven numeral decomposition across hierarchical base-$1000$ tiers (thousands, millions, billions).

**Excel Sheet Column Number ([`src/main/kotlin/string/ExcelSheetToColumnNumber.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ExcelSheetToColumnNumber.kt)).** Column labels implement a bijective base-$26$ positional numeral system without subtractive pairs, mapping characters to numeric weights and accumulating via Horner's method.

**Why the Additive Condition Uses `>=` Rather Than `>`.** A frequent interview question asks why the additive branch tests `cur >= prev` instead of strict inequality `cur > prev`. In valid Roman numerals, repeated identical symbols (such as `"III"` or `"XXX"`) appear exclusively in additive positions and sum together. Because the subtractive rule applies strictly when a smaller symbol precedes a larger one (`cur < prev`), its logical complement is `cur >= prev`; using strict `>` would erroneously subtract every repeated symbol after the rightmost copy.
