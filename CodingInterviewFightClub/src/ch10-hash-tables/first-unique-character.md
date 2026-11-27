# 10.5 First Unique Character

> **Source:** [`src/main/kotlin/hashtable/FirstUniqueCharacter.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/hashtable/FirstUniqueCharacter.kt)
> **Pattern:** frequency map · **Core page**

## The Problem

Given a string `s`, return the zero-based index of the first non-repeating character in `s`. If every character in `s` appears more than once, return `-1`.

- Constraints: $1 \le n \le 10^5$; `s` consists exclusively of lowercase English letters.

## Examples

```
Example 1
Input:  s = "leetcode"
Output: 0
Explanation:
  Character frequencies are {l: 1, e: 3, t: 1, c: 1, o: 1, d: 1}.
  Scanning from index 0, s[0] = 'l' has frequency 1, so index 0 is returned.

Example 2
Input:  s = "loveleetcode"
Output: 2
Explanation:
  Character frequencies are {l: 2, o: 2, v: 1, e: 4, t: 1, c: 1, d: 1}.
  Indices 0 ('l') and 1 ('o') both repeat later; index 2 ('v') has count 1,
  so index 2 is the earliest non-repeating character.

Example 3
Input:  s = "aabb"
Output: -1
Explanation:
  Character frequencies are {a: 2, b: 2}.
  No character has count 1, so -1 is returned.
```

<figure>
<img src="../figures/ch10_first_unique_character.svg" alt="First Unique Character diagram"/>
</figure>

## Intuition: Separating Global Frequency From Positional Order

Consider `s = "loveleetcode"`. Reading index `0` (`'l'`) alone cannot certify that `'l'` is unique because a second `'l'` appears later at index `4`. Counting all occurrences first produces `{l: 2, o: 2, v: 1, e: 4, t: 1, c: 1, d: 1}`; a second left-to-right scan over `s` then skips `'l'` (count `2`) and `'o'` (count `2`) before stopping immediately at index `2` (`'v'`, count `1`).

Let $n$ denote the string length and $|\Sigma|$ denote the alphabet size ($26$ for lowercase English letters). A direct nested-loop baseline checks each index $i \in [0, n)$ against every other index $j \neq i$ to determine whether `s[i]` repeats, incurring $\Theta(n^2)$ worst-case time (up to $10^{10}$ character comparisons for $n = 10^5$) when duplicates occur near the end of the string. Conversely, a single-pass scan without deferred state cannot commit to an answer early because uniqueness is non-monotonic: a character that appears unique over the prefix `s[0..i]` can be invalidated by a matching character at index $n - 1$.

Identifying the first non-repeating character separates into two exact quantities: each character $c$'s global occurrence count $f(c) = |\{i \in [0, n) : s[i] = c\}|$ across the entire string, and the earliest index $\min\{i \in [0, n) : f(s[i]) = 1\}$ whose character has count $1$. In the algorithm, decomposing the work into two linear passes computes each quantity directly:

1. **Pass 1 (frequency tally):** traverse `s` once to populate `count[c] = f(c)` for every character $c$.
2. **Pass 2 (positional scan):** traverse `s` a second time from index `0` to `n - 1` and return the first index `i` with `count[s[i]] == 1`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Uniqueness is a global invariant over the entire string, whereas being first is a positional invariant over indices $0 \dots n - 1$. Computing the finalized frequency table $f$ in Pass 1 and scanning `s` in index order for the first position with $f(s[i]) = 1$ in Pass 2 solves both requirements in $O(n)$ time and $O(|\Sigma|) = O(1)$ auxiliary space.

</div>

<div class="callout warn">
<span class="label">Map iteration order trap</span>

Scanning the entries of an unordered hash map (`HashMap` in Java, `std::unordered_map` in C++, `HashMap` in Rust) instead of iterating over `s` in Pass 2 breaks positional ordering: an unordered map may visit a later unique character before the earliest one. Pass 2 must iterate over the string indices $0 \dots n - 1$ (or scan the 26 alphabet slots storing each character's earliest index).

</div>

Iterating over the string itself during Pass 2 rather than over the map entries preserves positional order and guarantees that the *first* unique character is selected rather than an arbitrary unique character. When the alphabet is restricted to 26 lowercase English letters, a fixed-size integer array `IntArray(26)` (as in [9.1](../ch09-strings/valid-anagram.md)) provides $O(1)$ space with zero hashing overhead; the Kotlin implementation uses `groupingBy { it }.eachCount()`, which expresses the same frequency map idiomatically and generalizes to arbitrary Unicode alphabets.

Two passes are fundamentally necessary for an offline string scan because uniqueness is a global property that cannot be certified until the end of the string is reached. A character that appears unique at index $0$ may be invalidated by a duplicate near the end of the input (for example, `'a'` in `"aab"` appears unique at index $0$ until index $1$ is read). Separating global counting from positional selection reflects this data dependency directly.

The table below traces both passes on `s = "loveleetcode"`:

| Pass | Step | Character | Final frequency `count[ch]` | Decision |
|---|---|---|---|---|
| 1 (Tally) | `i = 0..11` | All characters | `{l:2, o:2, v:1, e:4, t:1, c:1, d:1}` | Global counts finalized |
| 2 (Scan) | `i = 0` | `'l'` | `2` | Repeated; advance |
| 2 (Scan) | `i = 1` | `'o'` | `2` | Repeated; advance |
| 2 (Scan) | `i = 2` | `'v'` | `1` | Unique; return `2` |

## Approach 1: Single-Pass Queue with Duplication Map

An online variant maintains a queue of candidate unique characters paired with a `Map<Char, Boolean>` marking characters that have already repeated, lazily evicting duplicated entries from the front of the queue. While this runs in $O(n)$ time and supports streaming inputs, it introduces additional state-management complexity without improving asymptotic efficiency on static strings.

## Approach 2: Two-Pass Frequency Map (Optimal)

```kotlin
class FirstUniqueCharacter {
    /**
     * @param s input string
     * @return  index of the first character that appears exactly once, -1 if none
     */
    fun firstUniqChar(s: String): Int {
        val count = s.groupingBy { it }.eachCount()    // frequency map
        return s.indexOfFirst { count[it] == 1 }       // first index with count 1
    }
}
```

```java
import java.util.*;

public class FirstUniqueCharacter {
    /**
     * @param s input string
     * @return  index of the first character that appears exactly once, -1 if none
     */
    public int firstUniqChar(String s) {
        int[] count = new int[26];                     // lowercase alphabet

        for (char c : s.toCharArray()) count[c - 'a']++;

        for (int i = 0; i < s.length(); i++) {
            if (count[s.charAt(i) - 'a'] == 1) return i;   // first index with count 1
        }

        return -1;
    }
}
```

```cpp
#include <string>
#include <vector>

class FirstUniqueCharacter {
public:
    /**
     * @param s input string
     * @return  index of the first character that appears exactly once, -1 if none
     */
    int firstUniqChar(std::string s) {
        int count[26] = {0};                           // lowercase alphabet

        for (char c : s) count[c - 'a']++;

        for (int i = 0; i < (int)s.size(); i++) {
            if (count[s[i] - 'a'] == 1) return i;      // first index with count 1
        }

        return -1;
    }
};
```

```python
def first_uniq_char(s: str) -> int:
    """
    @param s: input string
    @return:  index of the first character that appears exactly once, -1 if none
    """
    from collections import Counter

    count = Counter(s)                       # frequency map

    for i, c in enumerate(s):
        if count[c] == 1:                    # first index with count 1
            return i

    return -1
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param s input string
    /// @return  index of the first character that appears exactly once, -1 if none
    pub fn first_uniq_char(s: String) -> i32 {
        let mut count: HashMap<char, i32> = HashMap::new();

        for c in s.chars() {
            *count.entry(c).or_insert(0) += 1;      // frequency map
        }

        for (i, c) in s.chars().enumerate() {
            if count[&c] == 1 {                     // first index with count 1
                return i as i32;
            }
        }
        -1
    }
}
```

## Dry Run

**Input:** `s = "loveleetcode"`.

```
Pass 1 — counts:
  l:2, o:2, v:1, e:4, t:1, c:1, d:1

