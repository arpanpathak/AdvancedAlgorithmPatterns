# 15.2 Minimum Window Substring

> **Source:** [`src/main/kotlin/sliding_window/MinimumWindowSubstring.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sliding_window/MinimumWindowSubstring.kt)
> **Pattern:** two maps + formed-count · **Core page**

## The Problem

Given two strings `s` and `t`, return the **minimum-length contiguous substring** of `s` that contains every character of `t` with at least the same multiplicities, or `""` if no such substring exists. Character matching is case-sensitive (`'A'` and `'a'` are distinct), duplicate characters in `t` must appear at least as many times in the window, and test inputs guarantee a unique minimum-length window whenever one exists.

- Constraints: $1 \le |s|, |t| \le 10^5$; uppercase and lowercase English letters.

## Examples

```
Input:  s = "ADOBECODEBANC", t = "ABC"
Output: "BANC"
Explanation: Required counts are {A:1, B:1, C:1}. Valid covering windows include
  "ADOBEC" (indices [0, 5], length 6), "CODEBA" ([5, 10], length 6), and "BANC"
  ([9, 12], length 4). No length-3 substring covers A, B, and C, so "BANC" is optimal.
```

```
Input:  s = "a", t = "a"
Output: "a"
Explanation: The entire string "a" (length 1) satisfies {a:1}.
```

```
Input:  s = "a", t = "aa"
Output: ""
Explanation: Target t requires two 'a' characters ({a:2}), whereas s contains
  only one 'a'. No valid window exists, so the output is "".
```

<figure>
<img src="../figures/ch15_minimum_window_substring.svg" alt="Minimum Window Substring diagram"/>
</figure>

## Intuition: Maintaining Coverage in $O(1)$ with a `formed` Counter

Trace `s = "ADOBECODEBANC"` and `t = "ABC"` concretely. Expanding `right` from index `0` first covers all three required letters at index `5`, producing `"ADOBEC"` (length `6`). Advancing `left` drops `'A'`, immediately breaking coverage, so `right` must expand again until a new `'A'` arrives at index `10` (`"DOBECODEBA"`). Trimming unneeded characters (`'D'`, `'O'`, an extra `'B'`, `'E'`) shrinks the window until dropping `'C'` breaks coverage at `left = 6`. Expanding to the final `'C'` at index `12` (`"ODEBANC"`) and trimming `'O'`, `'D'`, `'E'` exposes `"BANC"` (length `4`), the shortest valid window, before dropping `'B'` breaks coverage once more.

### Why the Baseline Fails

Let $n = |s|$ be the source string length, $m = |t|$ be the target string length, and $|\Sigma|$ be the alphabet size. Testing every candidate starting index `left` and scanning `right` forward until all characters of `t` are covered requires $O(n^2)$ work in the worst case, because the inner scan discards all frequency counts accumulated for the previous `left`. Even with a two-pointer window, comparing `windowMap` against `targetMap` from scratch on every pointer movement costs $O(|\Sigma|)$ per step.

### The Structural Invariant

A window `[left, right]` is valid if and only if every character `c` in `t` satisfies `windowMap[c] >= targetMap[c]`. Two frequency maps represent this requirement:

- `targetMap[c]`: the required multiplicity of character `c` in `t`;
- `windowMap[c]`: the current multiplicity of character `c` inside `[left, right]`.

Each distinct character `c` in `targetMap` contributes one boolean satisfaction predicate `windowMap[c] >= targetMap[c]`. That predicate transitions from false to true only when `windowMap[c]` increments to *exact equality* with `targetMap[c]`, and from true to false only when `windowMap[c]` decrements away from *exact equality*. Maintaining a scalar counter **`formed`** of satisfied distinct characters reduces every coverage test to a single integer comparison `formed == targetMap.size` in $O(1)$ time. In the algorithm, expanding `right` increments `formed` only on exact upward threshold crossings, and the inner contraction loop advances `left` until an essential character crosses downward and decrements `formed`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Coverage is monotone under expansion: once `[left, right]` covers `t`, no longer window starting at `left` can improve the minimum length. Expanding `right` until `formed == targetMap.size` and then contracting `left` while validity holds guarantees that every locally minimal valid window is examined while each index is visited at most twice.

</div>

**Expand-then-contract structure:**

```
for right in s.indices:
    add s[right] to windowMap; update formed
    while formed == targetMap.size:              # window is valid: try to shrink
        record the window if it is the shortest so far
        remove s[left] from windowMap; update formed (may drop below); left++
```

<div class="callout warn">
<span class="label">Watch out</span>

Characters in `t` may have multiplicity greater than 1 (for example, `t = "aa"`). Counting total matched characters instead of distinct satisfied characters causes excess occurrences of one character to mask a missing occurrence of another. Furthermore, `formed` must be decremented *before* reducing `windowMap[leftChar]` (or tested against `targetMap[leftChar] - 1` afterward), and in Java boxed `Integer` values must be compared with `.equals()` rather than `==` to avoid reference-equality failures above 127.

</div>

### Intermediate State Progression (`s = "ADOBECODEBANC"`, `t = "ABC"`)

| Event | Window `[left..right]` | `windowMap` (for `{A, B, C}`) | `formed` / 3 | Action | Best |
|-------|------------------------|-------------------------------|--------------|--------|------|
| Expand to `r = 5` (`'C'`) | `[0..5]` `"ADOBEC"` | `{A:1, B:1, C:1}` | 3 / 3 | Record len 6; evict `'A'` (`left = 1`) | `"ADOBEC"` (6) |
| Expand to `r = 10` (`'A'`) | `[1..10]` `"DOBECODEBA"` | `{A:1, B:2, C:1}` | 3 / 3 | Len 10 (skip); contract `'D'`, `'O'`, `'B'` (`B:2->1`), `'E'`, `'C'` (`left = 6`) | `"ADOBEC"` (6) |
| Expand to `r = 12` (`'C'`) | `[6..12]` `"ODEBANC"` | `{A:1, B:1, C:1}` | 3 / 3 | Contract `'O'`, `'D'`, `'E'` to `left = 9` | `"ADOBEC"` (6) |
| Mid-contraction at `l = 9` | `[9..12]` `"BANC"` | `{A:1, B:1, C:1}` | 3 / 3 | Record len 4; evict `'B'` (`left = 10`, `formed = 2`) | `"BANC"` (4) |

<figure>
<img src="../figures/ch15_minimum_window_substring_trace.svg" alt="Minimum Window Substring expand-contract state trace"/>
</figure>

## Approach 1: Exhaustive Start-to-End Scanning ($O(n^2)$)

For every starting index `left`, advancing `right` until all characters of `t` are covered requires $O(n^2)$ operations in the worst case.

## Approach 2: Shrink-Until-Valid Window with `formed` Counter (Optimal)

```kotlin
fun minWindow(s: String, t: String): String {
    if (s.length < t.length) return ""

    val targetMap = t.groupingBy { it }.eachCount()
    val windowMap = mutableMapOf<Char, Int>()

    var left = 0
    var formed = 0
    var minLen = Int.MAX_VALUE
    var bestRange = 0..-1                    // empty range until a window is found

    for (right in s.indices) {
        val char = s[right]
        windowMap[char] = windowMap.getOrDefault(char, 0) + 1

        // Only increment 'formed' when frequency exactly matches target
        if (windowMap[char] == targetMap[char]) {
            formed++
        }

        // Shrink from left: expand until valid, then shrink until invalid
        while (formed == targetMap.size) {
            if (right - left + 1 < minLen) {
                minLen = right - left + 1
                bestRange = left..right
            }

            val leftChar = s[left]
            // If the char we are removing was essential, decrement formed
            if (windowMap[leftChar] == targetMap[leftChar]) {
                formed--
            }
            windowMap[leftChar] = windowMap[leftChar]!! - 1
            left++
        }
    }
    return s.substring(bestRange)
}
```

```java
import java.util.*;

public class MinimumWindowSubstring {
    /**
     * @param s source string
     * @param t target characters
     * @return  minimum window of s containing all of t
     */
    public String minWindow(String s, String t) {
        Map<Character, Integer> target = new HashMap<>();

        for (char c : t.toCharArray()) target.merge(c, 1, Integer::sum);

        Map<Character, Integer> window = new HashMap<>();
        int left = 0, formed = 0, minLen = Integer.MAX_VALUE, bestL = -1, bestR = -1;

        for (int right = 0; right < s.length(); right++) {
            char c = s.charAt(right);
            window.merge(c, 1, Integer::sum);
            if (window.get(c).equals(target.get(c))) formed++;   // crossed the target

            while (formed == target.size()) {
                if (right - left + 1 < minLen) {
                    minLen = right - left + 1;
                    bestL = left; bestR = right;
                }
                char out = s.charAt(left);
                if (window.get(out).equals(target.get(out))) formed--;   // fell below
                window.merge(out, -1, Integer::sum);
                left++;
            }
        }

        return bestL == -1 ? "" : s.substring(bestL, bestR + 1);
    }
}
```

```cpp
#include <string>
#include <unordered_map>

class MinimumWindowSubstring {
public:
    /**
     * @param s source string
     * @param t target characters
     * @return  minimum window of s containing all of t
     */
    std::string minWindow(std::string s, std::string t) {
        std::unordered_map<char, int> target;

        for (char c : t) target[c]++;

        std::unordered_map<char, int> window;
        int left = 0, formed = 0, minLen = INT_MAX, bestL = -1, bestR = -1;

        for (int right = 0; right < (int)s.size(); right++) {
            char c = s[right];
            window[c]++;
            if (window[c] == target[c]) formed++;       // crossed the target

            while (formed == (int)target.size()) {
                if (right - left + 1 < minLen) {
                    minLen = right - left + 1;
                    bestL = left; bestR = right;
                }
                char out = s[left];
                if (window[out] == target[out]) formed--;   // fell below
                window[out]--;
                left++;
            }
        }

        return bestL == -1 ? "" : s.substr(bestL, minLen);
    }
};
```

```python
def min_window(s: str, t: str) -> str:
    """
    @param s: source string
    @param t: target characters
    @return:  minimum window of s containing all of t
    """
    from collections import Counter

    target = Counter(t)
    window = Counter()
    left = 0
    formed = 0
    best = (0, float("inf"))

    for right, c in enumerate(s):
        window[c] += 1
        if window[c] == target[c]:           # crossed the target
            formed += 1

        while formed == len(target):         # window is valid: try to shrink
            if right - left < best[1] - best[0]:
                best = (left, right)
            out = s[left]
            if window[out] == target[out]:   # fell below
                formed -= 1
            window[out] -= 1
            left += 1

    l, r = best
    return "" if r == float("inf") else s[l:r + 1]
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param s source string
    /// @param t target characters
    /// @return  minimum window of s containing all of t
    pub fn min_window(s: String, t: String) -> String {
        let (sb, tb) = (s.as_bytes(), t.as_bytes());
        if sb.len() < tb.len() {
            return String::new();
        }

        let mut target: HashMap<u8, i32> = HashMap::new();

        for &b in tb {
            *target.entry(b).or_insert(0) += 1;
        }

        let mut window: HashMap<u8, i32> = HashMap::new();
        let (mut left, mut formed) = (0usize, 0usize);
        let mut best: Option<(usize, usize)> = None;

        for (right, &c) in sb.iter().enumerate() {
            let entry = window.entry(c).or_insert(0);
            *entry += 1;
            if target.get(&c).is_some_and(|&req| *entry == req) {
                formed += 1;
            }

            while formed == target.len() {
                if best.map_or(true, |(l, r)| right - left < r - l) {
                    best = Some((left, right));
                }
                let out = sb[left];
                if let Some(count) = window.get_mut(&out) {
                    if target.get(&out).is_some_and(|&req| *count == req) {
                        formed -= 1;
                    }
                    *count -= 1;
                }
                left += 1;
            }
        }

        best.map_or_else(String::new, |(l, r)| s[l..=r].to_string())
    }
}
```

## Dry Run

**Input:** `s = "ADOBECODEBANC"`, `t = "ABC"`.

```
target = {A:1, B:1, C:1}; formed counts distinct chars at their targets.

