# 9.11 Valid Palindrome

> **Source:** [`src/main/kotlin/string/ValidPalindrome.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ValidPalindrome.kt) (+ `string/ValidPalindrome_II.kt`)
> **Pattern:** two pointers with a filter predicate · **Core page**

## The Problem

Given a string `s`, determine whether it reads the same forward and backward after converting all uppercase letters to lowercase and removing all non-alphanumeric characters.

- Constraints: $1 \le n \le 2 \times 10^5$, where $n$ is the length of `s`; `s` consists of printable ASCII characters.

## Examples

```
Input:  s = "A man, a plan, a canal: Panama"
Output: true
Explanation: Removing non-alphanumeric characters (spaces, commas, colon) and lowercasing every letter
             yields "amanaplanacanalpanama", which reads identically forwards and backwards.
```

```
Input:  s = "race a car"
Output: false
Explanation: Removing spaces yields "raceacar". Comparing symmetrically from both ends matches
             'r'=='r', 'a'=='a', 'c'=='c', then mismatches at 'e' != 'a'.
```

<figure>
<img src="../figures/ch09_valid_palindrome.svg" alt="Valid Palindrome diagram"/>
</figure>

## Intuition: Filtered Inward Two-Pointer Comparison

Place one pointer at the start and one at the end of `s = "A man, a plan, a canal: Panama"`. At the outer ends, `'A'` and `'a'` match after lowercasing. Stepping inward lands the left pointer on a space `' '` while the right pointer sits on `'m'`, so the left pointer skips the space and advances to `'m'`, matching `'m'` on the right. On `s = "race a car"`, the first three pairs (`'r'`, `'a'`, `'c'`) match, the right pointer skips the space at index `6`, and then `'e'` mismatches `'a'`, returning `false` immediately.

For a string `s` of length $n$, a straightforward baseline constructs a cleaned copy of `s` containing only lowercase alphanumeric characters, reverses that buffer into a second string, and compares the two strings for equality. Although linear in time, materializing the filtered string and its reversal allocates $\Theta(n)$ auxiliary memory, which is unnecessary when palindrome symmetry can be verified directly on the original index range.

This problem adapts the inward two-pointer traversal of [3.1](../ch03-arrays/two-sum-ii.md) by pairing pointer advancement with a character-filtering predicate. Let $F(s)$ denote the subsequence of lowercase alphanumeric characters of `s`. Starting from `left = 0` and `right = n - 1`, the pointers maintain the invariant that every alphanumeric character strictly before `left` matches, in reverse order, the corresponding alphanumeric character strictly after `right`. In the loop, each side independently advances past non-alphanumeric characters until both pointers rest on valid letters or digits, at which point their lowercase forms are compared and both pointers move inward. In the reference Kotlin implementation, an `isAlpha` predicate drives a four-branch `when` expression:

```
left = 0, right = last
while left < right:
    if both alphanumeric:
        if they differ (case-insensitively): return false
        left++; right--
    else if right is not alphanumeric: right--      # skip the invalid one
    else if left is not alphanumeric: left++        # skip the invalid one
    else: left++; right--
return true
```

**Why filtering occurs prior to comparison.** Punctuation, whitespace, and symbols do not participate in the palindrome relation, so only alphanumeric characters must mirror one another. Skipping non-alphanumeric positions on the fly follows the in-place filtering discipline of [9.6](reverse-words-in-a-string.md), eliminating the need to allocate a cleaned copy of the input string.

**Case folding and alphanumeric scope.** Because uppercase and lowercase versions of the same letter are equivalent under the problem specification, both characters are normalized via `lowercaseChar()` at the comparison site. Note that alphanumeric includes both alphabetic letters and decimal digits (`Character.isAlphabetic || Character.isDigit`), so an input such as `"0P"` fails the palindrome check because `'0'` differs from `'p'`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Skipping non-alphanumeric characters on the fly simulates a two-pointer scan over the virtual filtered subsequence $F(s)$ without materializing it. Every character is visited at most once, preserving $O(n)$ time while reducing auxiliary space from $O(n)$ to $O(1)$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Decimal digits (`'0'` through `'9'`) are part of the alphanumeric alphabet; using a letter-only predicate (`isLetter`) falsely skips digits and misclassifies `"0P"` as `true`. In addition, inputs containing only punctuation or spaces (such as `".,"`) cause `left` and `right` to cross with zero comparisons, correctly returning `true` because the empty filtered string is a palindrome.

</div>

Tracing `s = "race a car"` shows how non-alphanumeric skipping interleaves with symmetric comparison until the first mismatch terminates the scan:

| Step | `left` (`s[left]`) | `right` (`s[right]`) | Predicate check | Action |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `0` (`'r'`) | `9` (`'r'`) | Both alphanumeric; `'r' == 'r'` | `left = 1`, `right = 8` |
| 2 | `1` (`'a'`) | `8` (`'a'`) | Both alphanumeric; `'a' == 'a'` | `left = 2`, `right = 7` |
| 3 | `2` (`'c'`) | `7` (`'c'`) | Both alphanumeric; `'c' == 'c'` | `left = 3`, `right = 6` |
| 4 | `3` (`'e'`) | `6` (`' '`) | `right` is non-alphanumeric | Skip space: `right = 5` |
| 5 | `3` (`'e'`) | `5` (`'a'`) | Both alphanumeric; `'e' != 'a'` | Return `false` |

## Approach 1: Pre-Filter, Reverse, and Compare

A straightforward baseline filters `s` to retain only alphanumeric characters, converts the result to lowercase, and checks whether the normalized string equals its reverse. While concise, constructing the filtered string and its reversal requires $O(n)$ auxiliary memory.

## Approach 2: In-Place Filtered Two-Pointer Scan (Optimal)

The reference implementation avoids auxiliary string allocations by maintaining two converging indices over `s`. On each iteration, non-alphanumeric characters are bypassed from whichever end encounters them, and any case-insensitive mismatch between valid characters terminates the scan with `false`.

```kotlin
class ValidPalindrome {
    /**
     * @param s input string
     * @return  true iff the alphanumerics mirror ignoring case
     */
    fun isPalindrome(s: String): Boolean {
        var left = 0
        var right = s.lastIndex
        val isAlpha = { ch: Char -> Character.isAlphabetic(ch.code) || Character.isDigit(ch.code) }

        while (left < right) {
            when {
                // Both are valid characters: compare them
                isAlpha(s[left]) && isAlpha(s[right])
                        && s[left].lowercaseChar() != s[right].lowercaseChar() -> return false

                // One side is invalid: skip it
                isAlpha(s[left]) && !isAlpha(s[right]) -> right--
                isAlpha(s[right]) && !isAlpha(s[left]) -> left++

                // Both valid and equal: move inward
                else -> {
                    left++
                    right--
                }
            }
        }
        return true
    }
}
```

```java
public class ValidPalindrome {
    /**
     * @param s input string
     * @return  true iff the alphanumerics mirror ignoring case
     */
    public boolean isPalindrome(String s) {
        int left = 0, right = s.length() - 1;

        while (left < right) {
            char l = s.charAt(left), r = s.charAt(right);
            if (!Character.isLetterOrDigit(l)) { left++; }          // skip invalid
            else if (!Character.isLetterOrDigit(r)) { right--; }    // skip invalid
            else if (Character.toLowerCase(l) != Character.toLowerCase(r)) {
                return false;                                       // mismatch
            } else {
                left++; right--;
            }
        }

        return true;
    }
}
```

```cpp
#include <string>
#include <cctype>

class ValidPalindrome {
public:
    /**
     * @param s input string
     * @return  true iff the alphanumerics mirror ignoring case
     */
    bool isPalindrome(std::string s) {
        int left = 0, right = s.size() - 1;

        while (left < right) {
            if (!std::isalnum(s[left])) { left++; }                 // skip invalid
            else if (!std::isalnum(s[right])) { right--; }          // skip invalid
            else if (std::tolower(s[left]) != std::tolower(s[right])) {
                return false;                                       // mismatch
            } else {
                left++; right--;
            }
        }

        return true;
    }
};
```

```python
def is_palindrome(s: str) -> bool:
    """
    @param s: input string
    @return:  true iff the alphanumerics mirror ignoring case
    """
    left, right = 0, len(s) - 1

    while left < right:
        if not s[left].isalnum():
            left += 1                     # skip invalid
        elif not s[right].isalnum():
            right -= 1                    # skip invalid
        elif s[left].lower() != s[right].lower():
            return False                  # mismatch
        else:
            left += 1
            right -= 1

    return True
```

```rust
impl Solution {
    /// @param s input string
    /// @return  true iff the alphanumerics mirror ignoring case
    pub fn is_palindrome(s: String) -> bool {
        let chars: Vec<char> = s.chars().collect();
        let (mut left, mut right) = (0usize, chars.len().saturating_sub(1));

        while left < right {
            if !chars[left].is_alphanumeric() { left += 1; }          // skip invalid
            else if !chars[right].is_alphanumeric() { right -= 1; }   // skip invalid
            else if chars[left].to_lowercase().next() != chars[right].to_lowercase().next() {
                return false;                                         // mismatch
            } else {
                left += 1;
                right -= 1;
            }
        }

        true
    }
}
```

## Dry run

**Input:** `s = "A man, a plan, a canal: Panama"`.

```
left=0 'A', right=23 'a'  -> both alnum; 'a' == 'a' -> move in.
left=1 ' ', right=22 'm'  -> left is not alnum -> left++ (skip the space).
left=2 'm', right=22 'm'  -> equal -> move in.
left=3 'a', right=21 'a'  -> equal.
left=4 'n', right=20 'n'  -> equal.
... (the punctuation gets skipped on whichever side holds it)
left=12 'c', right=12 'c' -> equal -> left=13, right=11 -> loop ends.

Output: true ✓
```

The skip rules interleave naturally during traversal: whenever `left` encounters a space or punctuation mark, it advances independently; whenever `right` encounters one, it retreats independently; and a case-insensitive equality check occurs only when both pointers rest on alphanumeric characters. For `"race a car"`, the scan terminates with `false` when `'e'` is compared against `'c'`.

## Complexity

Let $n$ denote the length of `s`.

**Time.** Each pointer moves monotonically toward the center and inspects every character at most once in $O(1)$ work per step:

$$
T(n) = O(n)
$$

Every iteration advances `left`, retreats `right`, or moves both pointers inward, so the loop executes at most $n$ iterations.

**Space.** Only two integer index variables (`left` and `right`) are maintained beyond the input string:

$$
S(n) = O(1)
$$

Skipping non-alphanumeric characters in place avoids allocating a filtered copy of `s`.

## Variants & follow-ups

This filtered two-pointer pattern serves as the foundation for several related string problems. **Valid Palindrome II** (`string/ValidPalindrome_II.kt`) relaxes the condition to allow at most one character deletion by branching into two strict palindrome checks upon the first mismatch. **Longest Palindromic Substring** ([9.4](longest-palindromic-substring.md)) reverses the pointer direction, expanding outward from each candidate center to locate maximal palindromic substrings. **Reverse Vowels Of A String** (`string/ReverseVowelOfString.kt`) applies the same predicate-driven two-pointer rhythm to locate and swap vowels in place.

An interview follow-up often asks why skipping non-alphanumeric characters during the inward scan is preferable to pre-filtering the string. Pre-filtering allocates a new buffer of up to $n$ characters ($O(n)$ space), whereas inline filtering and on-the-fly case normalization preserve the same $O(n)$ time bound while reducing auxiliary space to $O(1)$.
