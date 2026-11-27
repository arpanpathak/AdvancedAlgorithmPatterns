# 9.1 Valid Anagram

> **Source:** [`src/main/kotlin/string/ValidAnagram.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ValidAnagram.kt)
> **Pattern:** Counter array (+1 / -1) · **Core page**

## The Problem

Given two strings `s` and `t`, return `true` if `t` is an **anagram** of `s`, meaning both strings contain the exact same characters with identical multiplicities in any order.

- Constraints: $1 \le n, m \le 5 \times 10^4$, where $n$ and $m$ are the lengths of `s` and `t`; lowercase English letters only.

## Examples

```
Input:  s = "anagram", t = "nagaram"
Output: true
Explanation: Both strings have length 7 and identical character frequencies:
             {'a': 3, 'g': 1, 'm': 1, 'n': 1, 'r': 1}.
```

```
Input:  s = "rat", t = "car"
Output: false
Explanation: s has {'a': 1, 'r': 1, 't': 1} whereas t has {'a': 1, 'c': 1, 'r': 1}.
             The counts for 't' and 'c' differ, so t is not an anagram of s.
```

<figure>
<img src="../figures/ch09_valid_anagram.svg" alt="Valid Anagram diagram"/>
</figure>

## Intuition: Anagrams as Multiset Equality

Compare `s = "anagram"` and `t = "nagaram"`. Both strings contain three `'a'`s and one each of `'g'`, `'m'`, `'n'`, and `'r'`, so every character added by `s` is cancelled by an identical character in `t`. On `s = "rat"` and `t = "car"`, the `'a'` and `'r'` cancel out, leaving an unmatched `'t'` from `s` (`+1`) and an unmatched `'c'` from `t` (`-1`).

For two strings of length $n$, a sorting baseline sorts both strings and tests sequence equality (`sort(s) == sort(t)`). Comparison sorting requires $\Theta(n \log n)$ time and $O(n)$ auxiliary memory for mutable character buffers, performing full ordering work even though an anagram relation depends strictly on **character frequencies**, independent of character positions.

Formally, let $\Sigma$ denote the character alphabet (the $26$ lowercase English letters) and $\mathbb{N}$ denote the non-negative integers. Each string $x \in \Sigma^n$ of length $n$ induces a frequency vector $f_x \in \mathbb{N}^{|\Sigma|}$, where $f_x[c]$ counts occurrences of character $c \in \Sigma$ in $x$. Two strings `s` and `t` are anagrams if and only if $f_s = f_t$, which is algebraically equivalent to their difference vector $\Delta$ vanishing at every character:

$$
\Delta[c] = f_s[c] - f_t[c] = 0 \quad \forall c \in \Sigma.
$$

In the algorithm, a single 26-element counter array computes $\Delta$ in one pass by adding `+1` at `s[i] - 'a'` and `-1` at `t[i] - 'a'` for each index `i`, then verifies that every slot returned to zero.

**Single-array cancellation (+1 / -1).** Accumulating `+1` for each character in `s` and `-1` for each character in `t` inside one 26-element array avoids allocating and comparing two separate frequency tables. An initial length comparison (`s.length != t.length`) provides an immediate early exit because strings of unequal length can never have matching frequency vectors.

**Fixed array versus hash map.** Because the alphabet is bounded to 26 lowercase English letters, an array indexed by `c - 'a'` provides $O(1)$ direct addressing with zero hashing overhead and constant memory. For an unbounded alphabet such as Unicode, a hash map is required instead.

<div class="callout keyidea">
<span class="label">Key idea</span>

Anagram equivalence is multiset equality: $s$ and $t$ are anagrams if and only if their difference vector $\Delta = f_s - f_t$ is the zero vector. Accumulating `+1` for `s[i]` and `-1` for `t[i]` into one 26-slot array verifies $\Delta = \mathbf{0}$ in $O(n)$ time and $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Omitting the upfront `s.length != t.length` check causes out-of-bounds access when iterating `s.indices` over both strings (or misses unmatched trailing characters in the longer string). Additionally, indexing by `c - 'a'` relies on the lowercase ASCII constraint; arbitrary Unicode inputs require a hash map keyed by character or code point in $O(\min(n, |\Sigma|))$ space.

</div>

Tracing `s = "anagram"` and `t = "nagaram"` shows how increments from `s` and decrements from `t` cancel back to the zero vector:

| Index `i` | `s[i]` (`+1`) | `t[i]` (`-1`) | Nonzero entries in `charCount` |
| :--- | :--- | :--- | :--- |
| `0` | `'a'` | `'n'` | `{a: +1, n: -1}` |
| `1` | `'n'` | `'a'` | `{}` (all zero) |
| `2` | `'a'` | `'g'` | `{a: +1, g: -1}` |
| `3` | `'g'` | `'a'` | `{}` (all zero) |
| `4` | `'r'` | `'r'` | `{}` (all zero) |
| `5` | `'a'` | `'a'` | `{}` (all zero) |
| `6` | `'m'` | `'m'` | `{}` (all zero) $\to$ `true` |

## Approach 1: Sort and Compare

Sorting both strings and testing equality (`sort(s) == sort(t)`) runs in $O(n \log n)$ time. Although concise, it is asymptotically slower than linear counting and requires sorting work that the frequency invariant avoids.

## Approach 2: Single +1 / -1 Counter Array (Optimal)

```kotlin
class ValidAnagram {
    /**
     * @param s first string
     * @param t second string
     * @return  true iff t is an anagram of s
     */
    fun isAnagram(s: String, t: String): Boolean {
        if (s.length != t.length) return false

        val charCount = IntArray(26)

        for (i in s.indices) {
            charCount[s[i] - 'a']++          // s contributes +1
            charCount[t[i] - 'a']--          // t contributes -1
        }

        // Check if all counts are zero
        for (count in charCount) {
            if (count != 0) return false
        }
        return true
    }
}
```

```java
public class ValidAnagram {
    /**
     * @param s first string
     * @param t second string
     * @return  true iff t is an anagram of s
     */
    public boolean isAnagram(String s, String t) {
        if (s.length() != t.length()) return false;

        int[] count = new int[26];

        for (int i = 0; i < s.length(); i++) {
            count[s.charAt(i) - 'a']++;      // s contributes +1
            count[t.charAt(i) - 'a']--;      // t contributes -1
        }

        for (int c : count) if (c != 0) return false;
        return true;
    }
}
```

```cpp
#include <string>

class ValidAnagram {
public:
    /**
     * @param s first string
     * @param t second string
     * @return  true iff t is an anagram of s
     */
    bool isAnagram(std::string s, std::string t) {
        if (s.size() != t.size()) return false;

        int count[26] = {0};

        for (int i = 0; i < (int)s.size(); i++) {
            count[s[i] - 'a']++;             // s contributes +1
            count[t[i] - 'a']--;             // t contributes -1
        }

        for (int c : count) if (c != 0) return false;
        return true;
    }
};
```

```python
def is_anagram(s: str, t: str) -> bool:
    """
    @param s: first string
    @param t: second string
    @return:  true iff t is an anagram of s
    """
    if len(s) != len(t):
        return False

    count = [0] * 26

    for i in range(len(s)):
        count[ord(s[i]) - ord('a')] += 1     # s contributes +1
        count[ord(t[i]) - ord('a')] -= 1     # t contributes -1

    return all(c == 0 for c in count)
```

```rust
impl Solution {
    /// @param s first string
    /// @param t second string
    /// @return  true iff t is an anagram of s
    pub fn is_anagram(s: String, t: String) -> bool {
        if s.len() != t.len() {
            return false;
        }

        let mut count = [0i32; 26];

        for (a, b) in s.bytes().zip(t.bytes()) {
            count[(a - b'a') as usize] += 1;
            count[(b - b'a') as usize] -= 1;
        }

        count.iter().all(|&c| c == 0)
    }
}
```

## Dry Run

**Input:** `s = "anagram"`, `t = "nagaram"`.

```
count = [0]*26
i=0: s[0]='a' +1 -> count[a]=1;   t[0]='n' -1 -> count[n]=-1
i=1: s[1]='n' +1 -> count[n]=0;   t[1]='a' -1 -> count[a]=0
i=2: s[2]='a' +1 -> count[a]=1;   t[2]='g' -1 -> count[g]=-1
i=3: s[3]='g' +1 -> count[g]=0;   t[3]='a' -1 -> count[a]=0
i=4: s[4]='r' +1 -> count[r]=1;   t[4]='r' -1 -> count[r]=0
i=5: s[5]='a' +1 -> count[a]=1;   t[5]='a' -1 -> count[a]=0
i=6: s[6]='m' +1 -> count[m]=1;   t[6]='m' -1 -> count[m]=0
final: all counts 0 -> true
```

For the negative example `s = "rat"`, `t = "car"`, `count['r']` ends at `+1` and `count['c']` ends at `-1`, so the zero-check returns `false`. Every anagram equivalence class cancels to the zero vector, whereas every non-anagram leaves at least one nonzero entry.

## Complexity

Let $n$ denote the common length of `s` and `t` after the upfront length check (`s.length != t.length` exits in $O(1)$ time).

**Time.** One linear pass over all $n$ index pairs updates the counter array, followed by a fixed 26-element zero-check scan:

$$
T(n) = O(n)
$$

Each character in `s` and `t` triggers exactly one constant-time array update.

**Space.** The frequency counter has fixed size $26$, independent of $n$:

$$
S(n) = O(1)
$$

No auxiliary buffers grow with the input length.

## Variants and Follow-Ups

- **Group Anagrams** ([9.2](group-anagrams.md)): Uses the same frequency vector as a canonical hash key rather than a pairwise equality check.
- **Find All Anagrams in a String** ([`src/main/kotlin/string/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/string/)): Maintains a sliding-window frequency counter and compares it against the target frequency vector as the window advances.
- **Is Subsequence / Count Words Which Are Subsequences** ([`src/main/kotlin/string/IsSubsequence.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/IsSubsequence.kt)): Enforces relative character order, replacing the frequency counter with a greedy two-pointer scan.
- **General alphabets:** Replacing the 26-element array with a `HashMap<Char, Int>` extends the algorithm to arbitrary Unicode inputs in $O(|\Sigma|)$ space, where $|\Sigma|$ denotes the number of distinct characters present.
