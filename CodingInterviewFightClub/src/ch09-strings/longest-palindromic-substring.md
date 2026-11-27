# 9.4 Longest Palindromic Substring

> **Source:** [`src/main/kotlin/string/LongestPalidnromicSubstring.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/LongestPalidnromicSubstring.kt)
> **Pattern:** expand around center · **Core page**

## The Problem

Given a non-empty string `s`, return the **longest palindromic substring** of `s`. A substring is a contiguous sequence of characters `s[l..r]`, and it is a palindrome if it reads identically forwards and backwards. If multiple palindromic substrings share the maximum length, any one of them is a valid answer.

- Constraints: $1 \le n \le 1000$; printable ASCII characters.

## Examples

```
Input:  s = "babad"
Output: "bab"
Explanation: Expanding around index 1 ('a') yields "bab" (indices [0, 2], length 3).
             Expanding around index 2 ('b') yields "aba" (indices [1, 3], length 3), which is also valid.
             No length-4 or length-5 substring is a palindrome.
```

```
Input:  s = "cbbd"
Output: "bb"
Explanation: Expanding around the even center between indices 1 and 2 yields "bb" (indices [1, 2], length 2).
             All other palindromic substrings have length 1 ("c", "b", "d").
```

<figure>
<img src="../figures/ch09_longest_palindromic_substring.svg" alt="Longest Palindromic Substring diagram"/>
</figure>

## Intuition: Every Palindrome Has a Center

Picture folding the string around a pin placed at a candidate center and stepping two pointers outward in lockstep. On `s = "babad"`, pinning the center on `'a'` at index `1` lets the left and right pointers expand to `'b'` and `'b'` (matching to form `"bab"`) before hitting the left boundary of the string. On `s = "cbbd"`, pinning the center in the gap between the two `'b'` characters lets the pointers match `'b'` with `'b'` (forming `"bb"`) and stop immediately when `'c'` disagrees with `'d'`.

Let $n = |s|$ be the length of the input string. Enumerating every substring `s[l..r]` (where $l$ and $r$ are inclusive endpoint indices) and checking whether it reads the same forward and backward evaluates $\binom{n + 1}{2} = \Theta(n^2)$ intervals at $O(n)$ verification cost each, requiring $\Theta(n^3)$ time (up to $10^9$ character comparisons when $n = 1000$). A two-dimensional dynamic programming table `pal[l][r]` removes the repeated verification pass by reusing inner intervals in $O(n^2)$ time, but it allocates $\Theta(n^2)$ memory (one million boolean entries at $n = 1000$) to store subproblems that are inspected only once.

Exploiting reflectional symmetry removes both the cubic verification cost and the quadratic memory footprint. Every palindromic substring is symmetric about a unique center, and a string of length $n$ contains exactly $2n - 1$ candidate centers:

- the $n$ single-character centers `(i, i)` for odd-length palindromes (such as `"bab"` centered at `'a'`);
- the $n - 1$ inter-character gap centers `(i, i + 1)` for even-length palindromes (such as `"bb"` centered between the two `'b'` characters).

Starting at each center and decrementing `l` while incrementing `r` as long as `s[l] == s[r]` verifies symmetry incrementally: as soon as `s[l]` and `s[r]` disagree, no wider substring sharing that center can be a palindrome, so the expansion loop terminates and records the maximal span `[l + 1 .. r - 1]`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Expanding outward from each of the $2n - 1$ centers validates palindromic symmetry incrementally in $O(n^2)$ total time while requiring only $O(1)$ auxiliary space, matching the time bound of two-dimensional dynamic programming without allocating an $n \times n$ table.

</div>

<div class="callout warn">
<span class="label">Warning</span>

When the `while` loop exits, `l` and `r` sit one position outside the maximal palindrome, so the valid substring spans `[l + 1 .. r - 1]` with length `r - l - 1` (not `r - l + 1`). When converting `(i, len)` back to the starting index, `start = i - (len - 1) / 2` handles both odd and even lengths uniformly; using `i - len / 2` shifts even-length palindromes one position too far left.

</div>

Tracing `s = "babad"` across every index `i` shows both odd `(i, i)` and even `(i, i + 1)` expansions and the resulting `start` calculation:

| Center Index `i` | `s[i]` | Odd Expansion `(i, i)` | Even Expansion `(i, i + 1)` | Best `len` at `i` | Updated `(start, maxLength)` | Best Substring |
|---|---|---|---|---|---|---|
| `0` | `'b'` | `"b"` (`len1 = 1`) | `""` (`len2 = 0`) | `1` | `(0, 1)` | `"b"` |
| `1` | `'a'` | `"bab"` (`len1 = 3`) | `""` (`len2 = 0`) | `3` | `start = 1 - 1 = 0`, `maxLength = 3` | `"bab"` |
| `2` | `'b'` | `"aba"` (`len1 = 3`) | `""` (`len2 = 0`) | `3` | Unchanged (`3` is not `> 3`) | `"bab"` |
| `3` | `'a'` | `"a"` (`len1 = 1`) | `""` (`len2 = 0`) | `1` | Unchanged | `"bab"` |
| `4` | `'d'` | `"d"` (`len1 = 1`) | Out of bounds (`0`) | `1` | Unchanged | `"bab"` |

<figure>
<img src="../figures/ch09_longest_palindromic_substring_trace.svg" alt="Longest Palindromic Substring Center Expansion Trace"/>
</figure>

Because the algorithm retains only two integers (`start` and `maxLength`) during the scan and slices `s` once at termination, it achieves zero intermediate substring allocations during expansion.

## Approach 1: Dynamic Programming Table

For any inclusive endpoint indices `i <= j`, defining `pal[i][j] = (s[i] == s[j]) && (j - i < 2 || pal[i + 1][j - 1])` checks whether the outer characters match and the enclosed inner substring is already a palindrome (or has length at most `1`). Tracking the longest `true` interval achieves $O(n^2)$ time and $O(n^2)$ space. Center expansion matches this time complexity while reducing auxiliary space to $O(1)$.

## Approach 2: Expand Around Every Center (Optimal)

```kotlin
class LongestPalidnromicSubstring {
    /**
     * @param s input string
     * @return  a longest palindromic substring
     */
    fun longestPalindrome(s: String): String {
        if (s.isEmpty()) return ""

        var start = 0
        var maxLength = 1

        // Helper function to expand around the center
        fun expandAroundCenter(left: Int, right: Int): Int {
            var l = left
            var r = right
            while (l >= 0 && r < s.length && s[l] == s[r]) {
                l--
                r++
            }
            return r - l - 1                 // length of the palindrome found
        }

        for (i in 0 until s.length) {
            val len1 = expandAroundCenter(i, i)        // odd: center is s[i]
            val len2 = expandAroundCenter(i, i + 1)    // even: center between s[i], s[i+1]

            val len = maxOf(len1, len2)
            if (len > maxLength) {
                maxLength = len
                start = i - (len - 1) / 2              // convert length back to start index
            }
        }

        return s.substring(start, start + maxLength)
    }
}
```

```java
public class LongestPalindromicSubstring {
    private int lo = 0, maxLen = 0;

    /**
     * @param s input string
     * @return  a longest palindromic substring
     */
    public String longestPalindrome(String s) {
        if (s.length() < 2) return s;

        for (int i = 0; i < s.length(); i++) {
            expand(s, i, i);         // odd length: center is s[i]
            expand(s, i, i + 1);     // even length: center between s[i], s[i+1]
        }

        return s.substring(lo, lo + maxLen);
    }

    private void expand(String s, int left, int right) {
        while (left >= 0 && right < s.length() && s.charAt(left) == s.charAt(right)) {
            left--;
            right++;
        }
        if (right - left - 1 > maxLen) {          // length of the palindrome found
            maxLen = right - left - 1;
            lo = left + 1;
        }
    }
}
```

```cpp
#include <string>

class LongestPalindromicSubstring {
    int lo = 0, maxLen = 0;

    void expand(const std::string& s, int left, int right) {
        while (left >= 0 && right < (int)s.size() && s[left] == s[right]) {
            left--;
            right++;
        }
        if (right - left - 1 > maxLen) {          // length of the palindrome found
            maxLen = right - left - 1;
            lo = left + 1;
        }
    }

public:
    /**
     * @param s input string
     * @return  a longest palindromic substring
     */
    std::string longestPalindrome(std::string s) {
        if (s.size() < 2) return s;

        for (int i = 0; i < (int)s.size(); i++) {
            expand(s, i, i);         // odd length
            expand(s, i, i + 1);     // even length
        }

        return s.substr(lo, maxLen);
    }
};
```

```python
def longest_palindrome(s: str) -> str:
    """
    @param s: input string
    @return:  a longest palindromic substring
    """
    def expand(left: int, right: int) -> tuple[int, int]:
        while left >= 0 and right < len(s) and s[left] == s[right]:
            left -= 1
            right += 1

        return left + 1, right - left - 1      # (start, length) of the palindrome

    start = best = 0

    for i in range(len(s)):
        for l, length in (expand(i, i), expand(i, i + 1)):   # odd and even centers
            if length > best:
                best = length
                start = l

    return s[start:start + best]
```

```rust
impl Solution {
    /// @param s input string
    /// @return  a longest palindromic substring
    pub fn longest_palindrome(s: String) -> String {
        let bytes = s.as_bytes();
        let expand = |mut l: isize, mut r: isize| -> (usize, usize) {
            while l >= 0 && (r as usize) < bytes.len() && bytes[l as usize] == bytes[r as usize] {
                l -= 1;
                r += 1;
            }
            ((l + 1) as usize, (r - l - 1) as usize)
        };

        let (mut start, mut max_len) = (0, 0);

        for i in 0..bytes.len() as isize {
            for (l, len) in [expand(i, i), expand(i, i + 1)] {
                if len > max_len {
                    start = l;
                    max_len = len;
                }
            }
        }
        s[start..start + max_len].to_string()
    }
}
```

## Dry Run

**Input:** `s = "babad"`.

```
centers for odd length (i, i) and even length (i, i+1):

i=0 'b': odd:  expand(0,0): 'b'='b' -> l=-1,r=1 -> len 1.   even: expand(0,1): 'b' vs 'a' -> 0.
          maxLen=1, start=0
i=1 'a': odd:  expand(1,1): 'a'='a' -> l=0,r=2: 'b'='b' -> l=-1,r=3 -> len 3.
          len 3 > 1 -> maxLen=3, start = 1 - (3-1)/2 = 0.      ("bab")
          even: expand(1,2): 'a' vs 'b' -> 0.
i=2 'b': odd:  'b','a','b' -> len 3. not > 3.
          even: expand(2,3): 'b' vs 'a' -> 0.
i=3 'a': odd:  len 1. even: expand(3,4): 'a' vs 'd' -> 0.
i=4 'd': odd:  len 1. even: out of bounds -> 0.

Answer: s[0..3] = "bab" ✓   (the mirror-symmetric "aba" centered at i=2 is equally valid)
```

For the start-index calculation `start = i - (len - 1) / 2`: at `i = 1` with `len = 3`, the palindrome `"bab"` spans indices `0..2`, and `1 - (3 - 1) / 2 = 0` recovers the start index. For an even-length palindrome (`len = 4`, centered between `i = 2` and `i = 3`), `2 - (4 - 1) / 2 = 1` likewise computes the exact starting index via integer division.

## Complexity

Let $n = |s|$ be the length of the input string.

**Time.** There are $2n - 1$ candidate centers, and each outward expansion performs at most $O(n)$ character comparisons before hitting a mismatch or string boundary:

$$
T(n) = O(n^2)
$$

**Space.** Constant auxiliary space for the loop pointers and the best `(start, maxLength)` bounds beyond the returned substring:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Manacher's Algorithm:** finds the longest palindromic substring in $O(n)$ linear time by reusing previously computed palindrome radii through mirror symmetry.
- **Longest Palindromic Subsequence** ([`src/main/kotlin/string/dynamic_programming/LongestPalindromicSubsequence.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/dynamic_programming/LongestPalindromicSubsequence.kt)): relaxes the contiguity requirement to subsequences, which is solved via two-dimensional dynamic programming.
- **Palindrome Partitioning II** ([`src/main/kotlin/string/dynamic_programming/PalindromePartitioning_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/dynamic_programming/PalindromePartitioning_II.kt)): precomputes palindrome intervals and applies dynamic programming to find the minimum number of cuts.
- **Valid Palindrome and Valid Palindrome II** ([`src/main/kotlin/string/ValidPalindrome.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ValidPalindrome.kt), `ValidPalindrome_II.kt`): verify palindromic symmetry inward from both ends using two pointers.
- **Interview follow-up:** "Why not enumerate all $n^2$ substrings?" Checking each substring independently takes $O(n)$ time, resulting in $O(n^3)$ overall. Center expansion verifies symmetry during expansion, reducing total time to $O(n^2)$ while using $O(1)$ auxiliary space.
