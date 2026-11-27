# 15.1 Longest Substring Without Repeating Characters

> **Source:** [`src/main/kotlin/sliding_window/LongestSubstringWithoutRepeatingCharacter.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sliding_window/LongestSubstringWithoutRepeatingCharacter.kt)
> **Pattern:** last-index map · **Core page**

## The Problem

Given a string `s`, return the length of the **longest contiguous substring without repeating characters**. Every character inside the chosen substring must be pairwise distinct (comparison is case-sensitive and includes digits, symbols, and spaces). If `s` is empty (`""`), return `0`.

- Constraints: $0 \le n \le 5 \times 10^4$; `s` consists of printable ASCII characters.

## Examples

```
Input:  s = "abcabcbb"
Output: 3
Explanation: The longest substrings with all distinct characters are "abc"
  (indices [0, 2]), "bca" ([1, 3]), "cab" ([2, 4]), and "abc" ([3, 5]), each of
  length 3. Every length-4 substring repeats at least one character.
```

```
Input:  s = "bbbbb"
Output: 1
Explanation: Every character is 'b', so any substring of length 2 or greater
  repeats 'b'. The longest valid substring is "b" of length 1.
```

```
Input:  s = "pwwkew"
Output: 3
Explanation: The longest valid substrings are "wke" (indices [2, 4]) and "kew"
  (indices [3, 5]), each of length 3. Note that "pwke" has length 4, but it is a
  subsequence rather than a contiguous substring.
```

<figure>
<img src="../figures/ch15_longest_substring_without_repeating_characters.svg" alt="Longest Substring Without Repeating Characters diagram"/>
</figure>

## Intuition: Jumping the Left Boundary Past a Duplicate

Trace `s = "pwwkew"` by hand with a growing frame `[left, right]`. Starting at index `0`, the window expands to `"p"` (length 1) and `"pw"` (length 2). At index `2`, a second `'w'` arrives while the previous `'w'` sits at index `1`. Any substring ending at index `2` that starts at index `0` or `1` contains both `'w'`s, so `left` jumps straight past the earlier `'w'` to index `2`, forming `"w"`. Expanding through `'k'` and `'e'` builds `"wke"` (length 3), and when another `'w'` appears at index `5`, `left` jumps past index `2` to index `3`, forming `"kew"` (length 3).

### Why the Baseline Fails

Let $n = |s|$ denote the length of the input string. An exhaustive scan tests every substring `s[l..r]` (for starting index `l` and ending index `r`) for duplicate characters. Even with a rolling hash set that restarts from each left endpoint `l`, the inner loop re-reads overlapping characters across consecutive starting positions. On a string of $n$ distinct characters, the baseline inspects $\frac{n(n + 1)}{2}$ character positions, yielding $O(n^2)$ time because it discards the fact that the substring `s[l + 1..r - 1]` is already duplicate-free.

### The Structural Invariant

Two indices delimit the active duplicate-free window `[left, right]`. Suppose the incoming character `s[right]` already lies inside `[left, right - 1]` at an earlier index $p$. Every substring starting at or before $p$ and ending at `right` contains two copies of `s[right]` and is therefore invalid. Consequently, no valid window ending at `right` can begin before $p + 1$, so the algorithm **advances `left` directly past the previous occurrence of `s[right]`** via `left = max(left, p + 1)`. In the algorithm, this single `max` update prunes all invalid starting positions in $[left, p]$ at once without stepping `left` one index at a time:

```
lastIndex[c] = the most recent position of c (else -1)
for right in s.indices:
    left = max(left, lastIndex[s[right]] + 1)   # repeat -> jump past it
    max = max(max, right - left + 1)
    lastIndex[s[right]] = right                 # remember for the future
```

<div class="callout keyidea">
<span class="label">Key idea</span>

The uniqueness invariant depends exclusively on the most recent index of the incoming character `s[right]`. Recording `lastIndex[c]` turns multi-step left contraction into a single $O(1)$ jump `left = max(left, lastIndex[c] + 1)`, eliminating the inner `while` loop entirely.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Omitting the `max` guard fails on strings such as `s = "abba"`. At index 2 (`'b'`), `left` jumps to `2`. At index 3 (`'a'`), `lastIndex['a'] = 0` is a stale entry outside `[2, 3]`. Assigning `left = lastIndex['a'] + 1 = 1` without `max` would move `left` backward and re-admit the duplicate `'b'`s. Taking `max(left, lastIndex[c] + 1)` guarantees strict monotonicity of `left`.

</div>

### Intermediate State Progression (`s = "pwwkew"`)

| Step (`i`) | `s[i]` | Previous `lastIndex[s[i]]` | Updated `windowStart` | Active Window `[start..i]` | Length | `max` |
|------------|--------|----------------------------|-----------------------|----------------------------|--------|-------|
| 0 | `'p'` | `-1` | `max(0, 0) = 0` | `"p"` | 1 | 1 |
| 1 | `'w'` | `-1` | `max(0, 0) = 0` | `"pw"` | 2 | 2 |
| 2 | `'w'` | `1` (in window) | `max(0, 2) = 2` | `"w"` | 1 | 2 |
| 3 | `'k'` | `-1` | `max(2, 0) = 2` | `"wk"` | 2 | 2 |
| 4 | `'e'` | `-1` | `max(2, 0) = 2` | `"wke"` | 3 | 3 |
| 5 | `'w'` | `2` (in window) | `max(2, 3) = 3` | `"kew"` | 3 | 3 |

<figure>
<img src="../figures/ch15_longest_substring_without_repeating_characters_trace.svg" alt="Longest Substring Without Repeating Characters last-index jump trace"/>
</figure>

**Direct-addressed ASCII table (`IntArray(256)`):** Allocating 256 integer slots indexed by `s[i].code` provides $O(1)$ lookup without hashing overhead for any ASCII input. For lowercase English letters alone, a 26-element array indexed by `c - 'a'` suffices.

## Approach 1: Exhaustive Substring Inspection ($O(n^3)$)

Enumerating every substring and scanning each for duplicate characters establishes correctness in $O(n^3)$ time (or $O(n^2)$ with a rolling hash set), motivating the linear sliding-window optimization.

## Approach 2: Last-Index Jump Window (Optimal)

```kotlin
class LongestSubstringWithoutRepeatingCharacter {
    /**
     * @param s input string
     * @return  length of the longest substring with no repeated characters
     */
    fun lengthOfLongestSubstring(s: String): Int {
        val lastIndex = IntArray(256) { -1 }       // last position of each ASCII char
        var max = 0
        var windowStart = 0

        for (i in s.indices) {
            windowStart = maxOf(windowStart, lastIndex[s[i].code] + 1)   // jump past the repeat
            max = maxOf(max, i - windowStart + 1)
            lastIndex[s[i].code] = i               // remember for the future
        }
        return max
    }
}
```

```java
public class LongestSubstringWithoutRepeatingCharacters {
    /**
     * @param s input string
     * @return  length of the longest substring with no repeated characters
     */
    public int lengthOfLongestSubstring(String s) {
        int[] lastIndex = new int[256];
        Arrays.fill(lastIndex, -1);
        int max = 0, start = 0;

        for (int i = 0; i < s.length(); i++) {
            start = Math.max(start, lastIndex[s.charAt(i)] + 1);   // jump past the repeat
            max = Math.max(max, i - start + 1);
            lastIndex[s.charAt(i)] = i;            // remember for the future
        }

        return max;
    }
}
```

```cpp
#include <string>
#include <vector>

class LongestSubstringWithoutRepeatingCharacters {
public:
    /**
     * @param s input string
     * @return  length of the longest substring with no repeated characters
     */
    int lengthOfLongestSubstring(std::string s) {
        std::vector<int> lastIndex(256, -1);
        int max = 0, start = 0;

        for (int i = 0; i < (int)s.size(); i++) {
            start = std::max(start, lastIndex[(unsigned char)s[i]] + 1);   // jump past the repeat
            max = std::max(max, i - start + 1);
            lastIndex[(unsigned char)s[i]] = i;    // remember for the future
        }

        return max;
    }
};
```

```python
def length_of_longest_substring(s: str) -> int:
    """
    @param s: input string
    @return:  length of the longest substring with no repeated characters
    """
    last_index = {}
    start = 0
    best = 0

    for i, c in enumerate(s):
        if c in last_index:
            start = max(start, last_index[c] + 1)   # jump past the repeat
        best = max(best, i - start + 1)
        last_index[c] = i                           # remember for the future

    return best
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param s input string
    /// @return  length of the longest substring with no repeated characters
    pub fn length_of_longest_substring(s: String) -> i32 {
        let mut last_seen = HashMap::<char, usize>::new();
        let mut left: usize = 0;
        let mut best: usize = 0;

        for (right, ch) in s.chars().enumerate() {
            if let Some(previous) = last_seen.insert(ch, right) {
                left = left.max(previous + 1);
            }

            best = best.max(right - left + 1);
        }

        best as i32
    }
}
```

## Dry Run

**Input:** `s = "pwwkew"`.

```
lastIndex = all -1, start = 0, max = 0

