# 9.10 Find The Index Of The First Occurrence (KMP)

> **Source:** [`src/main/kotlin/string/pattern_matching/FindTheIndexofTheFirstOccurrenceIna String.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/pattern_matching/FindTheIndexofTheFirstOccurrenceIna%20String.kt)
> **Pattern:** KMP with the LPS array · **Core page**

## The Problem

Given two strings `haystack` and `needle`, return the index of the first occurrence of `needle` in `haystack`, or `-1` if `needle` is not present, in worst-case $O(n + m)$ time (the deterministic linear bound that the direct approach and Rabin-Karp in [9.8](find-the-index-of-the-first-occurrence.md) do not guarantee).

- Constraints: $1 \le n, m \le 10^4$; lowercase English letters.

## Examples

```
Input:  haystack = "sadbutsad", needle = "sad"
Output: 0
Explanation: The substring "sad" occurs at 0-based index 0 ("sad"butsad) and again at index 6 (sadbut"sad").
             The first occurrence starts at index 0.
```

```
Input:  haystack = "aabaabaafa", needle = "aabaaf"
Output: 3
Explanation: Matching from index 0 succeeds for "aabaa" (5 characters) before mismatching at haystack[5] = 'b' vs needle[5] = 'f'.
             The earliest full match of length 6 begins at index 3: haystack[3..8] = "aabaaf".
```

<figure>
<img src="../figures/ch09_find_the_index_of_the_first_occurrence_kmp.svg" alt="Find The Index Of The First Occurrence (KMP) diagram"/>
</figure>

## Intuition: Reusing Partial Matches via the LPS Array

Consider Example 2 with `haystack = "aabaabaafa"` and `needle = "aabaaf"`. Scanning from the start matches the first five characters `"aabaa"` before failing at text index `5` (`'b'` in `haystack` against `'f'` in `needle`). A brute-force matcher discards all five verified characters and restarts at text index `1`. Notice, however, that the matched prefix `"aabaa"` ends with `"aa"`, which is also the first two characters of `needle`. Keeping the text pointer fixed at index `5` (`'b'`) and sliding the pattern pointer back to index `2` (`'b'`) reuses those two matched `'a'`s and immediately matches `"baaf"` to locate `needle` at index `3`.

Let $n = |haystack|$ and $m = |needle|$ denote the lengths of the text and pattern. A direct sliding-window matcher aligns `needle[0]` with each text offset $s \in [0, n - m]$ and compares characters from left to right. On repetitive inputs such as `haystack = "aaaaa...ab"` and `needle = "aaab"`, the scan matches $m - 1$ characters before failing on the last position, then discards all $m - 1$ verified comparisons by retreating the text pointer to $s + 1$ and resetting the pattern pointer `j` to `0`. This redundant rescanning degrades worst-case time complexity to $\Theta(n \cdot m)$ (up to $10^8$ comparisons at $n = m = 10^4$). Even Rabin-Karp ([9.8](find-the-index-of-the-first-occurrence.md)) relies on probabilistic collision avoidance and falls back to $O(n \cdot m)$ under adversarial hash collisions.

The Knuth-Morris-Pratt (KMP) algorithm eliminates every backward step of the text pointer `i` by precomputing the self-overlapping structure of `needle`. For each pattern index $k \in [0, m)$, the **Longest Proper Prefix which is also a Suffix (LPS)** array stores the maximum length $\text{lps}[k] < k + 1$ such that `needle[0..lps[k]-1] == needle[k-lps[k]+1..k]` (the longest prefix of `needle[0..k]` strictly shorter than `needle[0..k]` that also appears at the end of `needle[0..k]`). When a mismatch occurs at `haystack[i] != needle[j]` with `j > 0`, the algorithm already knows that `haystack[i-j..i-1]` equals `needle[0..j-1]`. Consequently, any shift smaller than $j - \text{lps}[j - 1]$ is mathematically guaranteed to mismatch before reaching index `i`; physically, the search loop keeps `i` fixed and updates `j = lps[j - 1]`, sliding the pattern forward to preserve the longest already-matched prefix without re-examining earlier characters of `haystack`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Because `lps[j - 1]` records the longest proper border of `needle[0..j - 1]`, setting `j = lps[j - 1]` on a mismatch skips all provably futile alignments and keeps the text pointer `i` monotonically non-decreasing. Tracking the number of currently matched pattern characters with the potential function $\Phi = j$, each increment of `i` increases $j$ by at most $1$ and each fallback strictly decreases $j \ge 0$; thus total fallbacks cannot exceed total increments, bounding total search operations to at most $2n$ and total LPS construction operations to at most $2m$ for deterministic $O(n + m)$ worst-case time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

On a mismatch with `j > 0`, the text index `i` must remain fixed while `j` falls back to `lps[j - 1]`. Incrementing `i` during a fallback skips comparing `haystack[i]` against the shifted pattern character `needle[lps[j - 1]]` and misses valid overlapping occurrences such as `needle = "aabaaf"` inside `haystack = "aabaabaafa"`.

</div>

Tracing `needle = "aabaaf"` first builds `lps = [0, 1, 0, 1, 2, 0]`. Searching `haystack = "aabaabaafa"` illustrates how the fallback at `i = 5, j = 5` reuses the matched prefix `"aa"` (`lps[4] = 2`) without retreating `i`:

| Step | Text Index `i` (`haystack[i]`) | Pattern Index `j` (`needle[j]`) | Comparison | Action Taken | Next `(i, j)` |
|---|---|---|---|---|---|
| 0 | `0` (`'a'`) to `4` (`'a'`) | `0` to `4` | Five matches (`"aabaa"`) | Advance both `i` and `j` | `(5, 5)` |
| 1 | `5` (`'b'`) | `5` (`'f'`) | Mismatch (`j > 0`) | Fallback `j = lps[4] = 2`, keep `i = 5` | `(5, 2)` |
| 2 | `5` (`'b'`) | `2` (`'b'`) | Match | Advance both `i` and `j` | `(6, 3)` |
| 3 | `6` (`'a'`) | `3` (`'a'`) | Match | Advance both `i` and `j` | `(7, 4)` |
| 4 | `7` (`'a'`) | `4` (`'a'`) | Match | Advance both `i` and `j` | `(8, 5)` |
| 5 | `8` (`'f'`) | `5` (`'f'`) | Match (`j` reaches `6 == m`) | Return `i - j = 9 - 6 = 3` | Done (`3`) |

<figure>
<img src="../figures/ch09_find_the_index_of_the_first_occurrence_kmp_trace.svg" alt="KMP LPS Table and Fallback Trace"/>
</figure>

Constructing the LPS array applies the exact same automaton transition to `needle` matched against itself: `len` tracks the current border length, extends when `needle[j] == needle[len]`, and retreats via `len = lps[len - 1]` on mismatch. Both phases share the identical $O(n + m)$ potential bound with zero hash collisions and zero modular arithmetic.

## Approach 1: Direct Comparison and Rabin-Karp (see [9.8](find-the-index-of-the-first-occurrence.md))

For text length $n = |haystack|$ and pattern length $m = |needle|$, direct character-by-character comparison takes $O(n \cdot m)$ time in the worst case. Rabin-Karp achieves $O(n + m)$ expected time through rolling hashes, with a worst-case bound of $O(n \cdot m)$ under adversarial collisions due to the confirmation pass.

## Approach 2: KMP with the LPS Array (Optimal)

```kotlin
class `FindTheIndexofTheFirstOccurrenceIna String` {
    /**
     * @param haystack the string to search in
     * @param needle   the pattern to find
     * @return         first index of needle in haystack, or -1
     */
    fun strStr(haystack: String, needle: String): Int {
        if (needle.isEmpty()) return 0

        val (m, n) = needle.length to haystack.length
        val lps = buildLPS(needle)

        var (i, j) = 0 to 0          // i walks haystack, j walks needle

        while (i < n) {
            when {
                haystack[i] == needle[j] -> {      // characters match
                    i++; j++
                }
                j > 0 -> j = lps[j - 1]            // mismatch after a partial match: fall back
                else -> i++                        // mismatch at the start: advance text only
            }

            if (j == m) return i - j               // the whole pattern matched
        }
        return -1
    }

    // LPS: longest proper prefix of needle[0..i] that is also a suffix
    fun buildLPS(needle: String): IntArray {
        val lps = IntArray(needle.length)
        var (i, j) = 0 to 1

        while (j < needle.length) {
            when {
                needle[j] == needle[i] -> lps[j++] = ++i   // extend the prefix-suffix
                i != 0 -> i = lps[i - 1]                    // fall back like the search loop
                else -> lps[j++] = 0                        // no prefix-suffix at j
            }
        }
        return lps
    }
}
```

```java
public class FindTheIndexOfTheFirstOccurrenceKmp {
    /**
     * @param haystack the string to search in
     * @param needle   the pattern to find
     * @return         first index of needle in haystack, or -1
     */
    public int strStr(String haystack, String needle) {
        if (needle.isEmpty()) return 0;

        int[] lps = buildLPS(needle);
        int i = 0, j = 0;

        while (i < haystack.length()) {
            if (haystack.charAt(i) == needle.charAt(j)) { i++; j++; }
            else if (j > 0) j = lps[j - 1];              // fall back
            else i++;                                    // mismatch at the start

            if (j == needle.length()) return i - j;      // pattern found
        }

        return -1;
    }

    private int[] buildLPS(String needle) {
        int[] lps = new int[needle.length()];
        int i = 0, j = 1;

        while (j < needle.length()) {
            if (needle.charAt(j) == needle.charAt(i)) lps[j++] = ++i;
            else if (i != 0) i = lps[i - 1];
            else lps[j++] = 0;
        }

        return lps;
    }
}
```

```cpp
#include <string>
#include <vector>

class FindTheIndexOfTheFirstOccurrenceKmp {
    std::vector<int> buildLPS(const std::string& needle) {
        std::vector<int> lps(needle.size(), 0);
        int len = 0, i = 1;

        while (i < (int)needle.size()) {
            if (needle[i] == needle[len]) lps[i++] = ++len;
            else if (len != 0) len = lps[len - 1];
            else lps[i++] = 0;
        }

        return lps;
    }

public:
    /**
     * @param haystack the string to search in
     * @param needle   the pattern to find
     * @return         first index of needle in haystack, or -1
     */
    int strStr(std::string haystack, std::string needle) {
        if (needle.empty()) return 0;

        auto lps = buildLPS(needle);
        int i = 0, j = 0;

        while (i < (int)haystack.size()) {
            if (haystack[i] == needle[j]) { i++; j++; }
            else if (j > 0) j = lps[j - 1];              // fall back
            else i++;                                    // mismatch at the start

            if (j == (int)needle.size()) return i - j;   // pattern found
        }

        return -1;
    }
};
```

```python
def str_str(haystack: str, needle: str) -> int:
    """
    @param haystack: the string to search in
    @param needle:   the pattern to find
    @return:         first index of needle in haystack, or -1
    """
    if not needle:
        return 0

    def build_lps(p: str) -> list[int]:
        lps = [0] * len(p)
        i, j = 0, 1

        while j < len(p):
            if p[j] == p[i]:
                i += 1
                lps[j] = i
                j += 1
            elif i != 0:
                i = lps[i - 1]
            else:
                lps[j] = 0
                j += 1

        return lps

    lps = build_lps(needle)
    i = j = 0

    while i < len(haystack):
        if haystack[i] == needle[j]:
            i += 1
            j += 1
        elif j > 0:
            j = lps[j - 1]              # fall back
        else:
            i += 1                      # mismatch at the start

        if j == len(needle):
            return i - j                # pattern found

    return -1
```

```rust
impl Solution {
    /// @param haystack the string to search in
    /// @param needle   the pattern to find
    /// @return         first index of needle in haystack, or -1
    pub fn str_str(haystack: String, needle: String) -> i32 {
        let (h, n) = (haystack.as_bytes(), needle.as_bytes());
        if n.is_empty() {
            return 0;
        }

        let mut lps = vec![0usize; n.len()];
        let (mut len, mut j) = (0usize, 1usize);

        while j < n.len() {
            if n[j] == n[len] {
                len += 1;
                lps[j] = len;
                j += 1;
            } else if len != 0 {
                len = lps[len - 1];
            } else {
                j += 1;
            }
        }

        let (mut i, mut j) = (0usize, 0usize);

        while i < h.len() {
            if h[i] == n[j] {
                i += 1;
                j += 1;
                if j == n.len() {
                    return (i - j) as i32;
                }
            } else if j > 0 {
                j = lps[j - 1];
            } else {
                i += 1;
            }
        }
        -1
    }
}
```

## Dry Run

**Input:** `haystack = "aabaabaafa"`, `needle = "aabaaf"`.

```
buildLPS("aabaaf"): a a b a a f
  lps = [0,1,0,1,2,0]   (the "aa" suffix of the first five chars has length 2)

search:
i=0..4: a,a,b,a,a match (j=5).  i=5: h[5]='b' vs n[5]='f' MISMATCH.
  j = lps[4] = 2.   (the matched prefix "aabaa" has suffix "aa" = prefix of needle)
i=5: h[5]='b' vs n[2]='b' match -> i=6,j=3.  h[6]='a' vs n[3]='a' -> i=7,j=4.
h[7]='a' vs n[4]='a' -> i=8,j=5.  h[8]='f' vs n[5]='f' -> i=9,j=6 == m -> return 9-6=3 ✓
```

The mismatch at `i = 5` illustrates the KMP transition: instead of restarting at `j = 0` and re-reading `aaba`, the LPS fallback sets `j = 2` and resumes at `'b'`, which is already aligned with the text. The text pointer `i` never retreats, resulting in a single pass over `haystack` and a single preprocessing pass over `needle`.

## Complexity

Let $n = |haystack|$ and $m = |needle|$ be the lengths of the text and pattern.

**Time.** Building the LPS array performs at most $2m$ iterations and the search loop performs at most $2n$ iterations because `i` never retreats and each fallback strictly decreases `j`:

$$
T(n, m) = O(n + m) \quad \text{(worst case, guaranteed)}
$$

**Space.** The LPS table stores one integer per pattern character:

$$
S(m) = O(m)
$$

## Variants and Follow-Ups

- **Rabin-Karp** ([9.8](find-the-index-of-the-first-occurrence.md)): achieves expected linear time using rolling hashes, whereas KMP provides a deterministic linear character-based bound. Comparing the two algorithms highlights the trade-off between probabilistic hashing and automaton-based preprocessing.
- **Repeated String Match and `strStr` family**: applies the same linear search to string rotations and repeated patterns.
- **Analysis question:** *Why does `i` never move backward?* Every mismatch either advances `i` (when `j == 0`) or reduces `j` via `lps[j - 1]`, which shifts the pattern forward to the longest prefix already matched against the text. Consequently, `haystack` is scanned once and the total number of pattern fallbacks is bounded by the number of prior increments to `j`, establishing worst-case $O(n + m)$ complexity.
