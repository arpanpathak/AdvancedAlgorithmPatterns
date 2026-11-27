# 15.13 Minimum Window Subsequence

> **Source:** [`src/main/kotlin/string/sliding_window/MinimumWindowSubsequence.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/sliding_window/MinimumWindowSubsequence.kt)
> **Pattern:** forward-backward two-pointer · **Core page**

## The Problem

Given two strings `s1` and `s2`, return the **minimum-length contiguous substring** of `s1` such that `s2` is a **subsequence** of that substring (meaning `s2` can be formed from the substring by deleting zero or more characters without changing the relative order of the remaining characters). If no such substring exists, return `""`. If multiple substrings share the same minimum length, return the one with the smallest starting index.

- Constraints: $1 \le |s_1| \le 2 \times 10^4$; $1 \le |s_2| \le 100$; lowercase English letters.

## Examples

```
Input:  s1 = "abcdebdde", s2 = "bde"
Output: "bcde"
Explanation: Contiguous substrings of s1 containing "bde" as a subsequence include:
  - "bcde" (indices [1, 4], length 4: 'b' at 1, 'd' at 3, 'e' at 4)
  - "bdde" (indices [5, 8], length 4: 'b' at 5, 'd' at 6 or 7, 'e' at 8)
  Both have minimum length 4; the tie-breaking rule selects "bcde" because its
  starting index 1 is smaller than 5.
```

```
Input:  s1 = "abcde", s2 = "aec"
Output: ""
Explanation: Although 'a', 'e', and 'c' all appear in s1, 'c' (index 2) precedes
  'e' (index 4). No contiguous substring contains 'a', 'e', and 'c' in order,
  so the result is "".
```

<figure>
<img src="../figures/ch15_minimum_window_subsequence.svg" alt="Minimum Window Subsequence diagram"/>
</figure>

## Intuition: Forward Match Followed by Backward Contraction

Trace `s1 = "abcdebdde"` and `s2 = "bde"` concretely. Scanning forward from index `0` matches `'b'` at index `1`, `'d'` at index `3`, and `'e'` at index `4`, establishing that the earliest window containing `"bde"` as a subsequence ends at `end = 4`. Walking backward from index `4` to match `'e'` (`4`), `'d'` (`3`), and `'b'` (`1`) in reverse tightens the left boundary to index `1`, yielding `"bcde"` (length `4`). Resuming the next forward scan at `start + 1 = 2` matches `'b'` (`5`), `'d'` (`6`), and `'e'` (`8`), and walking backward from `8` tightens to `"bdde"` (`[5..8]`, also length `4`), so the earlier tie-winner `"bcde"` is retained.

### Why the Baseline Fails

Let $n = |s_1|$ be the haystack length and $m = |s_2|$ be the needle length. Frequency-map sliding windows such as [15.2](minimum-window-substring.md) cannot solve this problem because character *order* matters: `"edb"` contains the same character counts as `"bde"` but does not contain `"bde"` as a subsequence. Meanwhile, a brute-force scan that tests every substring `s1[l..r]` for subsequence membership requires $O(n^3)$ time, and full two-dimensional dynamic programming requires $O(n \cdot m)$ space.

### The Structural Invariant

Subsequence validity is monotone in both directions: if `s2` is a subsequence of `s1[l..r]`, then for a fixed ending index `end`, walking backward from `end` and greedily matching `s2` in reverse locates the *rightmost* starting index `start` such that `s2` is a subsequence of `s1[start..end]`. In the algorithm, pointer `i` scans `s1` while pointer `j` tracks the matched position in `s2`, alternating between two phases:

1. **Forward expansion:** Scan `i` rightward while matching `s2[0..m - 1]` in order to locate the earliest ending index `end` of a valid window.
2. **Backward contraction:** Starting at `end`, walk `i` leftward while matching `s2[m - 1..0]` in reverse to tighten the left boundary to its rightmost valid index `start`, then reset `j = 0` and resume scanning at `start + 1`.

```kotlin
if (s2.length > s1.length) return ""

var minStart = -1
var minLength = Int.MAX_VALUE
var i = 0
var j = 0

while (i < s1.length) {
    if (s1[i] == s2[j]) {
        j++

        if (j == s2.length) {
            // full match: shrink backward
            var end = i
            j--

            while (j >= 0) {
                if (s1[i] == s2[j]) j--
                i--
            }
            i++
            j = 0

            if (end - i + 1 < minLength) {
                minLength = end - i + 1
                minStart = i
            }
        }
    }
    i++
}
return if (minStart == -1) "" else s1.substring(minStart, minStart + minLength)
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Greedy backward matching from `end` is provably optimal for that endpoint: matching each `s2[j]` as close to `end` as possible maximizes the starting index `start` and therefore minimizes `end - start + 1`. Resuming the next forward scan at `start + 1` (not `end + 1`) guarantees that overlapping shorter windows starting inside `[start + 1..end]` are never skipped.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Resuming the next forward scan at `end + 1` instead of `start + 1` fails whenever an optimal window overlaps the previous match (for example, `s1 = "fgrqsqsnodwmxzkzxwqegkndaa"`, `s2 = "fnok"` or any input where a second occurrence of `s2[0]` appears inside the first match). Also note the strict inequality `end - i + 1 < minLength` required by the tie-breaking contract (return the earliest starting index on ties).

</div>

### Intermediate State Progression (`s1 = "abcdebdde"`, `s2 = "bde"`)

| Phase | Pointer Movement | Matched Indices in `s1` | Resulting Window | Length | `best` |
|-------|------------------|-------------------------|------------------|--------|--------|
| Forward 1 | `i: 0 -> 4` | `1 ('b'), 3 ('d'), 4 ('e')` | `[0..4]` (`end = 4`) | 5 (loose) | `""` |
| Backward 1 | `i: 4 -> 1` | `4 ('e'), 3 ('d'), 1 ('b')` | `[1..4]` `"bcde"` | 4 | `"bcde"` |
| Forward 2 | Resume `i = 2 -> 8` | `5 ('b'), 6 ('d'), 8 ('e')` | `[2..8]` (`end = 8`) | 7 (loose) | `"bcde"` |
| Backward 2 | `i: 8 -> 5` | `8 ('e'), 7 ('d'), 5 ('b')` | `[5..8]` `"bdde"` | 4 (tie) | `"bcde"` |

<figure>
<img src="../figures/ch15_minimum_window_subsequence_trace.svg" alt="Minimum Window Subsequence forward-backward sweep trace"/>
</figure>

**Why restore `i++` after the backward loop?** On the iteration that matches `s2[0]`, the inner `while (j >= 0)` decrements both `j` (to `-1`) and `i` (one slot to the left of the matched start). Incrementing `i` once restores `i` to the exact start index of the tight window, and the outer loop's trailing `i++` then advances the next forward scan to `start + 1`.

## Approach 1: Forward-Backward Two-Pointer Sweep (Optimal Space)

```kotlin
class MinimumWindowSubsequence {
    /**
     * @param s1 haystack
     * @param s2 needle (subsequence)
     * @return   shortest window or ""
     */
    fun minWindow(s1: String, s2: String): String {
        if (s2.length > s1.length) return ""

        var minStart = -1
        var minLength = Int.MAX_VALUE
        var i = 0
        var j = 0

        while (i < s1.length) {
            if (s1[i] == s2[j]) {
                j++

                if (j == s2.length) {
                    val end = i
                    j--

                    while (j >= 0) {
                        if (s1[i] == s2[j]) j--
                        i--
                    }
                    i++
                    j = 0

                    if (end - i + 1 < minLength) {
                        minLength = end - i + 1
                        minStart = i
                    }
                }
            }
            i++
        }
        return if (minStart == -1) "" else s1.substring(minStart, minStart + minLength)
    }
}
```

```java
public class MinimumWindowSubsequence {
    /**
     * @param s1 haystack
     * @param s2 needle (subsequence)
     * @return   shortest window or ""
     */
    public String minWindow(String s1, String s2) {
        if (s2.length() > s1.length()) return "";

        int minStart = -1, minLength = Integer.MAX_VALUE;
        int i = 0, j = 0;

        while (i < s1.length()) {
            if (s1.charAt(i) == s2.charAt(j)) {
                j++;

                if (j == s2.length()) {
                    int end = i;
                    j--;

                    while (j >= 0) {
                        if (s1.charAt(i) == s2.charAt(j)) j--;
                        i--;
                    }
                    i++;
                    j = 0;

                    if (end - i + 1 < minLength) {
                        minLength = end - i + 1;
                        minStart = i;
                    }
                }
            }
            i++;
        }

        return minStart == -1 ? "" : s1.substring(minStart, minStart + minLength);
    }
}
```

```cpp
#include <string>
#include <climits>

class MinimumWindowSubsequence {
public:
    /**
     * @param s1 haystack
     * @param s2 needle (subsequence)
     * @return   shortest window or ""
     */
    std::string minWindow(std::string s1, std::string s2) {
        if (s2.size() > s1.size()) return "";

        int minStart = -1, minLength = INT_MAX;
        int i = 0, j = 0;

        while (i < (int)s1.size()) {
            if (s1[i] == s2[j]) {
                j++;

                if (j == (int)s2.size()) {
                    int end = i;
                    j--;

                    while (j >= 0) {
                        if (s1[i] == s2[j]) j--;
                        i--;
                    }
                    i++;
                    j = 0;

                    if (end - i + 1 < minLength) {
                        minLength = end - i + 1;
                        minStart = i;
                    }
                }
            }
            i++;
        }

        return minStart == -1 ? "" : s1.substr(minStart, minLength);
    }
};
```

```python
def min_window(s1: str, s2: str) -> str:
    """
    @param s1: haystack
    @param s2: needle (subsequence)
    @return:   shortest window or ""
    """
    if len(s2) > len(s1):
        return ""

    min_start = -1
    min_length = float("inf")
    i = j = 0

    while i < len(s1):
        if s1[i] == s2[j]:
            j += 1

            if j == len(s2):
                end = i
                j -= 1

                while j >= 0:
                    if s1[i] == s2[j]:
                        j -= 1
                    i -= 1

                i += 1
                j = 0

                if end - i + 1 < min_length:
                    min_length = end - i + 1
                    min_start = i

        i += 1

    return "" if min_start == -1 else s1[min_start:min_start + min_length]
```

```rust
impl Solution {
    /// @param s1 haystack
    /// @param s2 needle (subsequence)
    /// @return   shortest window or ""
    pub fn min_window(s1: String, s2: String) -> String {
        let (a, b) = (s1.as_bytes(), s2.as_bytes());
        if b.len() > a.len() {
            return String::new();
        }

        let mut best: Option<(usize, usize)> = None;
        let (mut i, mut j) = (0usize, 0usize);

        while i < a.len() {
            if a[i] == b[j] {
                j += 1;
                if j == b.len() {
                    let end = i;
                    let mut back = i;

                    while j > 0 {
                        if a[back] == b[j - 1] {
                            j -= 1;
                        }
                        if j > 0 {
                            back -= 1;
                        }
                    }
                    let len = end - back + 1;
                    if best.map_or(true, |(_, best_len)| len < best_len) {
                        best = Some((back, len));
                    }
                    i = back;
                }
            }
            i += 1;
        }

        best.map_or_else(String::new, |(start, len)| s1[start..start + len].to_string())
    }
}
```

## Dry Run

**Input:** `s1 = "abcdebdde"`, `s2 = "bde"`.

```
Indices of s1: 0:a, 1:b, 2:c, 3:d, 4:e, 5:b, 6:d, 7:d, 8:e

Forward pass 1 (start i = 0):
  i=1 ('b' == s2[0]) -> j=1
  i=3 ('d' == s2[1]) -> j=2
  i=4 ('e' == s2[2]) -> j=3 (full match, end = 4)
Backward shrink from i = 4:
  i=4 ('e' == s2[2]) -> j=1
  i=3 ('d' == s2[1]) -> j=0
  i=2 ('c')
  i=1 ('b' == s2[0]) -> j=-1, i=0 -> restore i=1, j=0
  Window [1, 4] = "bcde" (length 4) -> minStart = 1, minLength = 4.
  Outer loop increments i to 2.

Forward pass 2 (start i = 2):
  i=5 ('b' == s2[0]) -> j=1
  i=6 ('d' == s2[1]) -> j=2
  i=8 ('e' == s2[2]) -> j=3 (full match, end = 8)
Backward shrink from i = 8:
  i=8 ('e' == s2[2]) -> j=1
  i=7 ('d' == s2[1]) -> j=0
  i=6 ('d')
  i=5 ('b' == s2[0]) -> j=-1, i=4 -> restore i=5, j=0
  Window [5, 8] = "bdde" (length 4) -> not strictly shorter than 4, keep "bcde".
  Outer loop increments i to 6; no further match for 'b'.

Output: "bcde" ✓
```

## Complexity

Let $n = |s_1|$ be the haystack length and $m = |s_2|$ be the subsequence length.

**Time.** Each forward-backward cycle advances the starting position by at least 1, and in the worst case a match can re-scan up to $O(n)$ characters per matched subsequence:

$$
T(n, m) = O(n \cdot m)
$$

Because resuming at `start + 1` can revisit overlapping characters between consecutive matches (for example, repeated copies of `s2[0]` followed by a long suffix), the backward contraction and subsequent forward rescan multiply to $O(n \cdot m)$ in the worst case.

**Space.** Constant scalar indices:

$$
S(n, m) = O(1)
$$

Only the four integer trackers `i`, `j`, `minStart`, and `minLength` are stored in place of an $n \times m$ DP table.

## Variants and Follow-Ups

- **Minimum Window Substring** ([15.2](minimum-window-substring.md)): the order-independent multiset variant solved in $O(n)$ time with frequency maps and a `formed` counter.
- **Dynamic programming alternative:** Defining $dp[i][j]$ as the largest starting index in `s1[0..i]` that contains `s2[0..j]` as a subsequence also achieves $O(n \cdot m)$ worst-case time, trading $O(m)$ or $O(n \cdot m)$ auxiliary space for a deterministic single-direction pass.
