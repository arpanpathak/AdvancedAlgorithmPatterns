# 15.11 Find All Anagrams In A String

> **Source:** [`src/main/kotlin/string/sliding_window/FindAllAnagrams.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/sliding_window/FindAllAnagrams.kt)
> **Pattern:** fixed-window frequency compare · **Core page**

## The Problem

Given two strings `s` and `p`, return a list of all 0-indexed starting indices of contiguous substrings in `s` that are **anagrams** of `p`. An anagram of `p` is a permutation of `p` having the exact same length $|p|$ and identical character frequencies. Indices are returned in ascending order; if $|p| > |s|$ or no anagram exists in `s`, return an empty list `[]`.

- Constraints: $1 \le |s|, |p| \le 3 \times 10^4$; both strings consist of lowercase English letters (`'a'` to `'z'`).

## Examples

```
Input:  s = "cbaebabacd", p = "abc"
Output: [0, 6]
Explanation: Target p = "abc" has length 3 with frequency {a:1, b:1, c:1}.
  - Index 0: substring "cba" (indices [0, 2]) has frequency {a:1, b:1, c:1} -> match.
  - Index 6: substring "bac" (indices [6, 8]) has frequency {a:1, b:1, c:1} -> match.
  All other length-3 substrings ("bae", "aeb", "eba", "bab", "aba", "acd") do not
  match the frequency counts of "abc".
```

```
Input:  s = "abab", p = "ab"
Output: [0, 1, 2]
Explanation: Target p = "ab" has length 2 with frequency {a:1, b:1}.
  - Index 0: "ab" -> match.
  - Index 1: "ba" -> match.
  - Index 2: "ab" -> match.
  Every length-2 window is an anagram of "ab", yielding [0, 1, 2].
```

<figure>
<img src="../figures/ch15_find_all_anagrams.svg" alt="Find All Anagrams In A String diagram"/>
</figure>

## Intuition: Matching Character Frequency Vectors

Trace `s = "cbaebabacd"` with pattern `p = "abc"` (length `3`, target counts `{a: 1, b: 1, c: 1}`). The initial 3-character frame `"cba"` at index `0` has counts `{a: 1, b: 1, c: 1}`, so index `0` is recorded immediately. Shifting the frame one slot right to `"bae"` requires only incrementing `'e'` and decrementing `'c'` instead of recounting `'b'` and `'a'`. Continuing this single-add, single-drop slide across `s` reaches `"bac"` at index `6`, where the counts match `{a: 1, b: 1, c: 1}` again, producing `[0, 6]`.

### Why the Baseline Fails

Let $n = |s|$ be the haystack length and $m = |p|$ be the pattern length. Extracting every length-$m$ substring of `s` and rebuilding its frequency vector (or sorting its characters) from scratch repeats $m - 1$ character inspections on every shift, resulting in $O(n \cdot m)$ time. When $n = 3 \times 10^4$ and $m = 1.5 \times 10^4$, the baseline executes over $2 \times 10^8$ redundant increments.

### The Structural Invariant

A substring of `s` is an anagram of `p` if and only if both strings share the **same character frequency vector**. Because every candidate anagram has fixed length $m = |p|$, the algorithm initializes two 26-element count arrays (`pCount` and `sCount`) over the first $m$ characters and then slides the half-open window `[i - m, i)` rightward by one character per step. Physically, each iteration tests `pCount == sCount` for the current window starting at `i - m`, then increments `sCount[s[i]]` and decrements `sCount[s[i - m]]` whenever `i < n`:

```kotlin
val pCount = IntArray(26)
val sCount = IntArray(26)

for (i in p.indices) {
    pCount[p[i] - 'a']++
    sCount[s[i] - 'a']++
}

for (i in p.length..s.length) {
    if (pCount.contentEquals(sCount)) result.add(i - p.length)

    if (i < s.length) {                    // slide: add next, remove first
        sCount[s[i] - 'a']++
        sCount[s[i - p.length] - 'a']--
    }
}
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Pre-populating the initial window `[0, m)` separates warm-up from the main loop. On each iteration `i` from `m` through `n`, `sCount` already holds the exact frequency vector of `[i - m, i)`, so the equality test runs first and the slide (`+s[i]`, `-s[i - m]`) executes only when `i < n`.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Two boundary conditions require care: first, if `s.length < p.length`, the initialization loop `for (i in p.indices)` would index out of bounds unless guarded by an early return. Second, the main loop runs up to `s.length` *inclusive* so that the final window `[n - m, n)` is tested before termination, while the slide inside `if (i < s.length)` avoids reading `s[s.length]`.

</div>

### Intermediate State Progression (`s = "cbaebabacd"`, `p = "abc"`)

`pCount = {a:1, b:1, c:1}`, $m = 3$.

| `i` | Tested Window `[i - 3, i)` | `sCount` (non-zero) | Match? | Slide (`i < 10`): `+s[i]`, `-s[i - 3]` | `result` |
|-----|----------------------------|---------------------|--------|----------------------------------------|----------|
| 3 | `[0, 3)` `"cba"` | `{a:1, b:1, c:1}` | yes | `+'e'`, `-'c'` | `[0]` |
| 4 | `[1, 4)` `"bae"` | `{a:1, b:1, e:1}` | no | `+'b'`, `-'b'` | `[0]` |
| 5 | `[2, 5)` `"aeb"` | `{a:1, b:1, e:1}` | no | `+'a'`, `-'a'` | `[0]` |
| 6 | `[3, 6)` `"eba"` | `{a:1, b:1, e:1}` | no | `+'b'`, `-'e'` | `[0]` |
| 7 | `[4, 7)` `"bab"` | `{a:1, b:2}` | no | `+'a'`, `-'b'` | `[0]` |
| 8 | `[5, 8)` `"aba"` | `{a:2, b:1}` | no | `+'c'`, `-'a'` | `[0]` |
| 9 | `[6, 9)` `"bac"` | `{a:1, b:1, c:1}` | yes | `+'d'`, `-'b'` | `[0, 6]` |
| 10 | `[7, 10)` `"acd"` | `{a:1, c:1, d:1}` | no | loop ends (`i == 10`) | `[0, 6]` |

**Why compare fixed-size arrays directly?** Invoking `contentEquals` on `IntArray(26)` performs at most 26 comparisons per window, a constant cost per step that yields $O(26n) = O(n)$ total time. This uses the same frequency-vector representation as [9.2](../ch09-strings/group-anagrams.md) and [15.8](permutation-in-string.md).

## Approach 1: Exhaustive Substring Counting ($O(n \cdot |p|)$)

Extracting each substring of length $|p|$ and rebuilding its frequency vector from scratch is correct, but it repeats work across overlapping windows and requires $O(n \cdot |p|)$ time.

## Approach 2: Fixed-Size Sliding Window with Frequency Comparison (Optimal)

```kotlin
class FindAllAnagrams {
    /**
     * @param s haystack string
     * @param p anagram pattern
     * @return  start indices of p-anagram windows
     */
    fun findAnagrams(s: String, p: String): List<Int> {
        val result = mutableListOf<Int>()
        if (s.length < p.length) return result

        val pCount = IntArray(26)
        val sCount = IntArray(26)

        for (i in p.indices) {
            pCount[p[i] - 'a']++
            sCount[s[i] - 'a']++
        }

        for (i in p.length..s.length) {
            if (pCount.contentEquals(sCount)) result.add(i - p.length)

            if (i < s.length) {
                sCount[s[i] - 'a']++
                sCount[s[i - p.length] - 'a']--
            }
        }
        return result
    }
}
```

```java
import java.util.*;

public class FindAllAnagrams {
    /**
     * @param s haystack string
     * @param p anagram pattern
     * @return  start indices of p-anagram windows
     */
    public List<Integer> findAnagrams(String s, String p) {
        List<Integer> result = new ArrayList<>();
        if (s.length() < p.length()) return result;

        int[] pCount = new int[26], sCount = new int[26];

        for (int i = 0; i < p.length(); i++) {
            pCount[p.charAt(i) - 'a']++;
            sCount[s.charAt(i) - 'a']++;
        }

        for (int i = p.length(); i <= s.length(); i++) {
            if (Arrays.equals(pCount, sCount)) result.add(i - p.length());

            if (i < s.length()) {
                sCount[s.charAt(i) - 'a']++;
                sCount[s.charAt(i - p.length()) - 'a']--;
            }
        }

        return result;
    }
}
```

```cpp
#include <vector>
#include <string>

class FindAllAnagrams {
public:
    /**
     * @param s haystack string
     * @param p anagram pattern
     * @return  start indices of p-anagram windows
     */
    std::vector<int> findAnagrams(std::string s, std::string p) {
        std::vector<int> result;
        if (s.size() < p.size()) return result;

        int pCount[26] = {0}, sCount[26] = {0};

        for (int i = 0; i < (int)p.size(); i++) {
            pCount[p[i] - 'a']++;
            sCount[s[i] - 'a']++;
        }

        for (int i = p.size(); i <= (int)s.size(); i++) {
            if (std::equal(pCount, pCount + 26, sCount)) result.push_back(i - p.size());

            if (i < (int)s.size()) {
                sCount[s[i] - 'a']++;
                sCount[s[i - p.size()] - 'a']--;
            }
        }

        return result;
    }
};
```

```python
def find_anagrams(s: str, p: str) -> list[int]:
    """
    @param s: haystack string
    @param p: anagram pattern
    @return:  start indices of p-anagram windows
    """
    result = []
    if len(s) < len(p):
        return result

    from collections import Counter
    p_count = Counter(p)
    window = Counter(s[:len(p)])

    for i in range(len(p), len(s) + 1):
        if window == p_count:
            result.append(i - len(p))

        if i < len(s):
            window[s[i]] += 1
            window[s[i - len(p)]] -= 1
            if window[s[i - len(p)]] == 0:
                del window[s[i - len(p)]]

    return result
```

```rust
impl Solution {
    /// @param s haystack string
    /// @param p anagram pattern
    /// @return  start indices of p-anagram windows
    pub fn find_anagrams(s: String, p: String) -> Vec<i32> {
        let (sb, pb) = (s.as_bytes(), p.as_bytes());
        let mut result = Vec::new();
        if sb.len() < pb.len() {
            return result;
        }

        let mut p_count = [0; 26];
        let mut w_count = [0; 26];

        for i in 0..pb.len() {
            p_count[(pb[i] - b'a') as usize] += 1;
            w_count[(sb[i] - b'a') as usize] += 1;
        }

        for i in pb.len()..=sb.len() {
            if p_count == w_count {
                result.push((i - pb.len()) as i32);
            }

            if i < sb.len() {
                w_count[(sb[i] - b'a') as usize] += 1;
                w_count[(sb[i - pb.len()] - b'a') as usize] -= 1;
            }
        }

        result
    }
}
```

## Dry Run

**Input:** `s = "cbaebabacd"`, `p = "abc"`.

```
window [0,3) = "cba": counts {a:1,b:1,c:1} == p -> add 0.  slide: +'e'(1), -'c'(0)
window [1,4) = "bae": {a:1,b:1,e:1} != -> no.  slide: +'b' → {a:1,b:2,e:1}, -'b' → {a:1,b:1,e:1}
window [2,5) = "aeb": != .  slide: +'a'(2), -'a'(1) -> {a:1,b:1,e:1}
window [3,6) = "eba": != .  slide: +'b'(2), -'b'(1) -> {a:1,b:1,e:1}
window [4,7) = "bab": != .  slide: +'a'(2), -'e'(0) -> {a:2,b:2}... 
window [5,8) = "aba": != .  slide: +'c', -'a' -> {a:1,b:1,c:1}
window [6,9) = "bac": == p -> add 6.

Output: [0,6] ✓
```

The fixed window never recounts from scratch: each slide performs one increment and one decrement on the 26-slot vector, and `contentEquals` tests anagram equivalence in $O(26)$ time. For `s = "abab"` and `p = "ab"`, every window matches and produces `[0, 1, 2]`.

## Complexity

Let $n = |s|$ be the haystack length and $m = |p|$ be the pattern length (with $m \le n$ after the early-return guard).

**Time.** Constant $O(26)$ work per window across $n - m + 1$ positions plus $O(m)$ initialization:

$$
T(n) = O(26n) = O(n)
$$

Each slide executes one increment, one decrement, and at most 26 slot comparisons in `contentEquals`.

**Space.** Two fixed-size frequency arrays of length 26 (excluding the output list):

$$
S(n) = O(1)
$$

The `pCount` and `sCount` arrays remain 26 integers regardless of $n$ or $m$.

## Variants and Follow-Ups

- **Permutation In String** ([15.8](permutation-in-string.md)): the boolean decision variant that returns true as soon as any window matches.
- **Group Anagrams** ([9.2](../ch09-strings/group-anagrams.md)): static partitioning of strings using the same frequency-vector representation.
- **Design comparison:** A `formed` match counter (as in [15.2](minimum-window-substring.md)) can also maintain the count of matching characters in $O(1)$ per step, eliminating the 26-element scan. Because the alphabet size is fixed at 26 and the window length is constant, direct array comparison preserves $O(n)$ time complexity with simpler control flow.
