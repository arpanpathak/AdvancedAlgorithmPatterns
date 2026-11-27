# 15.12 Maximum Number Of Vowels In A Substring Of Given Length

> **Source:** [`src/main/kotlin/string/sliding_window/MaximumNumberofVowelsinSubstringofGivenLength.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/sliding_window/MaximumNumberofVowelsinSubstringofGivenLength.kt)
> **Pattern:** fixed-window vowel count · **Core page**

## The Problem

Given a lowercase English string `s` and an integer `k`, return the maximum number of vowel letters (`'a'`, `'e'`, `'i'`, `'o'`, `'u'`) present in any contiguous substring of `s` of length exactly `k`. The letter `'y'` does not count as a vowel, and the returned count is bounded above by `k`.

- Constraints: $1 \le k \le |s| \le 10^5$; `s` consists of lowercase English letters.

## Examples

```
Input:  s = "abciiidef", k = 3
Output: 3
Explanation: Length-3 substrings and their vowel counts:
  "abc" (1), "bci" (1), "cii" (2), "iii" (3), "iid" (2), "ide" (2), "def" (1).
  The substring "iii" at indices [3, 5] reaches the maximum count of 3.
```

```
Input:  s = "aeiou", k = 2
Output: 2
Explanation: Every character in "aeiou" is a vowel, so every length-2 substring
  ("ae", "ei", "io", "ou") contains 2 vowels, achieving the upper bound k = 2.
```

<figure>
<img src="../figures/ch15_maximum_number_of_vowels_in_a_substring.svg" alt="Maximum Number Of Vowels In A Substring Of Given Length diagram"/>
</figure>

## Intuition: Fixed-Size Vowel Counter

Trace `s = "abciiidef"` with window length `k = 3`. The first 3-character frame `"abc"` contains `1` vowel (`'a'`). Shifting one slot right to `"bci"` adds `'i'` (`+1`) and drops `'a'` (`-1`), keeping the count at `1` without re-checking `'b'` or `'c'`. Shifting to `"cii"` adds `'i'` (`+1`) and drops `'b'` (`-0`) to reach `2`, and shifting to `"iii"` adds `'i'` (`+1`) and drops `'c'` (`-0`) to reach the maximum of `3`.

### Why the Baseline Fails

Let $n = |s|$ be the string length. Counting vowels from scratch across every length-$k$ substring scans $k$ characters at each of the $n - k + 1$ starting indices, costing $\Theta(nk)$ time. Because consecutive substrings overlap on $k - 1$ characters, all interior vowel indicators remain unchanged between adjacent positions.

### The Structural Invariant

Define the binary indicator $v(c) = 1$ if character $c \in \{\text{a}, \text{e}, \text{i}, \text{o}, \text{u}\}$ and $v(c) = 0$ otherwise. The vowel count of the window `[i - k + 1, i]` is the fixed-size running sum of this indicator array, obeying the same $O(1)$ recurrence as [15.4](maximum-average-subarray.md): add $v(s[i])$ on entry, record `maxCount` once `i >= k - 1`, and subtract $v(s[i - k + 1])$ before advancing. In the algorithm, each loop iteration performs at most one increment for the entering character `s[i]` and one decrement for the leaving character `s[i - k + 1]`:

```kotlin
for (i in 0 until s.length) {
    if (s[i] in vowels) vowelWindowCount++

    if (i >= k - 1) {                    // a full window
        maxCount = maxOf(maxCount, vowelWindowCount)
        if (s[i - k + 1] in vowels) vowelWindowCount--    // evict the leaving char
    }
}
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Mapping each character to its binary vowel indicator $v(s[i]) \in \{0, 1\}$ transforms the string query into a fixed-size numeric running sum. Recording `maxCount` before evicting `s[i - k + 1]` evaluates the complete $k$-character window `[i - k + 1, i]` and leaves `k - 1` characters ready for iteration `i + 1`.

</div>

### Intermediate State Progression (`s = "abciiidef"`, `k = 3`)

| `i` | Entering `s[i]` | `vowelWindowCount` | Full (`i >= 2`)? | Window `[i - 2..i]` | `maxCount` | Evicted `s[i - 2]` | Count After Evict |
|-----|-----------------|--------------------|------------------|---------------------|------------|--------------------|-------------------|
| 0 | `'a'` (+1) | 1 | no | - | 0 | - | 1 |
| 1 | `'b'` (+0) | 1 | no | - | 0 | - | 1 |
| 2 | `'c'` (+0) | 1 | yes | `"abc"` | 1 | `'a'` (-1) | 0 |
| 3 | `'i'` (+1) | 1 | yes | `"bci"` | 1 | `'b'` (-0) | 1 |
| 4 | `'i'` (+1) | 2 | yes | `"cii"` | 2 | `'c'` (-0) | 2 |
| 5 | `'i'` (+1) | 3 | yes | `"iii"` | 3 | `'i'` (-1) | 2 |
| 6 | `'d'` (+0) | 2 | yes | `"iid"` | 3 | `'i'` (-1) | 1 |
| 7 | `'e'` (+1) | 2 | yes | `"ide"` | 3 | `'i'` (-1) | 1 |
| 8 | `'f'` (+0) | 1 | yes | `"def"` | 3 | `'d'` (-0) | 1 |

**Early-exit observation:** Because no substring of length `k` can contain more than `k` vowels, the loop could terminate early as soon as `maxCount == k`. Even without early exit, each character is inspected at most twice, guaranteeing $O(n)$ time and $O(1)$ space.

## Approach 1: Counting Vowels in Every Window ($O(nk)$)

Scanning all `k` characters of every substring from scratch yields a correct solution in $O(nk)$ time.

## Approach 2: Fixed-Size Sliding Vowel Counter (Optimal)

```kotlin
class MaximumNumberofVowelsinSubstringofGivenLength {
    /**
     * @param s input string
     * @param k window length
     * @return  max vowels in any k-substring
     */
    fun maxVowels(s: String, k: Int): Int {
        var (vowelWindowCount, maxCount) = Pair(0, 0)
        val vowels = setOf('a', 'e', 'i', 'o', 'u')

        for (i in 0 until s.length) {
            if (s[i] in vowels) vowelWindowCount++

            if (i >= k - 1) {
                maxCount = maxOf(maxCount, vowelWindowCount)
                if (s[i - k + 1] in vowels) vowelWindowCount--
            }
        }
        return maxCount
    }
}
```

```java
public class MaximumNumberOfVowelsInASubstringOfGivenLength {
    private static final String VOWELS = "aeiou";

    /**
     * @param s input string
     * @param k window length
     * @return  max vowels in any k-substring
     */
    public int maxVowels(String s, int k) {
        int count = 0, best = 0;

        for (int i = 0; i < s.length(); i++) {
            if (VOWELS.indexOf(s.charAt(i)) >= 0) count++;

            if (i >= k - 1) {
                best = Math.max(best, count);
                if (VOWELS.indexOf(s.charAt(i - k + 1)) >= 0) count--;
            }
        }

        return best;
    }
}
```

```cpp
#include <string>
#include <algorithm>

class MaximumNumberOfVowelsInASubstringOfGivenLength {
public:
    /**
     * @param s input string
     * @param k window length
     * @return  max vowels in any k-substring
     */
    int maxVowels(std::string s, int k) {
        auto isVowel = [](char c) { return c == 'a' || c == 'e' || c == 'i' || c == 'o' || c == 'u'; };

        int count = 0, best = 0;

        for (int i = 0; i < (int)s.size(); i++) {
            if (isVowel(s[i])) count++;

            if (i >= k - 1) {
                best = std::max(best, count);
                if (isVowel(s[i - k + 1])) count--;
            }
        }

        return best;
    }
};
```

```python
def max_vowels(s: str, k: int) -> int:
    """
    @param s: input string
    @param k: window length
    @return:  max vowels in any k-substring
    """
    vowels = set("aeiou")
    count = best = 0

    for i, ch in enumerate(s):
        if ch in vowels:
            count += 1

        if i >= k - 1:
            best = max(best, count)
            if s[i - k + 1] in vowels:
                count -= 1

    return best
```

```rust
impl Solution {
    /// @param s input string
    /// @param k window length
    /// @return  max vowels in any k-substring
    pub fn max_vowels(s: String, k: i32) -> i32 {
        let is_vowel = |b: u8| matches!(b, b'a' | b'e' | b'i' | b'o' | b'u');
        let bytes = s.as_bytes();
        let k = k as usize;
        let (mut count, mut best) = (0, 0);

        for (i, &b) in bytes.iter().enumerate() {
            if is_vowel(b) {
                count += 1;
            }
            if i + 1 >= k {
                best = best.max(count);
                if is_vowel(bytes[i + 1 - k]) {
                    count -= 1;
                }
            }
        }

        best
    }
}
```

## Dry Run

**Input:** `s = "abciiidef", k = 3`.

```
i=0 'a': count=1.  i=1 'b': 1.  i=2 'i': 2.  window [0,2] "abi": best=2.  evict 'a' -> 1.
i=3 'i': 2.  window "bii": best=2.  evict 'b' -> 2.
i=4 'i': 3.  window "iii": best=3.  evict 'i' -> 2.
i=5 'd': 2.  best=3.  evict 'i' -> 1.  i=6 'e': 2.  evict 'i' -> 1.  i=7 'f': 1.

Output: 3 ✓
```

## Complexity

Let $n = |s|$ denote the length of the input string.

**Time.** One pass over the string with $O(1)$ work per character:

$$
T(n) = O(n)
$$

Each character is tested for vowel membership at most twice: once upon entering at index `i` and once upon departing at index `i - k + 1`.

**Space.** Constant scalar state:

$$
S(n) = O(1)
$$

Only the two integer counters (`vowelWindowCount` and `maxCount`) and the fixed 5-character vowel set are stored.

## Variants and Follow-Ups

- **Maximum Average Subarray I** ([15.4](maximum-average-subarray.md)): applies the same fixed-size add-record-evict contract to numeric sums.
- **Max Consecutive Ones III** ([15.7](max-consecutive-ones-iii.md)): generalizes binary indicator counting to variable-size windows with a budget.
- **Update ordering:** Recording `best` before evicting `s[i - k + 1]` ensures that the count reflects all `k` elements of `[i - k + 1, i]`, after which the eviction leaves `k - 1` elements ready for the next entering character.
