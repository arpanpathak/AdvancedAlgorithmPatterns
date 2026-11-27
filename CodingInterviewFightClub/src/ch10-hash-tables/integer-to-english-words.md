# 10.14 Integer To English Words

> **Source:** [`src/main/kotlin/array/hashtable/IntegerToEnglishWords.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/IntegerToEnglishWords.kt)
> **Pattern:** digit-table recursion over 1000-blocks · **Core page**

## The Problem

Given a non-negative 32-bit signed integer `num`, convert it to its standard American English words representation using the short scale (`Thousand`, `Million`, `Billion`). Each word must be title-cased (capitalized first letter), adjacent words must be separated by a single space, and the output must contain no commas, hyphens, `"and"` conjunctions, or leading/trailing spaces. The value `0` maps to `"Zero"`.

- Constraints: $0 \le \text{num} \le 2^{31} - 1$ (up to $2{,}147{,}483{,}647$).

## Examples

```
Example 1
Input:  num = 123
Output: "One Hundred Twenty Three"
Explanation:
  num has a single 3-digit block: 123 = 1 * 100 + 20 + 3.
  Converting each part yields "One Hundred" + "Twenty" + "Three".

Example 2
Input:  num = 1234567
Output: "One Million Two Hundred Thirty Four Thousand Five Hundred Sixty Seven"
Explanation:
  Splitting into base-1000 blocks gives:
  1 (Million), 234 (Thousand), and 567 (units).
  Verbalizing each non-zero block with its scale suffix produces:
  "One Million" + "Two Hundred Thirty Four Thousand" + "Five Hundred Sixty Seven".

Example 3
Input:  num = 0
Output: "Zero"
Explanation:
  Zero is handled as the base case; all non-zero numbers omit silent zero blocks.
```

<figure>
<img src="../figures/ch10_integer_to_english_words.svg" alt="Integer To English Words diagram"/>
</figure>

## Intuition: Repeating the Three-Digit Converter Across Scale Blocks

Consider `num = 1,234,567`. Splitting the digits into comma-separated three-digit groups yields `1` (`Million`), `234` (`Thousand`), and `567` (units). Every group obeys the exact same three-digit phrasing grammar (`"One"`, `"Two Hundred Thirty Four"`, `"Five Hundred Sixty Seven"`), differing only by the scale label appended after it; meanwhile, an all-zero middle group such as the `000` in `1,000,567` is skipped completely so `"Zero Thousand"` is never emitted.

A direct digit-by-digit positional translation breaks down on English number names at two lexical boundaries. First, integers in $[11, 19]$ have irregular atomic names (`"Eleven"` through `"Nineteen"`) rather than regular decade-plus-unit compositions. Second, zero digits are silent and must suppress both their word and their scale suffix. A flat digit-level state machine therefore accumulates brittle look-ahead branches across decade and scale boundaries.

The structural invariant that resolves this irregularity is the base-$1000$ positional expansion of any non-negative integer $n$. Writing $i$ for the thousand-tier index (from $0$ up to the highest non-zero tier $k$) and $b_i$ for the $i$-th three-digit block coefficient ($0 \le b_i < 1000$):

$$
n = \sum_{i=0}^{k} b_i \cdot 1000^i, \quad 0 \le b_i < 1000.
$$

In the algorithm, this expansion means the outer `while` loop repeatedly extracts the least-significant block `b_i = n % 1000`, divides `n` by `1000`, skips the block when `b_i == 0`, and otherwise prepends `dfs(b_i)` followed by its scale suffix `thousands[i]` (`""`, `"Thousand"`, `"Million"`, or `"Billion"`). Within a single block $b < 1000$, `dfs(b)` partitions the domain into three disjoint intervals: $[1, 19]$ handled by direct lookup in `lessThan20`, $[20, 99]$ composed from `tens[b / 10]` and `lessThan20[b % 10]`, and $[100, 999]$ composed recursively as `lessThan20[b / 100]` followed by `"Hundred"` and `dfs(b % 100)`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Base-$1000$ radix decomposition factors English numeral generation into two orthogonal layers: a bounded recursive helper `dfs(b)` that verbalizes any three-digit block $0 \le b < 1000$ using `lessThan20` and `tens`, and an outer loop that peels `n % 1000` blocks and labels each non-zero block with `thousands[i]`.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

The loop invariant treats every zero block as silent (`""`), so `num == 0` must be intercepted upfront to return `"Zero"`. Likewise, omitting the `n % 1000 != 0` guard emits spurious scale names on inputs with empty middle tiers (such as `1,000,567`), and omitting `.trim()` leaves trailing spaces whenever a block remainder is zero (such as `20` or `100`).

</div>

Tracing `num = 1,000,567` shows how the outer loop extracts blocks least-significant-first, skips the empty thousand tier, and prepends formatted segments to restore reading order:

| Step | `n` (before) | `i` | `b = n % 1000` | `dfs(b)` | `thousands[i]` | `result` (after prepend) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `1000567` | `0` | `567` | `"Five Hundred Sixty Seven"` | `""` | `"Five Hundred Sixty Seven  "` |
| 2 | `1000` | `1` | `0` | *(skipped)* | `"Thousand"` | `"Five Hundred Sixty Seven  "` |
| 3 | `1` | `2` | `1` | `"One"` | `"Million"` | `"One Million Five Hundred Sixty Seven  "` |

Calling `.trim()` after the loop produces `"One Million Five Hundred Sixty Seven"`.

```kotlin
private val lessThan20 = arrayOf("", "One", ..., "Nineteen")
private val tens = arrayOf("", "", "Twenty", ..., "Ninety")
private val thousands = arrayOf("", "Thousand", "Million", "Billion")

fun numberToWords(num: Int): String {
    if (num == 0) return "Zero"

    var n = num; var result = StringBuilder(); var i = 0
    while (n > 0) {
        if (n % 1000 != 0) {
            result.insert(0, "${dfs(n % 1000)} ${thousands[i]} ")
        }
        n /= 1000; i++
    }
    return result.toString().trim()
}

fun dfs(num: Int): String = when {
    num == 0 -> ""
    num < 20 -> lessThan20[num]
    num < 100 -> "${tens[num / 10]} ${lessThan20[num % 10]}".trim()
    else -> "${lessThan20[num / 100]} Hundred ${dfs(num % 100)}".trim()
}
```

**Why `result.insert(0, ...)` is used.** The arithmetic loop extracts three-digit blocks from least significant to most significant via `% 1000`, whereas English prose orders blocks from most significant to least significant. Prepending each formatted block assembles the output in the correct order without a final reversal pass. The guard `n % 1000 != 0` omits empty blocks so that `1,000,000` does not emit `"Zero Thousand"`.

**Why `num < 20` requires a dedicated table.** Integers from 11 to 19 have irregular English names (such as `"Eleven"` rather than `"Ten One"`) and therefore require direct table lookup instead of tens-plus-units composition. The `tens` table covers multiples of ten from 20 to 90, and recursive `"Hundred"` composition handles values from 100 to 999.

## Approach 1: Iterative Extraction of 1000-Blocks (Reference Implementation, Optimal)

```kotlin
class IntegerToEnglishWords {
    private val lessThan20 = arrayOf(
        "", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
        "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen",
        "Seventeen", "Eighteen", "Nineteen"
    )
    private val tens = arrayOf("", "", "Twenty", "Thirty", "Forty", "Fifty",
        "Sixty", "Seventy", "Eighty", "Ninety")
    private val thousands = arrayOf("", "Thousand", "Million", "Billion")

    /**
     * @param num non-negative integer
     * @return    English words representation
     */
    fun numberToWords(num: Int): String {
        if (num == 0) return "Zero"

        var n = num
        var result = StringBuilder()
        var i = 0

        while (n > 0) {
            if (n % 1000 != 0) {
                result.insert(0, "${dfs(n % 1000)} ${thousands[i]} ")
            }
            n /= 1000
            i++
        }
        return result.toString().trim()
    }

    private fun dfs(num: Int): String {
        if (num == 0) return ""
        if (num < 20) return lessThan20[num]
        if (num < 100) return "${tens[num / 10]} ${lessThan20[num % 10]}".trim()
        return "${lessThan20[num / 100]} Hundred ${dfs(num % 100)}".trim()
    }
}
```

```java
public class IntegerToEnglishWords {
    private static final String[] LESS20 = {"", "One", "Two", "Three", "Four", "Five", "Six",
        "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen",
        "Sixteen", "Seventeen", "Eighteen", "Nineteen"};
    private static final String[] TENS = {"", "", "Twenty", "Thirty", "Forty", "Fifty",
        "Sixty", "Seventy", "Eighty", "Ninety"};
    private static final String[] THOUSANDS = {"", "Thousand", "Million", "Billion"};

    /**
     * @param num non-negative integer
     * @return    English words representation
     */
    public String numberToWords(int num) {
        if (num == 0) return "Zero";

        StringBuilder result = new StringBuilder();
        int i = 0;

        while (num > 0) {
            if (num % 1000 != 0) {
                result.insert(0, dfs(num % 1000) + " " + THOUSANDS[i] + " ");
            }
            num /= 1000;
            i++;
        }

        return result.toString().trim();
    }

    private String dfs(int num) {
        if (num == 0) return "";
        if (num < 20) return LESS20[num];
        if (num < 100) return (TENS[num / 10] + " " + LESS20[num % 10]).trim();
        return (LESS20[num / 100] + " Hundred " + dfs(num % 100)).trim();
    }
}
```

```cpp
#include <string>

class IntegerToEnglishWords {
    const char* less20[20] = {"", "One", "Two", "Three", "Four", "Five", "Six", "Seven",
        "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen",
        "Sixteen", "Seventeen", "Eighteen", "Nineteen"};
    const char* tens[10] = {"", "", "Twenty", "Thirty", "Forty", "Fifty",
        "Sixty", "Seventy", "Eighty", "Ninety"};
    const char* thousands[4] = {"", "Thousand", "Million", "Billion"};

    std::string dfs(int num) {
        if (num == 0) return "";
        if (num < 20) return less20[num];
        if (num < 100) return std::string(tens[num / 10]) + " " + less20[num % 10];
        return std::string(less20[num / 100]) + " Hundred " + dfs(num % 100);
    }

public:
    /**
     * @param num non-negative integer
     * @return    English words representation
     */
    std::string numberToWords(int num) {
        if (num == 0) return "Zero";

        std::string result;
        int i = 0;

        while (num > 0) {
            if (num % 1000 != 0) {
                result = dfs(num % 1000) + " " + thousands[i] + " " + result;
            }
            num /= 1000;
            i++;
        }
        // trim the trailing space
        while (!result.empty() && result.back() == ' ') result.pop_back();
        return result;
    }
};
```

```python
LESS20 = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
          "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen",
          "Seventeen", "Eighteen", "Nineteen"]
