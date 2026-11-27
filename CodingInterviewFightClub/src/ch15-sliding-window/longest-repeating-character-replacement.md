# 15.3 Longest Repeating Character Replacement

> **Source:** [`src/main/kotlin/sliding_window/LongestRepeatingCharacterReplacement.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sliding_window/LongestRepeatingCharacterReplacement.kt)
> **Pattern:** max-count window · **Core page**

## The Problem

Given an uppercase English string `s` and a non-negative integer `k`, return the length of the longest contiguous substring that can be converted into a single repeated character by performing **at most $k$ character replacements**. In one operation, any single character in `s` may be replaced with any uppercase English letter (`'A'` to `'Z'`).

- Constraints: $1 \le |s| \le 10^5$; $0 \le k \le |s|$; `s` consists of uppercase English letters.

## Examples

```
Input:  s = "ABAB", k = 2
Output: 4
Explanation: The entire string "ABAB" (length 4) has frequency {A:2, B:2}.
  Replacing both 'B' characters with 'A' (or both 'A' characters with 'B') uses
  2 <= k replacements and yields "AAAA" (or "BBBB") of length 4.
```

```
Input:  s = "AABABBA", k = 1
Output: 4
Explanation: With at most 1 replacement:
  - Substring "AABA" (indices [0, 3]) replaces 'B' at index 2 with 'A' -> "AAAA" (length 4).
  - Substring "BABB" (indices [2, 5]) replaces 'A' at index 3 with 'B' -> "BBBB" (length 4).
  Every length-5 substring ("AABAB", "ABABB", "BABBA") contains 3 of one letter and
  2 of the other, requiring 2 > 1 replacements, so 4 is optimal.
```

<figure>
<img src="../figures/ch15_longest_repeating_character_replacement.svg" alt="Longest Repeating Character Replacement diagram"/>
</figure>

## Intuition: Validity Condition `len - maxCount <= k`

Trace `s = "AABABBA"` with replacement budget `k = 1`. Inside the prefix `"AABA"` (length `4`), `'A'` appears `3` times, so replacing the single non-`'A'` character (`'B'`) makes the entire 4-character window uniform (`4 - 3 = 1 <= 1`). When the next `'B'` enters at index `4`, the 5-character window `"AABAB"` would require `5 - 3 = 2` replacements, which exceeds `k = 1`. Rather than shrinking below the best length already achieved (`4`), the algorithm slides the left boundary forward by one slot to `"ABAB"`, keeping the window width at `4` as it searches for a future window with at least `4` copies of some character.

### Why the Baseline Fails

Let $n = |s|$ be the string length and $|\Sigma| = 26$ be the uppercase English alphabet size. For each starting index `left`, scanning `right` forward while tracking character frequencies requires $O(n^2)$ time because every new `left` discards the frequency histogram built for the previous start. Even inside a standard sliding window, recomputing the true maximum frequency across all 26 letters whenever `left` advances adds an $O(|\Sigma|)$ scan per contraction.

### The Structural Invariant

A window `[left, right]` of length $\text{len} = \text{right} - \text{left} + 1$ can be made uniform with at most $k$ replacements **if and only if the number of non-dominant characters does not exceed $k$**:

$$
\text{window length} - \text{count of the most frequent character} \le k
$$

Replacing every non-dominant character with the dominant character minimizes the number of edits. In the algorithm, whenever `right - left + 1 - maxCount > k`, the window has too many non-dominant characters to be repaired, so `left` advances by one and decrements `count[s[left]]` to keep the window width capped at the best valid length seen so far. The validity predicate therefore reduces to an arithmetic check on two running quantities:

- `maxCount`: the highest frequency observed for any single character in any window so far;
- `len = right - left + 1`: the current window length.

<div class="callout keyidea">
<span class="label">Key idea</span>

Let $L^{\star}$ denote the maximum valid window length found so far. Because the objective is only to exceed $L^{\star}$, `maxCount` never needs to be decremented when `left` advances. To reach length $L^{\star} + 1$, a future window must satisfy $(L^{\star} + 1) - \text{maxCount} \le k$, which requires a true dominant character frequency strictly greater than the historical `maxCount` (since $(L^{\star} + 1) - \text{maxCount} > k$ holds whenever $L^{\star} = \text{maxCount} + k$). Physically, a stale `maxCount` only keeps the `if` branch sliding `left` in lockstep with `right` at width $L^{\star}$, and never permits the window to grow past $L^{\star}$ without a genuinely higher character count.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Because `maxCount` is monotonic and the contraction uses a single `if` rather than a `while` loop, the active window `[left, right]` at intermediate steps may temporarily be invalid (for example, `"ABBA"` at `r = 6` with `k = 1`). This invariant is sound exclusively for computing the maximum *length*; if the problem required returning every valid substring, a `while` loop with exact dominant counts would be necessary.

</div>

### Intermediate State Progression (`s = "AABABBA"`, `k = 1`)

| `right` | `s[right]` | Updated `count` | `maxCount` | `len - maxCount > 1`? | Action | Window `[left..right]` | `best` |
|---------|------------|-----------------|------------|-----------------------|--------|------------------------|--------|
| 0 | `'A'` | `A:1` | 1 | `1 - 1 = 0 <= 1` | Grow | `"A"` (len 1) | 1 |
| 1 | `'A'` | `A:2` | 2 | `2 - 2 = 0 <= 1` | Grow | `"AA"` (len 2) | 2 |
| 2 | `'B'` | `A:2, B:1` | 2 | `3 - 2 = 1 <= 1` | Grow | `"AAB"` (len 3) | 3 |
| 3 | `'A'` | `A:3, B:1` | 3 | `4 - 3 = 1 <= 1` | Grow | `"AABA"` (len 4) | 4 |
| 4 | `'B'` | `A:3, B:2` -> `A:2, B:2` | 3 | `5 - 3 = 2 > 1` | Shift `left = 1` | `"ABAB"` (len 4) | 4 |
| 5 | `'B'` | `A:2, B:3` -> `A:1, B:3` | 3 | `5 - 3 = 2 > 1` | Shift `left = 2` | `"BABB"` (len 4) | 4 |
| 6 | `'A'` | `A:2, B:3` -> `A:2, B:2` | 3 | `5 - 3 = 2 > 1` | Shift `left = 3` | `"ABBA"` (len 4) | 4 |

<figure>
<img src="../figures/ch15_longest_repeating_character_replacement_trace.svg" alt="Longest Repeating Character Replacement non-shrinking window trace"/>
</figure>

**Single-step contraction (`if` rather than `while`):** When `right` advances by one, the window length increases by 1. If the window becomes invalid, shifting `left` forward by one restores the window to its previous maximum length. Because the window length never needs to shrink below the best length already achieved, a single `if` branch suffices to maintain a non-decreasing window size.

## Approach 1: Exhaustive Extension from Every Start ($O(n^2)$)

For each starting index `left`, advance `right` while the substring remains valid under $k$ replacements. This requires $O(n^2)$ time.

## Approach 2: Max-Count Window with Single-Step Contraction (Optimal)

```kotlin
class LongestRepeatingCharacterReplacement {
    /**
     * @param s input string (uppercase letters)
     * @param k replacements allowed
     * @return  longest substring that can be made uniform with <= k replacements
     */
    fun characterReplacement(s: String, k: Int): Int {
        val count = IntArray(26)
        var maxLength = 0
        var left = 0
        var maxCount = 0

        for (right in s.indices) {
            val char = s[right]
            count[char - 'A']++
            maxCount = maxOf(maxCount, count[char - 'A'])

            if (right - left + 1 - maxCount > k) {     // window not fixable: shrink once
                count[s[left] - 'A']--
                left++
            }
            maxLength = maxOf(maxLength, right - left + 1)
        }
        return maxLength
    }
}
```

```java
public class LongestRepeatingCharacterReplacement {
    /**
     * @param s input string (uppercase letters)
     * @param k replacements allowed
     * @return  longest substring that can be made uniform with <= k replacements
     */
    public int characterReplacement(String s, int k) {
        int[] count = new int[26];
        int left = 0, maxCount = 0, best = 0;

        for (int right = 0; right < s.length(); right++) {
            int c = s.charAt(right) - 'A';
            count[c]++;
            maxCount = Math.max(maxCount, count[c]);

            if (right - left + 1 - maxCount > k) {     // window not fixable: shrink once
                count[s.charAt(left) - 'A']--;
                left++;
            }
            best = Math.max(best, right - left + 1);
        }

        return best;
    }
}
```

```cpp
#include <string>
#include <vector>

class LongestRepeatingCharacterReplacement {
public:
    /**
     * @param s input string (uppercase letters)
     * @param k replacements allowed
     * @return  longest substring that can be made uniform with <= k replacements
     */
    int characterReplacement(std::string s, int k) {
        std::vector<int> count(26, 0);
        int left = 0, maxCount = 0, best = 0;

        for (int right = 0; right < (int)s.size(); right++) {
            count[s[right] - 'A']++;
            maxCount = std::max(maxCount, count[s[right] - 'A']);

            if (right - left + 1 - maxCount > k) {     // window not fixable: shrink once
                count[s[left] - 'A']--;
                left++;
            }
            best = std::max(best, right - left + 1);
        }

        return best;
    }
};
```

```python
def character_replacement(s: str, k: int) -> int:
    """
    @param s: input string (uppercase letters)
    @param k: replacements allowed
    @return:  longest substring that can be made uniform with <= k replacements
    """
    count = {}
    left = 0
    max_count = 0
    best = 0

    for right, c in enumerate(s):
        count[c] = count.get(c, 0) + 1
        max_count = max(max_count, count[c])

        if right - left + 1 - max_count > k:     # window not fixable: shrink once
            count[s[left]] -= 1
            left += 1
        best = max(best, right - left + 1)

    return best
```

```rust
impl Solution {
    /// @param s input string (uppercase letters)
    /// @param k replacements allowed
    /// @return  longest substring that can be made uniform with <= k replacements
    pub fn character_replacement(s: String, k: i32) -> i32 {
        let bytes = s.as_bytes();
        let mut count = [0i32; 26];
        let (mut left, mut max_count, mut best) = (0usize, 0, 0);

        for right in 0..bytes.len() {
            let c = (bytes[right] - b'A') as usize;
            count[c] += 1;
            max_count = max_count.max(count[c]);

            if (right - left + 1) as i32 - max_count > k {
                count[(bytes[left] - b'A') as usize] -= 1;
                left += 1;
            }
            best = best.max((right - left + 1) as i32);
        }

        best
    }
}
```

## Dry Run

**Input:** `s = "AABABBA"`, `k = 1`.

```
count = [0]*26, left = 0, maxCount = 0, best = 0

right 0 'A': count[A]=1, maxCount=1.  1-1-1=-1 > 1? no.  best=1
right 1 'A': count[A]=2, maxCount=2.  2-2=0 > 1? no.  best=2
right 2 'B': count[B]=1, maxCount=2.  3-2=1 > 1? no.  best=3     ("AAB", fixable)
right 3 'A': count[A]=3, maxCount=3.  4-3=1 > 1? no.  best=4     ("AABA", fixable)
right 4 'B': count[B]=2, maxCount=3.  5-3=2 > 1? YES -> shrink:
                count[A]-- (remove s[0]='A'), left=1.  best=max(4, 4)=4   ("ABAB" len 4)
right 5 'B': count[B]=3, maxCount=3.  5-3=2 > 1? YES -> shrink:
                count[A]-- (remove s[1]='A'), left=2.  best=4   ("BABB" len 4)
right 6 'A': count[A]=1, maxCount=3.  5-3=2 > 1? YES -> shrink:
                count[B]-- (remove s[2]='B'), left=3.  best=4   ("ABBA" len 4)

Output: 4 ✓
```

The single-step contraction keeps the window length non-decreasing once it reaches 4: each invalid expansion evicts one character from the left, preserving the best length found so far. Although `maxCount` remains at 3 from index 3 onward, no longer valid window exists, so `best` accurately reports 4.

## Complexity

Let $n = |s|$ denote the length of the input string.

**Time.** A single pass with $O(1)$ work per character:

$$
T(n) = O(n)
$$

Each iteration performs one array increment, one `max` update, and at most one `left` shift with one array decrement.

**Space.** A fixed 26-element frequency array:

$$
S(n) = O(1)
$$

The `count` array has constant length 26 regardless of $n$.

## Variants and Follow-Ups

- **Max Consecutive Ones III** ([15.7](max-consecutive-ones-iii.md)): the analogous replacement-budget window over a binary alphabet.
- **Longest Continuous Subarray With Absolute Difference <= Limit** ([`src/main/kotlin/sliding_window/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/sliding_window/)): replaces the frequency budget with a value-range bound, requiring monotonic deques for the window minimum and maximum.
- **Design justification:** Allowing `maxCount` to remain monotonic avoids recomputing the maximum across the 26-slot array on every contraction, reducing the per-step cost from $O(|\Sigma|)$ to $O(1)$ without affecting the maximum achievable window length.