Pass 2 — first index with count == 1:
  i=0 'l' count 2 -> no
  i=1 'o' count 2 -> no
  i=2 'v' count 1 -> return 2 ✓
```

The trace demonstrates why global counting must precede positional selection: `'l'` at index `0` and `'o'` at index `1` initially appear unique during Pass 1, yet their final counts reach `2` once the later occurrences in `"leetcode"` are processed. Only after Pass 1 completes can Pass 2 reliably skip indices `0` and `1` and identify `'v'` at index `2` as the earliest character with count `1`.

## Complexity

**Time.** The algorithm executes two linear passes over the string, performing $O(1)$ expected work per character:

$$
T(n) = O(n)
$$

**Space.** The frequency table stores at most one entry per distinct symbol in the alphabet $\Sigma$ (for lowercase English letters, $|\Sigma| = 26$, which is $O(1)$):

$$
S(n) = O(|\Sigma|) \subseteq O(n)
$$

## Variants and Follow-Ups

**First Unique Character in a Stream** adapts this problem to an online setting where queries arrive after each character, requiring a queue of candidate unique characters paired with a frequency or duplication table (or a linked hash set). **Unique Number of Occurrences** ([`src/main/kotlin/array/hashtable/UniqueNumberOfOccurences.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/UniqueNumberOfOccurences.kt)) performs the same frequency-counting pass and then inserts the resulting counts into a set to test whether all multiplicities are distinct. **Group Anagrams** ([9.2](../ch09-strings/group-anagrams.md)) elevates the frequency vector itself into a composite hash key for partitioning strings.

**Two passes versus one (interview follow-up).** An interviewer may ask why two passes are preferred over a single pass. Uniqueness is a global property that depends on the entire string, whereas being first is a positional property determined by index order. The first pass computes global counts, and the second pass resolves positional precedence against those finalized counts. A single-pass alternative must maintain both a frequency map and an auxiliary ordered structure (such as a deque or linked list) simultaneously, increasing implementation complexity without improving the $O(n)$ time bound. Note also that an alternative second pass over the 26 alphabet entries (storing each character's first index or a sentinel for duplicates) reduces the second pass to $O(|\Sigma|)$ when the string is very long.
