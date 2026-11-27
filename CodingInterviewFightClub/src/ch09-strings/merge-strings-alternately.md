# 9.17 Merge Strings Alternately

> **Source:** [`src/main/kotlin/string/MergeStringAlternatively.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/MergeStringAlternatively.kt)
> **Pattern:** interleaved zip · **Core page**

## The Problem

Given two strings `word1` and `word2`, merge them by alternating characters starting with `word1`. If one string is longer than the other, append the remaining suffix to the end of the merged string.

- Constraints: lengths $\le 100$.

## Examples

```
Input:  word1 = "abc", word2 = "pqr"
Output: "apbqcr"
Explanation: Taking characters alternately starting from word1:
             - Pair 0: 'a' then 'p' -> "ap"
             - Pair 1: 'b' then 'q' -> "apbq"
             - Pair 2: 'c' then 'r' -> "apbqcr"
```

```
Input:  word1 = "ab", word2 = "pqrs"
Output: "apbqrs"
Explanation: Alternating over the shared length 2 yields "a" + "p" + "b" + "q" = "apbq".
             Appending the leftover suffix "rs" from word2 gives "apbqrs".
```

<figure>
<img src="../figures/ch09_merge_strings_alternately.svg" alt="Merge Strings Alternately diagram"/>
</figure>

## Intuition: Single Loop to the Maximum Length with Bounds Guards

Picture reading `word1 = "ab"` and `word2 = "pqrs"` side by side with a single shared index `i` starting at `0`. At `i = 0`, both strings have a character, so the output collects `'a'` then `'p'`; at `i = 1`, it collects `'b'` then `'q'`. Once `"ab"` runs out, `i = 2` and `i = 3` skip `word1` and append `'r'` and `'s'` from `word2`, producing `"apbqrs"` in one continuous pass.

Let $n = |\text{word1}|$ and $m = |\text{word2}|$ denote the lengths of the two input strings. A direct baseline that concatenates characters onto an immutable string (`result += c`) inside the loop copies the entire accumulated prefix on every step, degrading runtime to $O((n + m)^2)$ and creating $O(n + m)$ intermediate string allocations. Even with a mutable buffer, splitting the merge into a zip loop up to $\min(n, m)$ followed by two separate tail-copy loops duplicates control logic without improving asymptotic complexity.

The structural invariant that unifies both phases is index-aligned emission over $i \in [0, \max(n, m))$. While $i < \min(n, m)$, both bounds predicates `i < n` and `i < m` hold, so iteration `i` appends `word1[i]` followed by `word2[i]`. Once $i \ge \min(n, m)$, the predicate for the shorter string remains false while the predicate for the longer string stays true, emitting the remaining suffix in order without a separate tail loop.

```kotlin
for (i in 0 until maxOf(word1.length, word2.length)) {
    if (i < word1.length) mergedString.append(word1[i])
    if (i < word2.length) mergedString.append(word2[i])
}
```

Checking the length of each string at every index handles unequal lengths automatically, appending the remaining suffix of the longer string without a separate post-loop phase.

<div class="callout keyidea">
<span class="label">Key idea</span>

Iterating a single index `i` across `[0, max(n, m))` with two independent bounds guards (`i < n` and `i < m`) merges the interleaved prefix and the trailing suffix in one $O(n + m)$ pass using a mutable character buffer.

</div>

<div class="callout warn">
<span class="label">Warning</span>

The two bounds checks must be independent `if` statements rather than an `if / else if` chain; chaining them would skip `word2[i]` on every iteration where `word1` still has characters. Always write into a mutable buffer (`StringBuilder` or pre-sized `String::with_capacity`) to avoid quadratic string-copying overhead.

</div>

The following table traces the single-loop merge on `word1 = "ab"` ($n = 2$) and `word2 = "pqrs"` ($m = 4$):

| Iteration `i` | `i < 2` (`word1`) | `i < 4` (`word2`) | Appended | `mergedString` |
| :--- | :--- | :--- | :--- | :--- |
| `0` | True (`'a'`) | True (`'p'`) | `'a'`, `'p'` | `"ap"` |
| `1` | True (`'b'`) | True (`'q'`) | `'b'`, `'q'` | `"apbq"` |
| `2` | False | True (`'r'`) | `'r'` | `"apbqr"` |
| `3` | False | True (`'s'`) | `'s'` | `"apbqrs"` |

## Approach 1: Two-Pointer Merge

Maintaining two indices `i` and `j` (as in [4.7](../ch04-linked-lists/add-two-numbers.md)) and appending the unexhausted remainder after the main loop achieves the same asymptotic complexity.

## Approach 2: Max-Length Loop (Optimal)

```kotlin
class MergeStringAlternatively {
    /**
     * @param word1 first string
     * @param word2 second string
     * @return      alternating merge
     */
    fun mergeAlternately(word1: String, word2: String): String {
        val mergedString = StringBuilder()

        for (i in 0 until maxOf(word1.length, word2.length)) {
            if (i < word1.length) mergedString.append(word1[i])
            if (i < word2.length) mergedString.append(word2[i])
        }
        return mergedString.toString()
    }
}
```

```java
public class MergeStringsAlternately {
    /**
     * @param word1 first string
     * @param word2 second string
     * @return      alternating merge
     */
    public String mergeAlternately(String word1, String word2) {
        StringBuilder sb = new StringBuilder();

        for (int i = 0; i < Math.max(word1.length(), word2.length()); i++) {
            if (i < word1.length()) sb.append(word1.charAt(i));
            if (i < word2.length()) sb.append(word2.charAt(i));
        }

        return sb.toString();
    }
}
```

```cpp
#include <string>

class MergeStringsAlternately {
public:
    /**
     * @param word1 first string
     * @param word2 second string
     * @return      alternating merge
     */
    std::string mergeAlternately(std::string word1, std::string word2) {
        std::string result;
        int n = std::max(word1.size(), word2.size());

        for (int i = 0; i < n; i++) {
            if (i < (int)word1.size()) result += word1[i];
            if (i < (int)word2.size()) result += word2[i];
        }

        return result;
    }
};
```

```python
def merge_alternately(word1: str, word2: str) -> str:
    """
    @param word1: first string
    @param word2: second string
    @return:      alternating merge
    """
    return "".join(
        (word1[i] if i < len(word1) else "") + (word2[i] if i < len(word2) else "")

        for i in range(max(len(word1), len(word2)))
    )
```

```rust
impl Solution {
    /// @param word1 first string
    /// @param word2 second string
    /// @return      alternating merge
    pub fn merge_alternately(word1: String, word2: String) -> String {
        let (b1, b2) = (word1.as_bytes(), word2.as_bytes());
        let mut result = String::with_capacity(b1.len() + b2.len());

        for i in 0..b1.len().max(b2.len()) {
            if let Some(&c) = b1.get(i) {
                result.push(c as char);
            }
            if let Some(&c) = b2.get(i) {
                result.push(c as char);
            }
        }

        result
    }
}
```

## Reading the Code: Execution Walkthrough

```kotlin
val mergedString = StringBuilder()
for (i in 0 until maxOf(word1.length, word2.length)) {
    if (i < word1.length) mergedString.append(word1[i])
    if (i < word2.length) mergedString.append(word2[i])
}
return mergedString.toString()
```

The index `i` advances through both strings simultaneously, treating each iteration as a positional step:

- **Loop bound:** `maxOf(word1.length, word2.length)` sets the iteration count to the length of the longer input so that iteration continues until both strings are exhausted.
- **First bounds guard:** `if (i < word1.length)` appends `word1[i]` only while `i` remains within `word1`. Once `word1` is exhausted, the condition evaluates to false on all remaining iterations, eliminating the need for a separate remainder-appending loop.
- **Second bounds guard:** The second `if` performs the same check for `word2`. Because the two `if` statements are independent rather than mutually exclusive, an iteration appends two characters while both strings remain active, or one character after the shorter string ends.
- **Linear-time string building:** Using `StringBuilder` avoids $O((n + m)^2)$ repeated copying caused by immutable string concatenation, amortizing each append to $O(1)$ time and materializing the final string once.

For `word1 = "ab"` and `word2 = "pqrs"`, iteration 0 appends `a` and `p`; iteration 1 appends `b` and `q`; iteration 2 skips `word1` and appends `r`; iteration 3 appends `s`. The resulting string is `"apbqrs"`.

## Dry Run

**Input:** `word1 = "ab", word2 = "pqrs"`.

```
i=0: a, p.  i=1: b, q.  i=2: (word1 exhausted), r.  i=3: s.

Output: "apbqrs" ✓
```

## Complexity

Let $n = |\text{word1}|$ and $m = |\text{word2}|$ be the lengths of the two input strings.

**Time.** The loop runs $\max(n, m)$ iterations and appends each of the $n + m$ characters once in amortized $O(1)$ time:

$$
T(n, m) = O(n + m)
$$

**Space.** Mutable buffer storing the $n + m$ characters of the merged output string:

$$
S(n, m) = O(n + m)
$$

## Variants and Follow-Ups

- **Interleaving String** ([2.22](../ch02-dynamic-programming/interleaving-string.md)): a dynamic programming problem that determines whether a target string can be formed by interleaving two source strings.
- **Interview follow-up:** "Why use a max-length loop with guards instead of zipping and appending the remainder?" Both approaches run in $O(n + m)$ time and space; the guarded loop unifies the interleaved phase and the tail-appending phase into a single control structure.
