# Minimum Deletions to Make Character Frequencies Unique

> **Source:** [`src/main/kotlin/string/MinimumDeletionToMakeCharacterFrequenciesUnique.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/MinimumDeletionToMakeCharacterFrequenciesUnique.kt)
> **Pattern:** frequency counting with greedy hash set · **Core page**

## The Problem

A string `s` is called **good** if no two distinct characters in `s` share the same positive frequency. Given a string `s` of lowercase English letters, return the **minimum number of character deletions** required to make `s` good. A character deleted down to frequency `0` is no longer present in `s` and therefore does not conflict with any other character.

- Constraints: $1 \le |s| \le 10^5$; `s` consists of lowercase English letters (`'a'` through `'z'`).

## Examples

```
Input:  s = "aab"
Output: 0
Explanation: Frequencies are {'a': 2, 'b': 1}, already distinct.
```

```
Input:  s = "aaabbbcc"
Output: 2
Explanation: Frequencies are {'a': 3, 'b': 3, 'c': 2}.
             Delete two 'b's (or one 'b' and one 'c') to obtain {3, 1, 2} or {3, 2, 1}.
```

```
Input:  s = "ceabaacb"
Output: 2
Explanation: Frequencies are {'a': 3, 'b': 2, 'c': 2, 'e': 1}.
             Decrement 'c' from 2 to 0 (2 deletions) to obtain {3, 2, 0, 1}.
```

<figure>
<img src="../figures/ch09_minimum_deletions_to_make_character_frequencies_unique.svg" alt="Minimum Deletions to Make Character Frequencies Unique diagram"/>
</figure>

## Intuition: Greedy Slot Claiming on the 26-Letter Histogram

Trace `s = "ceabaacb"`. Counting letters produces the 26-element histogram with non-zero entries `a: 3`, `b: 2`, `c: 2`, `e: 1`. Maintain a set `seen` of already claimed positive frequencies. Processing `'a'` claims `3` (`seen = {3}`). Processing `'b'` claims `2` (`seen = {3, 2}`). Processing `'c'` starts at `2`, which is already in `seen`; decrementing gives `1` (`deletions = 1`), which is free, so `'c'` claims `1` (`seen = {3, 2, 1}`). Finally, `'e'` starts at `1`, collides with `seen`, and decrements to `0` (`deletions = 2`). Because `0` means the character is completely removed, no collision exists at `0` and the loop terminates with `deletions = 2`.

### Why the Baseline Fails

Let $n = |s|$ be the string length and $\Sigma = 26$ be the alphabet size. Searching over subsets of characters to delete or running dynamic programming over possible target frequency sets explores an exponential state space even though character identities are interchangeable once frequencies are counted.

### The Structural Invariant

Let $f_0, f_1, \dots, f_{\Sigma - 1}$ be the character frequencies of `s`, and let $S$ be the set of positive frequencies assigned so far. Only deletions (never insertions) are permitted, so each character $c$ with original frequency $f_c$ must map to a final frequency $f'_c \in [0, f_c]$ such that all positive $f'_c$ are pairwise distinct, minimizing $\sum_c (f_c - f'_c)$.

**Exchange argument (order independence):** Suppose two characters $x$ and $y$ have frequencies $f_x$ and $f_y$, and a greedy pass processes them in arbitrary order, assigning each the largest available integer $f' \le f$ not already in $S$ (or `0` if none exists). If two characters collide at frequency $v$, one of them must drop to a strictly smaller unclaimed slot $u < v$. Regardless of whether $x$ keeps $v$ and $y$ drops to $u$, or $y$ keeps $v$ and $x$ drops to $u$, the combined deletion cost $(v - v) + (v - u) = v - u$ is identical, and the resulting set of occupied slots $S \cup \{u, v\}$ is identical. By induction over the $\Sigma$ alphabet slots, assigning every frequency to the highest unclaimed slot $\le f_c$ achieves the global minimum deletion count regardless of iteration order.

<div class="callout keyidea">
<span class="label">Key idea</span>

Because every collision only forces *some* character down to the next open slot below it, the identity of the decremented character does not change the total deletion cost. Iterating over the 26 counts in any order and decrementing until `seen.add(currentFreq)` succeeds is optimal.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

The `while` loop must stop at `currentFreq == 0` and must never insert `0` into `seen`. Multiple characters are allowed to be deleted completely (reaching frequency `0`) without colliding with one another.

</div>

### Intermediate State Progression (`s = "ceabaacb"`)

| Letter | Initial `f` | Decrements | Final `currentFreq` | `seen` after | `deletions` |
|--------|-------------|------------|---------------------|--------------|-------------|
| `'a'` | `3` | none | `3` | `{3}` | `0` |
| `'b'` | `2` | none | `2` | `{3, 2}` | `0` |
| `'c'` | `2` | `2 -> 1` | `1` | `{3, 2, 1}` | `1` |
| `'e'` | `1` | `1 -> 0` | `0` | `{3, 2, 1}` | `2` |

## Approach 1: Sort Descending and Cap Each Frequency ($O(n + \Sigma \log \Sigma)$)

Count the 26 frequencies, sort them in descending order, and maintain `maxAllowed = freq[0]`. For each subsequent frequency `f`, if `f > maxAllowed`, add `f - maxAllowed` to `deletions` and set `f = maxAllowed`; then update `maxAllowed = max(0, f - 1)`. This avoids a hash set and performs $O(\Sigma \log \Sigma)$ work after counting, which is also $O(n)$ for fixed $\Sigma = 26$.

## Approach 2: Frequency Array + Greedy Hash Set (Optimal)

```kotlin
class MinimumDeletionToMakeCharacterFrequenciesUnique {
    fun minDeletions(s: String): Int {
        val freq = IntArray(26)
        for (ch in s) freq[ch - 'a']++

        val seen = mutableSetOf<Int>()
        var deletions = 0

        for (f in freq) {
            var currentFreq = f
            while (currentFreq > 0 && !seen.add(currentFreq)) {
                currentFreq--
                deletions++
            }
        }

        return deletions
    }
}
```

```java
import java.util.HashSet;
import java.util.Set;

public class MinimumDeletionToMakeCharacterFrequenciesUnique {
    public int minDeletions(String s) {
        int[] freq = new int[26];

        for (int i = 0; i < s.length(); i++) {
            freq[s.charAt(i) - 'a']++;
        }

        Set<Integer> seen = new HashSet<>();
        int deletions = 0;

        for (int f : freq) {
            int currentFreq = f;

            while (currentFreq > 0 && !seen.add(currentFreq)) {
                currentFreq--;
                deletions++;
            }
        }

        return deletions;
    }
}
```

```cpp
#include <array>
#include <string>
#include <unordered_set>

class MinimumDeletionToMakeCharacterFrequenciesUnique {
public:
    int minDeletions(const std::string& s) {
        std::array<int, 26> freq{};

        for (char ch : s) {
            freq[static_cast<size_t>(ch - 'a')]++;
        }

        std::unordered_set<int> seen;
        int deletions = 0;

        for (int f : freq) {
            int currentFreq = f;

            while (currentFreq > 0 && !seen.insert(currentFreq).second) {
                currentFreq--;
                deletions++;
            }
        }

        return deletions;
    }
};
```

```python
class MinimumDeletionToMakeCharacterFrequenciesUnique:
    def min_deletions(self, s: str) -> int:
        freq = [0] * 26

        for ch in s:
            freq[ord(ch) - ord("a")] += 1

        seen: set[int] = set()
        deletions = 0

        for f in freq:
            current_freq = f

            while current_freq > 0 and current_freq in seen:
                current_freq -= 1
                deletions += 1
            if current_freq > 0:
                seen.add(current_freq)

        return deletions
```

```rust
use std::collections::HashSet;

impl Solution {
    pub fn min_deletions(s: String) -> i32 {
        let mut freq = [0i32; 26];

        for b in s.bytes() {
            freq[(b - b'a') as usize] += 1;
        }

        let mut seen = HashSet::with_capacity(26);
        let mut deletions = 0;

        for &f in &freq {
            let mut current_freq = f;

            while current_freq > 0 && !seen.insert(current_freq) {
                current_freq -= 1;
                deletions += 1;
            }
        }

        deletions
    }
}
```

## Dry Run

**Input:** `s = "aaabbbcc"`.

```
Histogram: a=3, b=3, c=2 (all other letters = 0)
a (f=3): 3 not in {}     -> insert 3, seen={3},     deletions=0
b (f=3): 3 in {3} -> 2   -> insert 2, seen={3,2},   deletions=1
c (f=2): 2 in {3,2} -> 1 -> insert 1, seen={3,2,1}, deletions=2

Output: 2
```

Even though `'b'` and `'c'` were processed before sorting, the total deletions equal `2`, matching the sorted-descending optimal schedule.

## Complexity

Let $n = |s|$ be the string length and $\Sigma = 26$ be the alphabet size.

**Time.** Counting characters takes $O(n)$ time. During the greedy loop, at most $\Sigma$ distinct positive frequencies can ever reside in `seen`, so each character can collide with at most $\Sigma - 1$ occupied slots before finding a free slot or reaching `0`:

$$
T(n, \Sigma) = O(n + \Sigma^2) = O(n)
$$

Because $\Sigma = 26$, $\Sigma^2 = 676$ is a small constant, and the total number of decrements is also bounded by $\min(n, \Sigma(\Sigma - 1) / 2)$.

**Space.** Both `freq` and `seen` hold at most $\Sigma = 26$ entries:

$$
S(n, \Sigma) = O(\Sigma) = O(1)
$$

## Variants and Follow-Ups

- **Large alphabets ($\Sigma \gg 26$):** When distinct symbols can number up to $n$, the hash-set inner loop could take $O(\Sigma^2)$ time; switching to Approach 1 (sorting frequencies descending and capping with `maxAllowed`) guarantees $O(n + \Sigma \log \Sigma)$ time.
- **Minimum Increment to Make Array Unique:** The dual problem where values can only be incremented rather than decremented, solved by sorting ascending and maintaining `minAllowed`.
- **Reorganize String** ([reorganize-string.md](../ch11-greedy/reorganize-string.md)): another greedy frequency-histogram problem over the 26-letter alphabet.