TENS = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]
THOUSANDS = ["", "Thousand", "Million", "Billion"]

def number_to_words(num: int) -> str:
    """
    @param num: non-negative integer
    @return:    English words representation
    """
    def dfs(n: int) -> str:
        if n == 0:
            return ""
        if n < 20:
            return LESS20[n]
        if n < 100:
            return (TENS[n // 10] + " " + LESS20[n % 10]).strip()

        return (LESS20[n // 100] + " Hundred " + dfs(n % 100)).strip()

    if num == 0:
        return "Zero"

    result = []
    i = 0

    while num > 0:
        if num % 1000 != 0:
            result.insert(0, dfs(num % 1000) + " " + THOUSANDS[i])
        num //= 1000
        i += 1

    return " ".join(result).strip()
```

```rust
impl Solution {
    /// @param num non-negative integer
    /// @return    English words representation
    pub fn number_to_words(num: i32) -> String {
        const LESS20: [&str; 20] = [
            "", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
            "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen",
            "Eighteen", "Nineteen",
        ];
        const TENS: [&str; 10] = [
            "", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety",
        ];
        const THOUSANDS: [&str; 4] = ["", "Thousand", "Million", "Billion"];

        fn dfs(n: i32) -> String {
            match n {
                0 => String::new(),
                1..=19 => LESS20[n as usize].to_string(),
                20..=99 => format!("{} {}", TENS[(n / 10) as usize], LESS20[(n % 10) as usize])
                    .trim()
                    .to_string(),
                _ => format!("{} Hundred {}", LESS20[(n / 100) as usize], dfs(n % 100))
                    .trim()
                    .to_string(),
            }
        }

        if num == 0 {
            return "Zero".to_string();
        }

        let mut parts = Vec::new();
        let (mut n, mut i) = (num, 0);

        while n > 0 {
            if n % 1000 != 0 {
                let block = format!("{} {}", dfs(n % 1000), THOUSANDS[i])
                    .trim()
                    .to_string();
                parts.push(block);
            }
            n /= 1000;
            i += 1;
        }
        parts.reverse();
        parts.join(" ")
    }
}
```

## Dry Run

**Input:** `num = 1234567`.

```
n = 1234567, i = 0
block 7:    n % 1000 = 567 -> dfs(567) = "Five Hundred Sixty Seven".  insert "Five Hundred Sixty Seven " (thousands[0] = "")
            n = 1234, i = 1
block 8:    n % 1000 = 234 -> dfs(234) = "Two Hundred Thirty Four".   insert "Two Hundred Thirty Four Thousand "
            n = 1, i = 2
block 9:    n % 1000 = 1   -> dfs(1) = "One".                          insert "One Million "

result.trim() = "One Million Two Hundred Thirty Four Thousand Five Hundred Sixty Seven" ✓
```

Prepending via `insert(0, ...)` reconciles the arithmetic extraction order with the reading order: blocks are peeled least-significant-first, yet each prepended block lands ahead of all less-significant blocks, placing `"One Million"` at the front and `"Five Hundred Sixty Seven"` at the end. The `n % 1000 != 0` guard skips empty middle blocks such as the `"000"` group in `1,000,123`.

## Complexity

**Time.** A 32-bit signed integer has at most four 1000-blocks, and each block requires bounded constant work:

$$
T = O(1)
$$

**Space.** The recursion depth is at most 3 and the output string length is bounded by a constant:

$$
S = O(1)
$$

## Variants and Follow-Ups

- **Roman To Integer / Integer To Roman** ([10.7](roman-to-integer.md), `hashtable/IntegerToRoman.kt`): members of the same table-driven numeral-conversion family.
- **Valid Number** (`string/ValidNumber.kt`): the inverse parsing problem, deciding whether an input string represents a valid numeric literal.
- **Interview follow-up:** "Why are three separate tables used?" The `lessThan20` table encodes irregular names from 1 to 19, `tens` encodes decade prefixes from 20 to 90, and `thousands` labels the base-1000 scale tiers. The base cases of `dfs` map one-to-one onto these tables, reflecting the lexical structure of English number names.