i=0 'p': start = max(0, -1+1) = 0.  max = max(0, 0-0+1) = 1.  last['p']=0
i=1 'w': start = 0.                  max = 2.  last['w']=1
i=2 'w': last['w']=1 -> start = max(0, 2) = 2.  max = max(2, 0+1)=2.  last['w']=2
i=3 'k': start = 2.                  max = max(2, 2) = 2.  last['k']=3
i=4 'e': start = 2.                  max = max(2, 3) = 3.  last['e']=4
i=5 'w': last['w']=2 -> start = max(2, 3) = 3.  max = max(3, 3) = 3.

Output: 3 ✓   ("wke")
```

At `i = 5`, `'w'` was last seen at index 2, so `start` advances directly from 2 to 3 in a single `max` evaluation. The resulting window `[3, 5] = "wke"` contains all distinct characters and has length 3.

## Complexity

Let $n = |s|$ be the string length and $|\Sigma|$ be the size of the character alphabet ($256$ for extended ASCII).

**Time.** One linear pass with $O(1)$ work per character:

$$
T(n) = O(n)
$$

Each iteration reads `s[i]`, updates `windowStart` with one `max` comparison, updates `max`, and writes `lastIndex[s[i]]`, performing constant work with no inner loop.

**Space.** Bounded by the alphabet size $|\Sigma|$ (256 slots for ASCII):

$$
S(n) = O(|\Sigma|) \subseteq O(n)
$$

The fixed-size table `lastIndex` stores one integer per alphabet symbol rather than growing with $n$.

## Variants and Follow-Ups

- **Longest Substring With At Most K Distinct Characters:** replaces the last-index map with a frequency map and a `while` contraction loop.
- **Contains Duplicate II** ([10.2](../ch10-hash-tables/contains-duplicate-ii.md)): uses the same last-index map to answer a boolean proximity query instead of maximizing window length.
- **Minimum Window Substring** ([15.2](minimum-window-substring.md)): extends the two-pointer window to cover a target multiset of characters.
- **Correctness of the jump:** Advancing `left` to `lastIndex[c] + 1` skips no valid windows ending at `right`, because every starting index at or before `lastIndex[c]` includes both occurrences of `c` and is therefore invalid.
