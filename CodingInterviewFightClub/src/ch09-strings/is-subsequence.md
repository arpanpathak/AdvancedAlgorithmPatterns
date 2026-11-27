# 9.20 Is Subsequence

> **Source:** [`src/main/kotlin/string/IsSubsequence.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/IsSubsequence.kt)
> **Pattern:** two-pointer match · **Core page**

## The Problem

Given two strings `s` and `t`, return `true` if `s` is a **subsequence** of `t` (all characters of `s` appear in `t` in the same relative order, though not necessarily contiguously), and `false` otherwise.

- Constraints: $|s|, |t| \le 10^5$.

## Examples

```
Input:  s = "abc", t = "ahbgdc"
Output: true
Explanation: Characters 'a', 'b', and 'c' appear in t at indices 0, 2, and 5 respectively.
             Because 0 < 2 < 5, all characters of s occur in t in order.
```

```
Input:  s = "axc", t = "ahbgdc"
Output: false
Explanation: Character 'a' matches at index 0, but 'x' does not appear anywhere in t[1..5] ("hbgdc").
             Therefore s cannot be formed by deleting characters from t.
```

<figure>
<img src="../figures/ch09_is_subsequence.svg" alt="Is Subsequence diagram"/>
</figure>

## Intuition: Greedy Two-Pointer Matching

Consider matching `s = "abc"` inside `t = "ahbgdc"`. Scanning `t` from left to right, `'a'` matches immediately at `t[0]`, `'b'` matches at `t[2]`, and `'c'` matches at `t[5]`. Taking the earliest available match for each letter always leaves the longest possible unread suffix of `t` for the remaining letters of `s`; skipping an early match for a later one can only shrink what remains. On `s = "axc"` and `t = "ahbgdc"`, `'a'` matches at `t[0]`, `'x'` never appears in `"hbgdc"`, and the scan finishes with `'x'` still unmatched, returning `false`.

Let $|s|$ be the length of the pattern string `s` and $|t|$ be the length of the target string `t`. An exhaustive recursive search explores every matching occurrence of `s[i]` in `t`, leading to exponential $O(2^{|t|})$ time in the worst case when repeated characters force backtracking. Casting the problem as Longest Common Subsequence dynamic programming eliminates exponential blowup but still costs $O(|s| \cdot |t|)$ time and space, which reaches $10^{10}$ operations when $|s|, |t| = 10^5$.

The structural invariant that collapses the search to linear time is a greedy exchange property. Suppose `s` embeds as a subsequence of `t` at strictly increasing indices $j_0 < j_1 < \dots < j_{|s|-1}$, where `t[j_k] == s[k]` for each position $k$. Replacing $j_0$ with the *earliest* occurrence $j_0^{\star}$ of `s[0]` in `t` satisfies $j_0^{\star} \le j_0 < j_1$, so $(j_0^{\star}, j_1, \dots, j_{|s|-1})$ remains a valid embedding. By induction on the prefix length, matching each character `s[i]` to its earliest available position in `t` strictly maximizes the remaining suffix of `t` and never forecloses a valid completion. In the algorithm, this means pointer `i` advances to the next target character on the very first `s[i] == t[j]` it encounters, while pointer `j` marches forward across `t` without ever backtracking:

```kotlin
var i = 0
var j = 0

while (i < s.length && j < t.length) {
    if (s[i] == t[j]) { i++; j++ }
    else j++
}
return i == s.length
```

<div class="callout keyidea">
<span class="label">Key idea</span>

By an exchange argument, matching `s[i]` to its earliest occurrence after the previous match maximizes the remaining suffix of `t`. Two monotonic pointers `i` and `j` therefore verify subsequence membership in $O(|t|)$ time and $O(1)$ space without backtracking.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Both pointers must advance on a match so that `t[j]` is consumed and cannot satisfy two consecutive identical characters in `s` (such as `s = "aa"` against `t = "a"`). Keeping `i < s.length` in the loop condition also handles the empty pattern `s = ""`, which exits immediately and returns `true`.

</div>

The following table traces the two pointers on `s = "abc"` and `t = "ahbgdc"`:

| Step | `i` | `j` | `s[i]` | `t[j]` | Match | Next `(i, j)` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `0` | `'a'` | `'a'` | Yes | `(1, 1)` |
| 2 | `1` | `1` | `'b'` | `'h'` | No | `(1, 2)` |
| 3 | `1` | `2` | `'b'` | `'b'` | Yes | `(2, 3)` |
| 4 | `2` | `3` | `'c'` | `'g'` | No | `(2, 4)` |
| 5 | `2` | `4` | `'c'` | `'d'` | No | `(2, 5)` |
| 6 | `2` | `5` | `'c'` | `'c'` | Yes | `(3, 6)` -> `i == 3` (`true`) |

## Approach 1: Greedy Two-Pointer Scan (Optimal for Single Query)

```kotlin
class IsSubsequence {
    /**
     * @param s pattern
     * @param t haystack
     * @return  true iff s is a subsequence of t
     */
    fun isSubsequence(s: String, t: String): Boolean {
        var i = 0
        var j = 0

        while (i < s.length && j < t.length) {
            if (s[i] == t[j]) {
                i++
                j++
            } else {
                j++
            }
        }
        return i == s.length
    }
}
```

```java
public class IsSubsequence {
    /**
     * @param s pattern
     * @param t haystack
     * @return  true iff s is a subsequence of t
     */
    public boolean isSubsequence(String s, String t) {
        int i = 0;

        for (int j = 0; j < t.length() && i < s.length(); j++) {
            if (s.charAt(i) == t.charAt(j)) i++;
        }

        return i == s.length();
    }
}
```

```cpp
#include <string>

class IsSubsequence {
public:
    /**
     * @param s pattern
     * @param t haystack
     * @return  true iff s is a subsequence of t
     */
    bool isSubsequence(std::string s, std::string t) {
        int i = 0;

        for (int j = 0; j < (int)t.size() && i < (int)s.size(); j++) {
            if (s[i] == t[j]) i++;
        }

        return i == (int)s.size();
    }
};
```

```python
def is_subsequence(s: str, t: str) -> bool:
    """
    @param s: pattern
    @param t: haystack
    @return:  true iff s is a subsequence of t
    """
    i = 0

    for ch in t:
        if i < len(s) and s[i] == ch:
            i += 1

    return i == len(s)
```

```rust
impl Solution {
    /// @param s pattern
    /// @param t haystack
    /// @return  true iff s is a subsequence of t
    pub fn is_subsequence(s: String, t: String) -> bool {
        let (sb, tb) = (s.as_bytes(), t.as_bytes());
        let mut i = 0;

        for &ch in tb {
            if i < sb.len() && sb[i] == ch {
                i += 1;
            }
        }
        i == sb.len()
    }
}
```

## Approach 2: Indexed Binary Search (Multiple Queries)

When many query strings `s` are tested against a fixed `t`, precomputing a sorted list of positions in `t` for each character allows each query to locate the next valid index via binary search in $O(|s| \log |t|)$ time after $O(|t|)$ preprocessing.

## Reading the Code: Pointer Invariants

```kotlin
var i = 0
var j = 0
while (i < s.length && j < t.length) {
    if (s[i] == t[j]) { i++; j++ }
    else j++
}
return i == s.length
```

The pointer `i` tracks the next unmatched character of `s`, while `j` scans `t` from left to right:

- **Monotonic scan of `t`:** The index `j` visits each character of `t` at most once and never moves backward.
- **Advancing `i` on match:** When `s[i] == t[j]`, the current target character has been matched in order, so `i` advances to the next required character. Incrementing `j` in the same branch consumes `t[j]` so that it cannot be reused for a later character of `s`.
- **Skipping mismatches:** When `s[i] != t[j]`, only `j` advances, discarding the non-matching character in `t`.
- **Termination condition:** The loop terminates when either string is exhausted. Reaching `i == s.length` establishes that every character of `s` was matched in order (`true`); exhausting `t` while `i < s.length` yields `false`.
- **Correctness of the greedy choice:** Matching `s[i]` to its earliest valid occurrence in `t` is optimal by an exchange argument. Replacing an earlier match with a later occurrence strictly shrinks the remaining suffix of `t`, which can never enable a match for `s[i + 1..]` that was not already possible.

For `s = "abc"` and `t = "ahbgdc"`, `'a'` matches at `t[0]`, `'b'` at `t[2]`, and `'c'` at `t[5]`, ending with `i = 3 == s.length` (`true`).

## Dry Run

**Input:** `s = "abc", t = "ahbgdc"`.

```
i=0: 'a' == 'a' -> i=1.  'h': no.  'b': match -> i=2.  'g': no.  'd': no.  'c': match -> i=3.
i == 3 == s.length -> true ✓
```

## Complexity

Let $|t|$ be the length of the target string `t`.

**Time.** Pointer `j` advances by one on every iteration of the loop and visits each character of `t` at most once:

$$
T = O(|t|)
$$

**Space.** Only the two scalar pointer indices `i` and `j` are maintained:

$$
S = O(1)
$$

## Variants and Follow-Ups

- **Number Of Matching Subsequences** ([9.10](number-of-matching-subsequences.md)): extends the single-query scan to many patterns simultaneously by bucketing waiting patterns by their next required character.
- **Analysis question:** *Why is the greedy strategy provably correct?* Matching each character of `s` to its earliest available position in `t` maximizes the remaining suffix of `t` available for subsequent characters; any valid subsequence embedding can be transformed into the greedy embedding by shifting each matched position as far left as possible.
