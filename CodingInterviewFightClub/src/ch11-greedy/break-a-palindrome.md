# 11.25 Break A Palindrome

> **Source**: [`src/main/kotlin/string/greedy/BreakAPalindrome.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/greedy/BreakAPalindrome.kt)
> **Pattern**: first-non-'a' flip · **Core page**

## The Problem

Given a palindromic string `palindrome` consisting of lowercase English letters (`'a'` through `'z'`), replace **exactly one** character with any lowercase English letter so that the resulting string is **not** a palindrome and is **lexicographically smallest** among all such non-palindromic strings. A string `a` is lexicographically smaller than an equal-length string `b` if at the first index where they differ, `a[i] < b[i]`. If no valid single-character replacement can break the palindrome, return the empty string `""`.

- Constraints: $1 \le n \le 1000$; `palindrome` contains only lowercase English letters and reads the same forward and backward.

## Examples

```
Example 1:
Input:  palindrome = "abccba"
Output: "aaccba"
Explanation:
  Valid single-character replacements that break the palindrome include "bbccba", "aaccba",
  "abacba", and "abccbb". Replacing index 1 ('b' -> 'a') yields "aaccba", which is
  lexicographically smallest because it decreases the earliest possible non-'a' character.

Example 2:
Input:  palindrome = "a"
Output: ""
Explanation:
  Every single-character string is still a palindrome after replacing its only character,
  so no valid non-palindromic string exists.

Example 3:
Input:  palindrome = "aba"
Output: "abb"
Explanation:
  Index 0 is already 'a', and changing the center index 1 ('b' -> 'a') produces "aaa",
  which is still a palindrome. The smallest valid change therefore increases the last
  character ('a' -> 'b'), yielding "abb".
```

<figure>
<img src="../figures/ch11_break_a_palindrome.svg" alt="Break A Palindrome diagram"/>
</figure>

## Intuition: flip the first non-'a' in the first half to 'a'; otherwise change the last character to 'b'

Consider `palindrome = "abccba"`. Changing index `1` from `'b'` to `'a'` yields `"aaccba"`, which breaks the palindrome immediately and is lexicographically smaller than changing any later position (such as index `2` to `"abacba"`). Now consider `"aabaa"`: both characters in the first half are already `'a'`, and lowering the middle `'b'` at index `2` produces `"aaaaa"`, which remains a palindrome. Because no non-center character can be lowered, the smallest valid change raises the last character from `'a'` to `'b'`, producing `"aabab"`.

Let $n$ denote the length of the input string $s = \text{palindrome}$. An exhaustive search generates all $25n$ single-character substitutions, checks whether each candidate remains a palindrome, and retains the lexicographically smallest valid string. That baseline performs $O(n^2)$ work because it evaluates and compares $O(n)$ full strings, even though lexicographic order between two equal-length strings is decided solely at the leftmost differing index.

Because $s$ is a palindrome, it satisfies $s[i] = s[n - 1 - i]$ for every index $i$ ($0 \le i < n$), so modifying any single non-center index immediately breaks symmetry. In lexicographic order, decreasing a character at the earliest possible index strictly dominates every later decrease and every increase. Scanning the first half ($0 \le i < \lfloor n / 2 \rfloor$) for the leftmost character strictly greater than `'a'` and replacing it with `'a'` therefore yields the globally smallest non-palindrome. If every character in the first half is already `'a'`, symmetry guarantees that every character in the second half is also `'a'`. No valid decrease exists, so the smallest possible lexicographic increase replaces the final character $s[n - 1]$ with `'b'`. In the algorithm, a single loop scans indices `0` through `n / 2 - 1` to flip the first non-`'a'` to `'a'` and return early; if the loop completes without finding one, it overwrites `arr[arr.lastIndex]` with `'b'`.

Tracing `palindrome = "aabaa"` (length $n = 5$, half length $\lfloor 5 / 2 \rfloor = 2$) illustrates both the first-half scan and the fallback rule:

| Step | Index `i` | `arr[i]` | Mirror `arr[n - 1 - i]` | Decision | String state |
| --- | --- | --- | --- | --- | --- |
| 1 | `0` | `'a'` | `'a'` (index `4`) | Already `'a'`; advance | `"aabaa"` |
| 2 | `1` | `'a'` | `'a'` (index `3`) | Already `'a'`; advance | `"aabaa"` |
| 3 | loop ends (`i == 2`) | center `'b'` skipped | self (index `2`) | Fallback: set `arr[4] = 'b'` | `"aabab"` |

<div class="callout keyidea">
<span class="label">Key idea</span>

Replacing the leftmost non-`'a'` character in the first half $0 \le i < \lfloor n / 2 \rfloor$ with `'a'` breaks symmetry while achieving the earliest possible lexicographic decrease. When the entire first half consists of `'a'` characters, symmetry forces the second half to consist of `'a'` characters as well; no decrease can break the palindrome, so setting the rightmost character `arr[n - 1]` to `'b'` produces the smallest valid increase.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

For an odd-length palindrome, the unique center character at index $\lfloor n / 2 \rfloor$ is its own mirror. Modifying the center character preserves the palindrome property (for example, changing `'b'` to `'a'` in `"aba"` yields `"aaa"`), so the scan must stop strictly before `palindrome.length / 2`. Likewise, a string of length $1$ remains a palindrome under every single-character substitution and must return `""`.

</div>

The two-case greedy rule translates directly into a single half-length scan:

```kotlin
if (palindrome.length == 1) return ""

val arr = palindrome.toCharArray()
for (i in 0 until palindrome.length / 2) {
    if (arr[i] != 'a') {
        arr[i] = 'a'
        return String(arr)
    }
}
arr[arr.lastIndex] = 'b'
return String(arr)
```

**Why inspect the first half only?** Modifying the left member of a mirrored pair affects an earlier index than modifying its right counterpart, which strictly improves lexicographic order when decreasing a character to `'a'`. When the length is odd, the center character has no distinct mirror, so changing it preserves the palindrome property and is never useful.

**Why fall back to changing the last character to `'b'`?** If the entire first half consists of `'a'` characters, then by symmetry the second half also consists of `'a'` characters (for example, `"aaa"` or `"aba"`). Because no non-center character can be decreased below `'a'`, the string must be lexicographically increased; changing the rightmost character to `'b'` produces the smallest possible increase. A string of length 1 remains a palindrome under any single-character substitution, so the only valid output is `""`.

## Approach 1: First-non-'a' greedy (repository version, optimal)

```kotlin
class BreakAPalindrome {
    /**
     * @param palindrome input palindrome
     * @return           lexicographically smallest non-palindrome, or ""
     */
    fun breakPalindrome(palindrome: String): String {
        if (palindrome.length == 1) return ""

        val arr = palindrome.toCharArray()

        for (i in 0 until palindrome.length / 2) {
            if (arr[i] != 'a') {
                arr[i] = 'a'
                return String(arr)
            }
        }
        arr[arr.lastIndex] = 'b'
        return String(arr)
    }
}
```

```java
public class BreakAPalindrome {
    /**
     * @param palindrome input palindrome
     * @return           lexicographically smallest non-palindrome, or ""
     */
    public String breakPalindrome(String palindrome) {
        if (palindrome.length() == 1) return "";

        char[] arr = palindrome.toCharArray();

        for (int i = 0; i < arr.length / 2; i++) {
            if (arr[i] != 'a') {
                arr[i] = 'a';
                return new String(arr);
            }
        }
        arr[arr.length - 1] = 'b';
        return new String(arr);
    }
}
```

```cpp
#include <string>

class BreakAPalindrome {
public:
    /**
     * @param palindrome input palindrome
     * @return           lexicographically smallest non-palindrome, or ""
     */
    std::string breakPalindrome(std::string palindrome) {
        if (palindrome.size() == 1) return "";

        for (int i = 0; i < (int)palindrome.size() / 2; i++) {
            if (palindrome[i] != 'a') {
                palindrome[i] = 'a';
                return palindrome;
            }
        }
        palindrome[palindrome.size() - 1] = 'b';
        return palindrome;
    }
};
```

```python
def break_palindrome(palindrome: str) -> str:
    """
    @param palindrome: input palindrome
    @return:           lexicographically smallest non-palindrome, or ""
    """
    if len(palindrome) == 1:
        return ""

    arr = list(palindrome)

    for i in range(len(arr) // 2):
        if arr[i] != "a":
            arr[i] = "a"
            return "".join(arr)

    arr[-1] = "b"
    return "".join(arr)
```

```rust
impl Solution {
    /// @param palindrome input palindrome
    /// @return           lexicographically smallest non-palindrome, or ""
    pub fn break_palindrome(palindrome: String) -> String {
        let mut chars: Vec<char> = palindrome.chars().collect();
        if chars.len() <= 1 {
            return String::new();
        }

        let half = chars.len() / 2;
        if let Some(ch) = chars[..half].iter_mut().find(|&&mut c| c != 'a') {
            *ch = 'a';
        } else if let Some(last) = chars.last_mut() {
            *last = 'b';
        }

        chars.into_iter().collect()
    }
}
```

## Dry run

**Input:** `palindrome = "abccba"`.

```
half = 3.  i=0: 'a' -> skip.  i=1: 'b' != 'a' -> arr[1]='a'.  return "aaccba"
Input: "aaa": all 'a' in the first half -> fallback: last -> "aab" (smallest: "aab")
```

## Complexity

**Time.** Single scan of at most half the $n$-character string, plus output construction:

$$
T(n) = O(n)
$$

**Space.** Character buffer of length $n$ for the output string:

$$
S(n) = O(n)
$$

## Variants & follow-ups

- **Interview follow-up:** "Why does the fallback change the last character to `'b'`?" When every character in the first half is `'a'`, any valid modification must lexicographically *increase* the string. Increasing the rightmost position by the minimum step (`'a'` to `'b'`) yields the smallest possible increase (for example, `"aaa"` becomes `"aab"`). By contrast, replacing a non-`'a'` character in the first half with `'a'` decreases the string and therefore precedes any increase in lexicographic order.
