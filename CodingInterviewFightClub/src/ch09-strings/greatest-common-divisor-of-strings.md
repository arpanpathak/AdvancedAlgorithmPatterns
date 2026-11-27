# 9.30 Greatest Common Divisor Of Strings

> **Source:** [`src/main/kotlin/string/GreatestCommonDivisorOfStrings.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/GreatestCommonDivisorOfStrings.kt)
> **Pattern:** string division · **Core page**

## The Problem

Given two strings `str1` and `str2`, return the largest string `x` that divides both `str1` and `str2` (that is, both `str1` and `str2` can be formed by concatenating one or more copies of `x`), or the empty string `""` if no such string exists.

- Constraints: $1 \le |\text{str1}|, |\text{str2}| \le 1000$.

## Examples

```
Input:  str1 = "ABCABC", str2 = "ABC"
Output: "ABC"
Explanation: "ABC" repeated twice yields "ABCABC", and repeated once yields "ABC".
             No longer string can divide "ABC" because its length is 3, so the greatest common divisor is "ABC".
```

```
Input:  str1 = "ABABAB", str2 = "ABAB"
Output: "AB"
Explanation: gcd(|str1|, |str2|) = gcd(6, 4) = 2.
             The prefix of length 2 is "AB": repeating "AB" 3 times gives "ABABAB" and repeating it 2 times gives "ABAB".
```

```
Input:  str1 = "LEET", str2 = "CODE"
Output: ""
Explanation: str1 + str2 = "LEETCODE" differs from str2 + str1 = "CODELEET", so no non-empty common divisor string exists.
```

<figure>
<img src="../figures/ch09_greatest_common_divisor_of_strings.svg" alt="Greatest Common Divisor Of Strings diagram"/>
</figure>

## Intuition: Concatenation Commutativity and Length GCD

Picture `str1 = "ABABAB"` (length 6) and `str2 = "ABAB"` (length 4) as ribbons tiled from identical copies of `"AB"`: `str1` consists of 3 tiles and `str2` consists of 2 tiles. Laying the two ribbons end to end in either order produces the exact same 5-tile ribbon `"ABABABABAB"`. By contrast, incompatible strings such as `"LEET"` and `"CODE"` produce `"LEETCODE"` in one order and `"CODELEET"` in the other, immediately revealing that no shared tile exists. Moreover, stripping the shorter 4-character ribbon from the front of the 6-character ribbon leaves a 2-character remainder `"AB"` that still commutes with `"ABAB"`, mirroring Euclid's subtraction algorithm on the lengths $6$ and $4$ until both converge to length $\gcd(6, 4) = 2$.

Let $n = |\text{str1}|$ and $m = |\text{str2}|$ be the lengths of the two strings, and let $d(g)$ denote the number of positive integer divisors of $g = \gcd(n, m)$. A brute-force baseline tests every candidate prefix length $k$ from $\min(n, m)$ down to $1$ that divides both $n$ and $m$, checking for each $k$ whether repeating `str1[0..k)` reproduces both `str1` and `str2`. Verifying a single candidate scans $O(n + m)$ characters, so testing all common divisors yields $O(d(\gcd(n, m)) \cdot (n + m))$ time (and $O(\min(n, m) \cdot (n + m))$ without divisibility filtering).

Algebraic properties of strings under concatenation eliminate the candidate search entirely. Let $s_1$ and $s_2$ be two non-empty strings, let $\mathbin{\Vert}$ denote string concatenation, and let $X$ be a common base string repeated $a$ times in $s_1 = X^a$ and $b$ times in $s_2 = X^b$ for positive integers $a, b$. By the Lyndon-Schützenberger theorem on free monoids, such a common base string $X$ exists if and only if $s_1$ and $s_2$ commute under concatenation:

$$
s_1 \mathbin{\Vert} s_2 = s_2 \mathbin{\Vert} s_1
$$

In the algorithm, the single guard `if (str1 + str2 != str2 + str1) return ""` tests this exact identity, immediately pruning every pair of strings that lacks a shared repeating base.

Necessity is immediate: if $s_1 = X^a$ and $s_2 = X^b$, then both $s_1 \mathbin{\Vert} s_2$ and $s_2 \mathbin{\Vert} s_1$ equal $X^{a + b}$. Sufficiency follows by induction on $|s_1| + |s_2|$: if $|s_1| > |s_2|$ and $s_1 \mathbin{\Vert} s_2 = s_2 \mathbin{\Vert} s_1$, then $s_2$ is a prefix of $s_1$, so stripping $s_2$ leaves the suffix $s_1' = s_1[|s_2|..]$ satisfying $s_1' \mathbin{\Vert} s_2 = s_2 \mathbin{\Vert} s_1'$. This prefix-stripping step mirrors Euclidean subtraction on string lengths, terminating with the unique longest common divisor of length $g = \gcd(|s_1|, |s_2|)$, which the code extracts directly via `str1.substring(0, gcd(str1.length, str2.length))`:

```kotlin
fun gcd(a: String, b: String): String = when {
    a == b -> a
    a > b -> gcd(a - b, b)
    else -> gcd(a, b - a)
}

fun gcdOfStrings(str1: String, str2: String): String {
    if (str1 + str2 != str2 + str1) return ""

    return str1.substring(0, gcdOf(str1.length, str2.length))
}
```

Once `str1 + str2 == str2 + str1` holds, the prefix `str1.substring(0, gcd(str1.length, str2.length))` is guaranteed to divide both strings and to be maximal in length.

<div class="callout keyidea">
<span class="label">Key idea</span>

Concatenation commutativity (`str1 + str2 == str2 + str1`) is both necessary and sufficient for a common string divisor to exist. When it holds, Euclidean GCD on the string lengths immediately locates the maximal divisor at `str1[0..gcd(n, m))` in $O(n + m)$ time.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Returning `str1.substring(0, gcd(n, m))` without first verifying `str1 + str2 == str2 + str1` produces a false positive whenever the two lengths share a common factor (for example, `str1 = "LEET"` and `str2 = "CODE"` have $\gcd(4, 4) = 4$ yet share no common divisor). Likewise, checking only whether the shorter string is a prefix of the longer string fails on inputs such as `"ABABAB"` and `"ABAB"`, where `"ABAB"` does not divide `"ABABAB"` even though `"AB"` divides both.

</div>

The following table traces the commutativity test and Euclidean length reduction across three inputs:

| `str1` (len) | `str2` (len) | `str1 + str2` | `str2 + str1` | Equal? | $\gcd(n, m)$ | Output |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `"ABABAB"` (`6`) | `"ABAB"` (`4`) | `"ABABABABAB"` | `"ABABABABAB"` | `Yes` | `2` | `"AB"` |
| `"ABCABC"` (`6`) | `"ABC"` (`3`) | `"ABCABCABC"` | `"ABCABCABC"` | `Yes` | `3` | `"ABC"` |
| `"LEET"` (`4`) | `"CODE"` (`4`) | `"LEETCODE"` | `"CODELEET"` | `No` | skipped | `""` |

## Approach 1: Concatenation Test and Euclidean GCD (Optimal)

```kotlin
class GreatestCommonDivisorOfStrings {
    /**
     * @param str1 first string
     * @param str2 second string
     * @return     largest common divisor string
     */
    fun gcdOfStrings(str1: String, str2: String): String {
        if (str1 + str2 != str2 + str1) return ""

        fun gcd(a: Int, b: Int): Int = if (b == 0) a else gcd(b, a % b)

        return str1.substring(0, gcd(str1.length, str2.length))
    }
}
```

```java
public class GreatestCommonDivisorOfStrings {
    /**
     * @param str1 first string
     * @param str2 second string
     * @return     largest common divisor string
     */
    public String gcdOfStrings(String str1, String str2) {
        if (!(str1 + str2).equals(str2 + str1)) return "";

        int g = gcd(str1.length(), str2.length());
        return str1.substring(0, g);
    }

    private int gcd(int a, int b) {
        return b == 0 ? a : gcd(b, a % b);
    }
}
```

```cpp
#include <string>
#include <numeric>

class GreatestCommonDivisorOfStrings {
public:
    /**
     * @param str1 first string
     * @param str2 second string
     * @return     largest common divisor string
     */
    std::string gcdOfStrings(std::string str1, std::string str2) {
        if (str1 + str2 != str2 + str1) return "";

        return str1.substr(0, std::gcd(str1.size(), str2.size()));
    }
};
```

```python
import math

def gcd_of_strings(str1: str, str2: str) -> str:
    """
    @param str1: first string
    @param str2: second string
    @return:     largest common divisor string
    """
    if str1 + str2 != str2 + str1:
        return ""

    return str1[: math.gcd(len(str1), len(str2))]
```

```rust
impl Solution {
    /// @param str1 first string
    /// @param str2 second string
    /// @return     largest common divisor string
    pub fn gcd_of_strings(str1: String, str2: String) -> String {
        if format!("{str1}{str2}") != format!("{str2}{str1}") {
            return String::new();
        }

        fn gcd(a: usize, b: usize) -> usize {
            if b == 0 { a } else { gcd(b, a % b) }
        }

        str1[..gcd(str1.len(), str2.len())].to_string()
    }
}
```

## Reading the Code: Structural Breakdown

```kotlin
fun gcdOfStrings(str1: String, str2: String): String {
    if (str1 + str2 != str2 + str1) return ""
    fun gcd(a: Int, b: Int): Int = if (b == 0) a else gcd(b, a % b)
    return str1.substring(0, gcd(str1.length, str2.length))
}
```

- **Existence check via concatenation:** If a string `X` divides both inputs, then `str1` equals `X` repeated `a` times and `str2` equals `X` repeated `b` times. Concatenating in either order yields `X` repeated `a + b` times, so `str1 + str2 == str2 + str1`. If the concatenations differ (for example, `"LEETCODE"` versus `"CODELEET"`), no common divisor exists and the function returns `""`. This single equality test replaces an explicit search over candidate prefixes.
- **Maximum divisor length via Euclidean GCD:** Whenever a common divisor exists, its length must divide both `str1.length` and `str2.length`. The largest possible length is therefore $\gcd(\text{len}_1, \text{len}_2)$. For `"ABABAB"` (length 6) and `"ABAB"` (length 4), $\gcd(6, 4) = 2$, corresponding to `"AB"`. The recursive step `gcd(b, a % b)` implements Euclid's algorithm, terminating when `b == 0`.
- **Prefix extraction:** Because both strings are repetitions of the same base unit, the prefix `str1.substring(0, g)` is guaranteed to be that unit. No further inspection of `str2` is required once the concatenation check passes.

For `str1 = "ABABAB"` and `str2 = "ABAB"`, both concatenations equal `"ABABABABAB"`, $\gcd(6, 4) = 2$, and `str1[0..2]` yields `"AB"`.

## Dry Run

**Input:** `str1 = "ABABAB", str2 = "ABAB"`.

```
"ABABABABAB" == "ABABABABAB" ✓.  gcd(6,4) = 2.  str1[0..2] = "AB" ✓
Input: "ABCABC" + "ABC" vs "ABC" + "ABCABC": both "ABCABCABC" ✓.  gcd(6,3)=3 -> "ABC" ✓
Input: str1="LEET", str2="CODE": "LEETCODE" != "CODELEET" -> "" ✓
```

## Complexity

Let $n = |\text{str1}|$ and $m = |\text{str2}|$.

**Time.** Building and comparing `str1 + str2` against `str2 + str1` scans $O(n + m)$ characters, while the Euclidean `gcd` recursion takes $O(\log(\min(n, m)))$ arithmetic steps, so the concatenation check dominates:

$$
T = O(n + m)
$$

**Space.** Allocating the two concatenated strings `str1 + str2` and `str2 + str1` requires linear auxiliary memory:

$$
S = O(n + m)
$$

## Variants and Follow-Ups

- **Analysis question:** *Why does concatenation equality decide existence?* A shared period $X$ forces both strings to be integer repetitions of $X$, so concatenating them in either order produces the same repeated pattern if and only if such a divisor $X$ exists.
