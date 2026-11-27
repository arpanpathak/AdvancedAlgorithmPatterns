# 15.8 Permutation In String

> **Source:** [`src/main/kotlin/string/hashtable/PermutationsInString.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/hashtable/PermutationsInString.kt)
> **Pattern:** fixed-size anagram window · **Core page**

## The Problem

Given two lowercase English strings `s1` and `s2`, return `true` if `s2` contains any **permutation of `s1`** as a contiguous substring, and `false` otherwise. A permutation of `s1` is a rearrangement of all characters of `s1` having exact length $|s_1|$ and identical character frequencies. If $|s_1| > |s_2|$, no such substring can exist and the function returns `false`.

- Constraints: $1 \le |s_1|, |s_2| \le 10^4$; lowercase English letters (`'a'` to `'z'`).

## Examples

```
Input:  s1 = "ab", s2 = "eidbaooo"
Output: true
Explanation: Target s1 = "ab" has length 2 with frequency {a:1, b:1}. The
  contiguous substring "ba" at indices [3, 4] of s2 has the exact same frequency
  {a:1, b:1} and is a permutation of "ab", so the result is true.
```

```
Input:  s1 = "ab", s2 = "eidboaoo"
Output: false
Explanation: The length-2 contiguous substrings of s2 are "ei", "id", "db", "bo",
  "oa", "ao", and "oo". Because 'a' and 'b' are separated by 'o', none of these
  windows matches {a:1, b:1}, so the result is false.
```

<figure>
<img src="../figures/ch15_permutation_in_string.svg" alt="Permutation In String diagram"/>
</figure>

## Intuition: Fixed-Size Frequency Comparison

Trace `s1 = "ab"` and `s2 = "eidbaooo"` concretely. Any permutation of `s1` has length `2` and frequency counts `{a: 1, b: 1}`. Sliding a 2-character frame across `s2` starts with `"ei"` (`{e: 1, i: 1}`), then adds `'d'` and drops `'e'` to form `"id"`, adds `'b'` and drops `'i'` to form `"db"`, and adds `'a'` and drops `'d'` to form `"ba"` (`{a: 1, b: 1}`), which matches `s1` immediately and returns `true`.

### Why the Baseline Fails

Let $m = |s_1|$ be the pattern length and $n = |s_2|$ be the text length. Generating all permutations of `s1` and searching `s2` requires $O(m! \cdot n)$ time. Even sorting each length-$m$ substring of `s2` independently costs $O(n \cdot m \log m)$ time because adjacent windows share $m - 1$ characters whose frequencies are needlessly recomputed from scratch.

### The Structural Invariant

As established in [9.1](../ch09-strings/valid-anagram.md), two strings are permutations (anagrams) of one another if and only if they have identical character frequency vectors. Because every permutation of `s1` has length exactly $m = |s_1|$, the problem reduces to testing **whether any fixed-length window of width $m$ in `s2` matches the 26-element frequency vector of `s1`**. In the algorithm, each loop step increments `windowFreq[s2[i]]`, decrements `windowFreq[s2[i - m]]` once `i >= m`, and compares the two 26-slot arrays directly. This adapts the fixed-size window from [15.4](maximum-average-subarray.md), replacing the running sum with a 26-slot frequency array:

```
targetFreq = count(s1); windowFreq = zeros(26)
for i in s2.indices:
    windowFreq[s2[i]]++
    if i >= s1.length: windowFreq[s2[i - s1.length]]--     # leave the window
    if targetFreq == windowFreq: return true
return false
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Order is irrelevant inside a permutation; only character multiplicities matter. Updating a 26-element frequency vector with one increment (`s2[i]`) and one decrement (`s2[i - m]`) per step keeps the window histogram exact in $O(1)$ time, and comparing two 26-element arrays takes constant $O(26)$ time per position, yielding $O(n + m)$ total time.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Eviction begins at `i >= s1.length` (0-indexed), not `i >= s1.length - 1`. At `i = m - 1`, the window has reached exactly `m` characters for the first time and nothing should be evicted yet. At `i = m`, adding `s2[m]` temporarily brings the count to `m + 1`, so decrementing `s2[i - m]` restores the window to `[1..m]` before the equality comparison.

</div>

### Intermediate State Progression (`s1 = "ab"`, `s2 = "eidbaooo"`)

`targetFreq = {a:1, b:1}`, $m = 2$.

| `i` | Entering `s2[i]` | Evicted (`i >= 2`) | Active Window | `windowFreq` (non-zero) | Matches `targetFreq`? |
|-----|------------------|--------------------|---------------|-------------------------|-----------------------|
| 0 | `'e'` | none | `"e"` | `{e:1}` | no |
| 1 | `'i'` | none | `"ei"` | `{e:1, i:1}` | no |
| 2 | `'d'` | `s2[0] = 'e'` | `"id"` | `{d:1, i:1}` | no |
| 3 | `'b'` | `s2[1] = 'i'` | `"db"` | `{b:1, d:1}` | no |
| 4 | `'a'` | `s2[2] = 'd'` | `"ba"` | `{a:1, b:1}` | yes -> return `true` |

**Alphabet-size scaling:** Comparing two fixed arrays of length 26 takes $O(26)$ time per position, yielding $O(26n) = O(n)$ total time. For larger alphabets (such as Unicode), maintaining a `matches` counter as in [15.2](minimum-window-substring.md) reduces each comparison to $O(1)$.

## Approach 1: Generating All Permutations ($O(|s_1|! \cdot |s_2|)$)

Enumerating every permutation of `s1` and searching `s2` grows factorially with $|s_1|$ and is intractable beyond tiny inputs.

## Approach 2: Fixed-Size Frequency Window (Optimal)

```kotlin
class PermutationsInString {
    /**
     * @param s1 the pattern (letters to match)
     * @param s2 the string to search
     * @return   true iff s2 has a window that is a permutation of s1
     */
    fun checkInclusion(s1: String, s2: String): Boolean {
        val targetFreq = IntArray(26)
        val windowFreq = IntArray(26)

        for (c in s1) targetFreq[c - 'a']++

        for (i in s2.indices) {
            windowFreq[s2[i] - 'a']++
            if (i >= s1.length) {
                windowFreq[s2[i - s1.length] - 'a']--   // leave the window
            }
            if (targetFreq.contentEquals(windowFreq))   // anagram window found
                return true
        }
        return false
    }
}
```

```java
public class PermutationInString {
    /**
     * @param s1 the pattern (letters to match)
     * @param s2 the string to search
     * @return   true iff s2 has a window that is a permutation of s1
     */
    public boolean checkInclusion(String s1, String s2) {
        int[] target = new int[26];
        int[] window = new int[26];

        for (char c : s1.toCharArray()) target[c - 'a']++;

        for (int i = 0; i < s2.length(); i++) {
            window[s2.charAt(i) - 'a']++;
            if (i >= s1.length()) {
                window[s2.charAt(i - s1.length()) - 'a']--;   // leave the window
            }
            if (Arrays.equals(target, window)) return true;   // anagram window found
        }

        return false;
    }
}
```

```cpp
#include <array>
#include <string>

class PermutationInString {
public:
    /**
     * @param s1 the pattern (letters to match)
     * @param s2 the string to search
     * @return   true iff s2 has a window that is a permutation of s1
     */
    bool checkInclusion(std::string s1, std::string s2) {
        std::array<int, 26> target{}; 
        std::array<int, 26> window{};

        for (char c : s1) target[c - 'a']++;

        for (int i = 0; i < (int)s2.size(); i++) {
            window[s2[i] - 'a']++;
            if (i >= (int)s1.size()) {
                window[s2[i - s1.size()] - 'a']--;   // leave the window
            }
            if (target == window) return true;       // anagram window found
        }

        return false;
    }
};
```

```python
def check_inclusion(s1: str, s2: str) -> bool:
    """
    @param s1: the pattern (letters to match)
    @param s2: the string to search
    @return:   true iff s2 has a window that is a permutation of s1
    """
    target = [0] * 26
    window = [0] * 26

    for c in s1:
        target[ord(c) - ord("a")] += 1

    for i, c in enumerate(s2):
        window[ord(c) - ord("a")] += 1
        if i >= len(s1):
            window[ord(s2[i - len(s1)]) - ord("a")] -= 1    # leave the window
        if window == target:                                # anagram window found
            return True

    return False
```

```rust
impl Solution {
    /// @param s1 the pattern (letters to match)
    /// @param s2 the string to search
    /// @return   true iff s2 has a window that is a permutation of s1
    pub fn check_inclusion(s1: String, s2: String) -> bool {
        let (b1, b2) = (s1.as_bytes(), s2.as_bytes());
        if b2.len() < b1.len() {
            return false;
        }

        let (mut target, mut window) = ([0i32; 26], [0i32; 26]);

        for &b in b1 {
            target[(b - b'a') as usize] += 1;
        }

        for (i, &b) in b2.iter().enumerate() {
            window[(b - b'a') as usize] += 1;
            if i >= b1.len() {
                window[(b2[i - b1.len()] - b'a') as usize] -= 1;
            }
            if window == target {
                return true;
            }
        }

        false
    }
}
```

## Dry Run

**Input:** `s1 = "ab"`, `s2 = "eidbaooo"`.

```
target = [a:1, b:1]

i=0 'e': window[e]=1.  i < 2 -> no remove.  window != target.
i=1 'i': window=[e,i].  no remove.  != target.
i=2 'd': window=[e,i,d].  i >= 2 -> remove s2[0]='e' -> window=[i,d].  != target.
i=3 'b': window=[i,d,b].  remove s2[1]='i' -> [d,b].  != target.
i=4 'a': window=[d,b,a].  remove s2[2]='d' -> [b,a].  == target ✓  (window "ba" at index 3)

Output: true ✓
```

Once `i >= 2`, every entering character is paired with the eviction of `s2[i - 2]`, keeping `window` synchronized with the active length-2 substring. At `i = 4`, the window `"ba"` matches `target` and the algorithm returns `true`.

## Complexity

Let $m = |s_1|$ be the pattern length and $n = |s_2|$ be the text length.

**Time.** One pass over `s1` and `s2`, performing an $O(26)$ comparison at each position in `s2`:

$$
T(n, m) = O(m + 26n) = O(n + m)
$$

Building `targetFreq` takes $m$ increments, and each of the $n$ characters in `s2` triggers one increment, at most one decrement, and one 26-slot equality check.

**Space.** Two fixed 26-element arrays:

$$
S = O(26) = O(1)
$$

Both `targetFreq` and `windowFreq` occupy fixed space independent of $n$ and $m$.

## Variants and Follow-Ups

- **Find All Anagrams In A String** ([15.11](find-all-anagrams.md)): collects all matching start indices instead of returning on the first match.
- **Minimum Window Substring** ([15.2](minimum-window-substring.md)): generalizes from exact fixed-size equality to variable-size coverage using a `formed` counter.
- **Valid Anagram** ([9.1](../ch09-strings/valid-anagram.md)): the static single-window frequency equality check.
- **Optimization note:** Because no substrings are materialized and each slide performs one increment and one decrement, the runtime is linear in $|s_2|$. Tracking the count of matching character slots eliminates the 26-element comparison on each step.
