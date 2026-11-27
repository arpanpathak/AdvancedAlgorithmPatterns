# 9.24 Valid Palindrome II

> **Source**: [`src/main/kotlin/string/ValidPalindrome_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ValidPalindrome_II.kt)
> **Pattern**: skip-one palindrome check · **Core page**

## The Problem

Given a non-empty string `s`, return `true` if `s` can become a **palindrome** (reading identically from left to right and from right to left) after deleting **at most one** character, and `false` otherwise. Strings that are already palindromes require zero deletions and return `true`.

- Constraints: $1 \le n \le 10^5$, where $n$ is the length of `s`; `s` consists of lowercase English letters.

## Examples

```
Input:  s = "abca"
Output: true
Explanation: Outer characters s[0] = 'a' and s[3] = 'a' match.
             At the inner mismatch s[1] = 'b' vs s[2] = 'c', deleting 'c' leaves "aba" (palindrome)
             and deleting 'b' leaves "aca" (palindrome), so at most one deletion suffices.
```

```
Input:  s = "abc"
Output: false
Explanation: Deleting any single character yields "bc", "ac", or "ab".
             None of these three strings reads the same forwards and backwards.
```

<figure>
<img src="../figures/ch09_valid_palindrome_ii.svg" alt="Valid Palindrome II diagram"/>
</figure>

## Intuition: Inward Two-Pointer Scan with Single-Mismatch Branching

Consider `s = "abca"`. Scanning inward from both ends, the outer characters `'a'` (index `0`) and `'a'` (index `3`) already match and need no deletion. Stepping inward reveals the first mismatch `'b'` versus `'c'` at indices `(1, 2)`: deleting `'c'` leaves `"aba"` and deleting `'b'` leaves `"aca"`, both valid palindromes. On `s = "abc"`, the outer pair `'a'` versus `'c'` mismatches immediately; skipping `'a'` leaves `"bc"` and skipping `'c'` leaves `"ab"`, neither of which is a palindrome.

For a string `s` of length $n$, a brute-force baseline tries deleting each of the $n$ characters in turn and runs an $O(n)$ palindrome check on the remaining $(n - 1)$-character string. Testing $n$ deletions at $O(n)$ cost each runs in $\Theta(n^2)$ time (and $O(n)$ space if constructing sliced copies), which is too slow for $n = 10^5$.

Instead, the algorithm begins with the standard inward two-pointer palindrome scan from [9.11](valid-palindrome.md), starting with `left = 0` and `right = n - 1`. As long as `s[left] == s[right]`, the outer characters already mirror one another and require no deletion. Upon encountering the first mismatching pair `(left, right)`, at most one deletion is permitted, which forces one of two candidate resolutions: either skip `s[left]` and verify the substring `s[left + 1 .. right]`, or skip `s[right]` and verify `s[left .. right - 1]`.

```kotlin
var left = 0
var right = s.lastIndex

while (left < right) {
    if (s[left] != s[right]) {
        return isPalindrome(s, left, right - 1) || isPalindrome(s, left + 1, right)
    }
    left++
    right--
}
return true
```

**Why only two branches are required.** Every character pair outside `(left, right)` already matches symmetrically: `s[0 .. left - 1]` is the exact reverse of `s[right + 1 .. n - 1]`. Deleting a character strictly inside `(left + 1 .. right - 1)` leaves `s[left]` and `s[right]` paired against each other, so the mismatch persists; deleting a character outside `[left, right]` breaks an already-matched outer pair without resolving `(left, right)`. Consequently, any valid single-deletion solution must remove either `s[left]` or `s[right]`, and the remaining inner substring must be a strict palindrome with zero further deletions. Checking each of the two candidate substrings takes linear time, keeping the overall complexity $O(n)$.

<div class="callout keyidea">
<span class="label">Key idea</span>

The first mismatch `(left, right)` localizes the unique allowed deletion to two indices: either `left` or `right`. Because no further deletions remain after that choice, verifying `isPalindrome(s, left, right - 1) || isPalindrome(s, left + 1, right)` resolves the entire problem in $O(n)$ time and $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

A greedy one-character lookahead fails when both branches match at the next position. On `s = "eceec"`, the first mismatch occurs at `(0, 4)` (`'e'` vs `'c'`), where both `s[0] == s[3]` (`'e'`) and `s[1] == s[4]` (`'c'`) hold. Committing greedily to skipping `right` yields `"ecee"` (not a palindrome), whereas skipping `left` yields `"ceec"` (a valid palindrome). Both subranges must be tested via logical `||`.

</div>

Tracing `s = "eceec"` demonstrates why both candidate subranges must be evaluated upon the first mismatch:

| Phase | Range `(l, r)` | Characters `(s[l], s[r])` | Comparison | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| Outer scan | `(0, 4)` | `('e', 'c')` | Mismatch | Branch to `(0, 3)` and `(1, 4)` |
| Branch 1 (skip `right`) | `(0, 3)` | `('e', 'e')` | Match | Advance to `(1, 2)` |
| Branch 1 (skip `right`) | `(1, 2)` | `('c', 'e')` | Mismatch | Branch 1 returns `false` |
| Branch 2 (skip `left`) | `(1, 4)` | `('c', 'c')` | Match | Advance to `(2, 3)` |
| Branch 2 (skip `left`) | `(2, 3)` | `('e', 'e')` | Match | Pointers cross $\to$ returns `true` |

## Approach 1: Two-Pointer Scan with Single-Deletion Verification (Optimal)

The reference implementation advances `left` and `right` inward until either the pointers cross (indicating that `s` is already a palindrome) or a mismatch occurs. At the first mismatch, a helper function `isPalindrome(s, l, r)` performs a strict two-pointer palindrome check on both candidate subranges without allocating substrings.

```kotlin
class ValidPalindrome_II {
    /**
     * @param s input string
     * @return  true iff one deletion can make it a palindrome
     */
    fun validPalindrome(s: String): Boolean {
        var left = 0
        var right = s.lastIndex

        while (left < right) {
            if (s[left] != s[right]) {
                return isPalindrome(s, left, right - 1) || isPalindrome(s, left + 1, right)
            }
            left++
            right--
        }
        return true
    }

    private fun isPalindrome(s: String, left: Int, right: Int): Boolean {
        var l = left
        var r = right
        while (l < r) {
            if (s[l] != s[r]) return false
            l++
            r--
        }
        return true
    }
}
```

```java
public class ValidPalindromeII {
    private boolean isPalindrome(String s, int l, int r) {
        while (l < r) {
            if (s.charAt(l++) != s.charAt(r--)) return false;
        }

        return true;
    }

    /**
     * @param s input string
     * @return  true iff one deletion can make it a palindrome
     */
    public boolean validPalindrome(String s) {
        int left = 0, right = s.length() - 1;

        while (left < right) {
            if (s.charAt(left) != s.charAt(right)) {
                return isPalindrome(s, left + 1, right) || isPalindrome(s, left, right - 1);
            }
            left++;
            right--;
        }

        return true;
    }
}
```

```cpp
#include <string>

class ValidPalindromeII {
    bool isPalindrome(std::string& s, int l, int r) {
        while (l < r) {
            if (s[l++] != s[r--]) return false;
        }

        return true;
    }

public:
    /**
     * @param s input string
     * @return  true iff one deletion can make it a palindrome
     */
    bool validPalindrome(std::string s) {
        int left = 0, right = s.size() - 1;

        while (left < right) {
            if (s[left] != s[right]) {
                return isPalindrome(s, left + 1, right) || isPalindrome(s, left, right - 1);
            }
            left++;
            right--;
        }

        return true;
    }
};
```

```python
def valid_palindrome(s: str) -> bool:
    """
    @param s: input string
    @return:  true iff one deletion can make it a palindrome
    """
    def is_pal(l: int, r: int) -> bool:
        while l < r:
            if s[l] != s[r]:
                return False
            l += 1
            r -= 1

        return True

    left, right = 0, len(s) - 1

    while left < right:
        if s[left] != s[right]:
            return is_pal(left + 1, right) or is_pal(left, right - 1)
        left += 1
        right -= 1

    return True
```

```rust
impl Solution {
    /// @param s input string
    /// @return  true iff one deletion can make it a palindrome
    pub fn valid_palindrome(s: String) -> bool {
        let bytes: Vec<char> = s.chars().collect();

        fn is_pal(bytes: &Vec<char>, mut l: i32, mut r: i32) -> bool {
            while l < r {
                if bytes[l as usize] != bytes[r as usize] { return false; }
                l += 1;
                r -= 1;
            }

            true
        }

        let (mut left, mut right) = (0i32, bytes.len() as i32 - 1);

        while left < right {
            if bytes[left as usize] != bytes[right as usize] {
                return is_pal(&bytes, left + 1, right) || is_pal(&bytes, left, right - 1);
            }
            left += 1;
            right -= 1;
        }

        true
    }
}
```

## Dry run

**Input:** `s = "abca"`.

```
left=0 'a', right=3 'a' match.  left=1 'b', right=2 'c' MISMATCH.
try skip right: isPal("abc"? 1..1: "b"-> true) -> true ✓
```

At indices `0` and `3`, `'a'` matches `'a'`, so both pointers move inward to `left = 1` (`'b'`) and `right = 2` (`'c'`). Because they differ, the algorithm tests `isPalindrome(s, 1, 1)` (skipping `'c'`), which immediately returns `true` since a single-character range is trivially palindromic.

## Complexity

Let $n$ denote the length of `s`.

**Time.** The initial inward scan and at most two strict palindrome checks over the remaining inner range each traverse at most $n$ characters:

$$
T(n) = O(n)
$$

At the first mismatch, at most two linear helper calls run, so every character is inspected at most three times.

**Space.** Only integer index variables (`left`, `right`, `l`, `r`) are allocated, with no substring copying:

$$
S(n) = O(1)
$$

Memory usage remains constant regardless of string length.

## Variants & follow-ups

This problem sits between **Valid Palindrome** ([9.11](valid-palindrome.md)), which allows zero deletions, and **Valid Palindrome III** ([2.34](../ch02-dynamic-programming/valid-palindrome-iii.md)), which allows up to $k$ deletions and requires dynamic programming (typically formulated via longest palindromic subsequence).

An interview follow-up frequently asks why checking only the first mismatch is sufficient. Because the prefix `s[0 .. left - 1]` is already the exact reverse of the suffix `s[right + 1 .. n - 1]`, deleting any character from the matched outer region breaks an existing mirror pair without resolving the mismatch at `(left, right)`. Localizing the deletion choice to the first mismatch reduces the search space to at most two linear verifications.