right 5 'C': window has A,B,C each >= target -> formed=3 -> VALID [0,5]="ADOBEC" (len 6)
  record best=(0,5).  shrink: remove s[0]='A' -> window{A}=0 < target -> formed=2.  left=1.
right 9 'B': window{B}=2 (no crossing; still >= target).  right 10 'A': window{A}=1 -> formed=3.
  VALID [1,10] len 10 (longer, skip).  shrink:
    remove 'D'(1->2), 'O'(2->3): no formed change (not in target).
    remove s[3]='B': window{B}=1 (still == target) -> no formed change.  left=4.
    remove 'E'(4->5): no change.  remove s[5]='C': window{C}=0 < target -> formed=2.  left=6.
right 12 'C': window{C}=1 -> formed=3 -> VALID [6,12] len 7 (skip, longer).  shrink:
    remove 'O'(6->7), 'D'(7->8), 'E'(8->9): no formed change.
    record [9,12]="BANC" (len 4) -> 4 < 6 -> best=(9,12).
    remove s[9]='B': window{B}=0 < target -> formed=2.  left=10.  stop.

best = (9,12) -> "BANC" ✓
```

Because the `while` loop updates `best` on every valid contraction step, it captures `"BANC"` mid-contraction before evicting `s[9] = 'B'` invalidates the window.

## Complexity

Let $n = |s|$, $m = |t|$, and $|\Sigma|$ be the number of distinct characters in the alphabet.

**Time.** Building `targetMap` takes $O(m)$ time, and each character in `s` enters and exits the window at most once with $O(1)$ expected hash-map operations per step:

$$
T(n, m) = O(n + m)
$$

Because neither `right` nor `left` ever moves backward, the outer loop and inner `while` loop together execute at most $2n$ pointer advances.

**Space.** Two frequency maps storing at most $|\Sigma|$ distinct characters:

$$
S(n, m) = O(|\Sigma|) \subseteq O(n + m)
$$

Both `targetMap` and `windowMap` hold at most one entry per distinct character present in `t` and `s`.

## Variants and Follow-Ups

- **Longest Repeating Character Replacement** ([15.3](longest-repeating-character-replacement.md)): uses a variable-size window with a frequency-budget predicate.
- **Permutation In String** ([15.8](permutation-in-string.md)) and **Find All Anagrams** ([15.11](find-all-anagrams.md)): fixed-size variants testing exact frequency equality over length-$|t|$ windows.
- **Longest Substring Without Repeating Characters** ([15.1](longest-substring-without-repeating-characters.md)): replaces the inner contraction loop with a direct last-index jump.
- **Why threshold crossings suffice:** Each target character `c` contributes a boolean predicate `windowMap[c] >= targetMap[c]`. That predicate flips from false to true only when `windowMap[c]` increments to `targetMap[c]`, and from true to false only when it decrements from `targetMap[c]`. Counting these threshold crossings keeps validity maintenance $O(1)$ per step.
