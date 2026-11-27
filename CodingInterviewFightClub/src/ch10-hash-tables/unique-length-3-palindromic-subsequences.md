# 10.20 Unique Length-3 Palindromic Subsequences

> **Source**: [`src/main/kotlin/string/hashtable/UniqueLength3PalindromicSubsequence.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/hashtable/UniqueLength3PalindromicSubsequence.kt)
> **Pattern**: first/last positions + middle set · **Core page**

## The Problem

Given a lowercase English string `s` of length $n$, return the number of **distinct** palindromic **subsequences** of `s` that have length $3$ (strings of the form `c x c` such as `"aba"` or `"aaa"`). A subsequence is formed by deleting zero or more characters without changing the relative order of the remaining characters (characters need not be contiguous). Even if the same length-3 palindrome appears across multiple index triples $(i, j, k)$, it is counted only once.

- Constraints: $3 \le n \le 10^5$; `s` consists exclusively of lowercase English letters.

## Examples

```
Example 1
Input:  s = "aabca"
Output: 3
Explanation:
  Outer letter 'a' spans indices 0 to 4, enclosing interior substring "abc".
  Its 3 distinct middle characters ('a', 'b', 'c') form the 3 distinct
  palindromic subsequences "aaa", "aba", and "aca".
  Letters 'b' and 'c' each appear once and cannot form an outer pair.

Example 2
Input:  s = "adc"
Output: 0
Explanation:
  Every character appears only once, so no outer pair of matching characters exists.

Example 3
Input:  s = "bbcbaba"
Output: 4
Explanation:
  Outer 'b' spans indices 0 to 5 (interior "bcba", distinct middles {'b', 'c', 'a'})
  yielding "bbb", "bcb", and "bab".
  Outer 'a' spans indices 4 to 6 (interior "b", distinct middle {'b'})
  yielding "aba". Total distinct length-3 palindromes = 3 + 1 = 4.
```

<figure>
<img src="../figures/ch10_unique_length_3_palindromic_subsequences.svg" alt="Unique Length-3 Palindromic Subsequences diagram"/>
</figure>

## Intuition: Outermost Character Span and Distinct Middle Characters

Consider `s = "aabca"`. Every length-3 palindrome has the form `c x c`, where the first and last letters match. For outer letter `'a'`, the earliest occurrence is at index `0` and the latest occurrence is at index `4`; the interior slice between them is `"abc"`, which holds three distinct middle letters (`'a'`, `'b'`, `'c'`), producing `"aaa"`, `"aba"`, and `"aca"`. Letters `'b'` (only at index `2`) and `'c'` (only at index `3`) have no second occurrence and contribute `0`, yielding `3` distinct palindromes in total.

On a string of length $n$, enumerating all $\binom{n}{3} = \Theta(n^3)$ index triples $(i, j, k)$ with $i < j < k$ and `s[i] == s[k]` requires on the order of $10^{14}$ operations when $n = 10^5$. Fixing each middle index $j$ and scanning outward for matching characters still requires $\Theta(n^2)$ time without precomputed character boundaries.

Formalizing the outermost span reduces the problem to at most $26$ linear scans. Let $\Sigma$ denote the 26-letter lowercase alphabet; every length-3 palindrome `c x c` is uniquely identified by an ordered pair $(c, x) \in \Sigma \times \Sigma$. For a fixed outer character $c \in \Sigma$, let $f(c)$ and $l(c)$ denote its first and last indices in `s`. For any pair of matching indices $i < k$ with $s[i] = s[k] = c$, the boundary inequality $f(c) \le i < k \le l(c)$ implies interval containment:

$$(i, k) \subseteq (f(c), l(c))$$

In the algorithm, this containment means that no interior pair $(i, k)$ can enclose a middle character absent from the single outermost slice `s[f(c) + 1 .. l(c) - 1]`, so iterating over at most $|\Sigma| = 26$ distinct outer characters and summing the set cardinality of each outermost interior slice counts every unique palindrome in $O(|\Sigma| \cdot n) = O(n)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

The outermost span $(f(c), l(c))$ subsumes every interior span $(i, k)$ for outer character $c$. Counting the distinct characters in `s[f(c) + 1 .. l(c) - 1]` for each of the at most $26$ alphabet symbols captures every unique palindrome `c x c` (at most $26^2 = 676$ in total) in $O(|\Sigma| \cdot n) = O(n)$ time.

</div>

<div class="callout warn">
<span class="label">Empty-span boundary</span>

A character appearing once ($f(c) = l(c)$) or only at adjacent indices ($l(c) = f(c) + 1$) encloses zero interior positions. Checking `end - start > 1` before slicing prevents empty scans and invalid substring bounds.

</div>

Tracing `s = "aabca"` shows how each distinct character contributes to the final count:

| Outer `c` | `first[c]` | `last[c]` | Interior slice `s[first+1 .. last-1]` | Distinct middles | Added | Cumulative `count` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `'a'` | `0` | `4` | `"abc"` | `{'a', 'b', 'c'}` | `3` | `3` |
| `'b'` | `2` | `2` | empty (`end - start <= 1`) | `{}` | `0` | `3` |
| `'c'` | `3` | `3` | empty (`end - start <= 1`) | `{}` | `0` | `3` |

Recording per-character positions and summing the set cardinality of each outermost interior slice implements this invariant directly:

```kotlin
val charPositions = mutableMapOf<Char, MutableList<Int>>()
s.forEachIndexed { index, char ->
    charPositions.computeIfAbsent(char) { mutableListOf() }.add(index)
}

var count = 0
for ((char, positions) in charPositions) {
    val start = positions.first()
    val end = positions.last()
    if (end - start > 1) {
        count += s.substring(start + 1, end).toSet().size    // distinct middles
    }
}
```

**Why only the first and last occurrences matter.** The interval between the first and last indices of `c` contains every index enclosed by any inner pair of `c` occurrences. Its set of middle characters is therefore a superset of every inner pair's middle set, so evaluating a single outermost pair per character captures all possible palindromes with outer character `c`.

**Why a set is used for middle characters.** Because the problem counts *distinct* subsequences, each distinct character `x` appearing in `s[first + 1 .. last - 1]` contributes exactly one palindrome `c x c`, regardless of how many times `x` occurs in that span.

## Approach 1: Enumerate All Triples ($O(n^3)$)

Iterate over every index triple $i < j < k$, check whether `s[i] == s[k]`, and insert the resulting 3-character string into a set. This method is correct, but $O(n^3)$ time is infeasible for $n \le 10^5$.

## Approach 2: First/Last Positions and Middle Sets (Optimal)

```kotlin
class UniqueLength3PalindromicSubsequence {
    /**
     * @param s input string
     * @return  count of distinct length-3 palindromes
     */
    fun countPalindromicSubsequence(s: String): Int {
        val charPositions = mutableMapOf<Char, MutableList<Int>>()

        s.forEachIndexed { index, char ->
            charPositions.computeIfAbsent(char) { mutableListOf() }.add(index)
        }

        var count = 0

        for ((char, positions) in charPositions) {
            val start = positions.first()
            val end = positions.last()

            if (end - start > 1) {
                count += s.substring(start + 1, end).toSet().size
            }
        }
        return count
    }
}
```

```java
import java.util.*;

public class UniqueLength3PalindromicSubsequences {
    /**
     * @param s input string
     * @return  count of distinct length-3 palindromes
     */
    public int countPalindromicSubsequence(String s) {
        int[] first = new int[26], last = new int[26];
        Arrays.fill(first, -1);

        for (int i = 0; i < s.length(); i++) {
            int idx = s.charAt(i) - 'a';
            if (first[idx] == -1) first[idx] = i;
            last[idx] = i;
        }

        int count = 0;

        for (int c = 0; c < 26; c++) {
            if (first[c] == -1) continue;

            Set<Character> middles = new HashSet<>();

            for (int i = first[c] + 1; i < last[c]; i++) {
                middles.add(s.charAt(i));
            }
            count += middles.size();
        }

        return count;
    }
}
```

```cpp
#include <string>
#include <vector>
#include <unordered_set>

class UniqueLength3PalindromicSubsequences {
public:
    /**
     * @param s input string
     * @return  count of distinct length-3 palindromes
     */
    int countPalindromicSubsequence(std::string s) {
        std::vector<int> first(26, -1), last(26, -1);

        for (int i = 0; i < (int)s.size(); i++) {
            int idx = s[i] - 'a';
            if (first[idx] == -1) first[idx] = i;
            last[idx] = i;
        }

        int count = 0;

        for (int c = 0; c < 26; c++) {
            if (first[c] == -1) continue;

            std::unordered_set<char> middles;

            for (int i = first[c] + 1; i < last[c]; i++) middles.insert(s[i]);
            count += middles.size();
        }

        return count;
    }
};
```

```python
def count_palindromic_subsequence(s: str) -> int:
    """
    @param s: input string
    @return:  count of distinct length-3 palindromes
    """
    first, last = {}, {}

    for i, ch in enumerate(s):
        first.setdefault(ch, i)
        last[ch] = i

    count = 0

    for ch in first:
        if last[ch] - first[ch] > 1:
            count += len(set(s[first[ch] + 1:last[ch]]))

    return count
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param s input string
    /// @return  count of distinct length-3 palindromes
    pub fn count_palindromic_subsequence(s: String) -> i32 {
        let bytes = s.as_bytes();
        let mut first = [None; 26];
        let mut last = [0; 26];

        for (i, &b) in bytes.iter().enumerate() {
            let idx = (b - b'a') as usize;
            first[idx].get_or_insert(i);
            last[idx] = i;
        }

        let mut count = 0;

        for c in 0..26 {
            let Some(f) = first[c] else { continue };
            let l = last[c];
            if l > f + 1 {
                count += bytes[f + 1..l].iter().collect::<HashSet<_>>().len();
            }
        }
        count as i32
    }
}
```

## Dry Run

**Input:** `s = "aabca"`.

```
positions: a:[0,1,4], b:[2], c:[3]
'a': start 0, end 4.  middles = {a, b, c} (from "abc") -> 3.
'b': start == end -> skip.  'c': skip.

Output: 3 ✓  ("aaa" via (0,1,4), "aba" via (0,2,4), "aca" via (0,3,4))
```

Each character's outermost span determines every distinct length-3 palindrome framed by that character. For `s = "adc"`, no character appears more than once, so no valid span exists and the output is `0`.

## Complexity

**Time.** Recording positions and scanning the span for at most $26$ distinct outer characters:

$$
T(n) = O(26 \cdot n) = O(n)
$$

**Space.** Storing position lists in the Kotlin version takes $O(n)$ space; storing only `first` and `last` arrays of size $26$ reduces auxiliary space to $O(1)$:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Count Palindromic Substrings**: counts contiguous palindromic substrings rather than fixed-length subsequences.
- **Interview follow-up:** "Why is one outer pair per character sufficient?" The outermost pair `(first[c], last[c])` encloses every index that any inner pair of `c` occurrences can enclose. Because distinctness is counted per middle character, the outermost span maximizes and subsumes all inner spans.
