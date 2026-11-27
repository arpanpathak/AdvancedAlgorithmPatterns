# Programmer String (Non-Programmer Section Length)

> **Source:** [`src/main/kotlin/sliding_window/ProgrammerString.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sliding_window/ProgrammerString.kt)
> **Pattern:** greedy non-overlapping minimum-window extraction · **Core page**

## The Problem

A **programmer string** is any substring that contains all letters of the word `"programmer"` (with multiplicity: `p:1, r:3, o:1, g:1, a:1, m:2, e:1`) as a permutation, possibly interleaved with other characters. Given a string `t`, greedily extract minimal non-overlapping programmer-string windows from left to right and return the **total number of characters outside** those minimal matched windows.

- Constraints: $1 \le |t| \le 10^5$; `t` consists of lowercase English letters; the target multiset `"programmer"` has length $10$ with $7$ distinct characters.

## Examples

```
Input:  t = "xyzprogrammexxrabcprogrammermn"
Output: 8
Explanation:
  First minimal match:  "programmexxr" (indices [3, 14], length 12)
  Second minimal match: "programmer"   (indices [18, 27], length 10)
  Non-matching characters: "xyz" (3) + "abc" (3) + "mn" (2) = 8.
```

```
Input:  t = "abprogrammmertc"
Output: 4
Explanation:
  Minimal match: "programmmer" (indices [2, 12], length 11; includes one extra 'm' inside)
  Non-matching characters: "ab" (2) + "tc" (2) = 4.
```

<figure>
<img src="../figures/ch15_programmer_string.svg" alt="Programmer String diagram"/>
</figure>

## Intuition: Extracting Minimal Disjoint Cover Windows Left to Right

Trace `t = "xyzprogrammexxrabcprogrammermn"` (length 30). Target frequencies are `{p:1, r:3, o:1, g:1, a:1, m:2, e:1}`.

- Indices `0..2` (`"xyz"`): none of `'x'`, `'y'`, `'z'` is in `targetFreq`, so they are skipped while `windowStart` stays at `0`.
- Indices `3..14` (`"programmexxr"`): as characters accumulate, index `14` (`'r'`) supplies the third `'r'`, making `isMatched(targetFreq, windowFreq)` true for the first time. Now shrink `windowStart` from `0` rightward while the window remains matched: `'x'`, `'y'`, `'z'` are discarded, shrinking the window to `[3, 14]` (`"programmexxr"`, length `12`). Moving `windowStart` past index `3` (`'p'`) breaks the match and exits the shrink loop.
- Lock in `minWindowLength = 12` (`sum = 12`), clear `windowFreq`, and reset `windowStart = 15` so subsequent matches are strictly disjoint.
- Indices `15..17` (`"abc"`): `'a'` enters `windowFreq`, `'b'` and `'c'` are skipped.
- Indices `18..27` (`"programmer"`): at index `27` (`'r'`), the window `[15, 27]` covers `"programmer"`. Shrinking `windowStart` discards `'a'` (index `15`, because index `23` also has `'a'`), `'b'`, and `'c'`, tightening the match to `[18, 27]` (`"programmer"`, length `10`). Lock in `sum = 12 + 10 = 22`, clear `windowFreq`, and set `windowStart = 28`.
- Indices `28..29` (`"mn"`): never completes a match.
- Final answer: `t.length - sum = 30 - 22 = 8`.

### Why the Baseline Fails

Let $n = |t|$ and $M = 7$ be the number of distinct letters in `"programmer"`. Testing every substring `t[l..r]` to check whether it covers the target multiset takes $O(n^2)$ time. Even with binary search on endpoints, extracting disjoint minimal windows greedily requires tracking character counts dynamically across both expanding and shrinking boundaries.

### The Structural Invariant

Let $F^{\star}$ be the required frequency map of `"programmer"` ($|F^{\star}| = 7$, $\sum_{c} F^{\star}(c) = 10$). At each right index `i`:

1. **Coverage predicate:** `isMatched(targetFreq, windowFreq)` holds if and only if $\forall c \in F^{\star},\; \text{windowFreq}[c] \ge F^{\star}[c]$. Because $|F^{\star}| = 7$ is constant, each check executes in $O(1)$ time (at most 7 map lookups).
2. **Tightest-left shrink:** The first index `i` where `isMatched` becomes true is the earliest possible right endpoint of a programmer string starting at or after the previous reset boundary. Shrinking `windowStart` until the window just loses coverage strips all leading non-target characters and all redundant leading target characters, finding the unique shortest programmer string ending at `i`.
3. **Disjoint reset:** Immediately after recording `minWindowLength`, clearing `windowFreq` and setting `windowStart = i + 1` guarantees that all previously consumed characters are excluded from future matches.

<div class="callout keyidea">
<span class="label">Key idea</span>

Each right index `i` where `isMatched` first triggers identifies the earliest-finishing programmer string after the previous reset. Shrinking `windowStart` trims leading junk and duplicate prefix letters to isolate its exact minimal length before resetting `windowStart = i + 1` for the next disjoint section.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Non-target characters inside a matched span (such as `"xx"` in `"programmexxr"` or the extra `'m'` in `"programmmer"`) remain part of the minimal contiguous window and are counted inside `minWindowLength`, whereas leading and trailing non-target characters outside the span are excluded and counted in `t.length - sum`.

</div>

### Intermediate State Progression (`t = "abprogrammmertc"`)

| Event | Index Range | Substring | `minWindowLength` | `sum` | `windowStart` after |
|-------|-------------|-----------|-------------------|-------|---------------------|
| Expand | `[0, 12]` | `"abprogrammmer"` | matched at `i = 12` | `0` | `0` |
| Shrink | `windowStart: 0 -> 2` | trims `'a'`, `'b'` | `11` (`"programmmer"`) | `0` | `2` |
| Break | `windowStart: 2 -> 3` | removes `'p'` | exits `while` | `11` | `13` (reset) |
| Tail | `[13, 14]` | `"tc"` | unmatched | `11` | `13` |

Final result: `15 - 11 = 4`.

## Approach 1: Brute-Force Substring Scan ($O(n^2)$)

From the current `start` position, test every ending index `end >= start` and every inner starting index `l <= end` until a valid cover of `"programmer"` is found, then jump `start = end + 1`. Re-scanning frequency counts for each candidate interval takes $O(n^2)$ time in the worst case.

## Approach 2: Greedy Sliding Window with Disjoint Reset (Optimal)

```kotlin
fun findNonProgrammerStringSections(t: String): Int {
    val targetFreq = "programmer".groupingBy { it }.eachCount()
    val windowFreq = mutableMapOf<Char, Int>()

    var windowStart = 0
    var sum = 0
    for (i in 0 until t.length) {
        if (t[i] !in targetFreq)
            continue

        // Update the frequency map of the current window
        windowFreq[t[i]] = (windowFreq[t[i]] ?: 0) + 1

        var minWindowLength = Int.MAX_VALUE

        // Shrink the window if the target string is matched
        while (windowStart <= i && isMatched(targetFreq, windowFreq)) {
            minWindowLength = minOf(i - windowStart + 1, minWindowLength)

            // Shrink the window from the left
            val startChar = t[windowStart]
            if (startChar in windowFreq) { // Check if the character exists in the map
                windowFreq[startChar] = windowFreq[startChar]!! - 1
                if (windowFreq[startChar] == 0) {
                    windowFreq.remove(startChar)
                }
            }

            windowStart++
        }

        // Add the length of the minimum window to the sum if a valid match was found
        if (minWindowLength != Int.MAX_VALUE) {
            sum += minWindowLength
            windowFreq.clear()
            windowStart = i + 1
        }
    }

    // Return the total number of non-matching characters
    return t.length - sum
}

fun isMatched(target: Map<Char, Int>, window: Map<Char, Int>): Boolean {
    for ((char, count) in target) {
        if (char !in window.keys || window[char]!! < count) {
            return false
        }
    }
    return true
}

fun main() {
    // Test case: expected output 8 (3 + 3 + 2 = 8)
    println(findNonProgrammerStringSections("xyzprogrammexxrabcprogrammermn"))
    println(findNonProgrammerStringSections("abprogrammmertc"))
}
```

```java
import java.util.HashMap;
import java.util.Map;

public class ProgrammerString {
    public int findNonProgrammerStringSections(String t) {
        Map<Character, Integer> targetFreq = new HashMap<>();

        for (char c : "programmer".toCharArray()) {
            targetFreq.merge(c, 1, Integer::sum);
        }

        Map<Character, Integer> windowFreq = new HashMap<>();
        int windowStart = 0;
        int sum = 0;

        for (int i = 0; i < t.length(); i++) {
            char ch = t.charAt(i);
            if (!targetFreq.containsKey(ch)) {
                continue;
            }

            windowFreq.merge(ch, 1, Integer::sum);
            int minWindowLength = Integer.MAX_VALUE;

            while (windowStart <= i && isMatched(targetFreq, windowFreq)) {
                minWindowLength = Math.min(minWindowLength, i - windowStart + 1);

                char startChar = t.charAt(windowStart);
                if (windowFreq.containsKey(startChar)) {
                    int next = windowFreq.get(startChar) - 1;
                    if (next == 0) {
                        windowFreq.remove(startChar);
                    } else {
                        windowFreq.put(startChar, next);
                    }
                }
                windowStart++;
            }

            if (minWindowLength != Integer.MAX_VALUE) {
                sum += minWindowLength;
                windowFreq.clear();
                windowStart = i + 1;
            }
        }

        return t.length() - sum;
    }

    private boolean isMatched(Map<Character, Integer> target, Map<Character, Integer> window) {
        for (Map.Entry<Character, Integer> entry : target.entrySet()) {
            if (window.getOrDefault(entry.getKey(), 0) < entry.getValue()) {
                return false;
            }
        }

        return true;
    }
}
```

```cpp
#include <algorithm>
#include <climits>
#include <string>
#include <unordered_map>

class ProgrammerString {
public:
    int findNonProgrammerStringSections(const std::string& t) {
        std::unordered_map<char, int> targetFreq;

        for (char c : std::string("programmer")) {
            targetFreq[c]++;
        }

        std::unordered_map<char, int> windowFreq;
        int windowStart = 0;
        int sum = 0;

        for (int i = 0; i < static_cast<int>(t.size()); i++) {
            char ch = t[i];
            if (!targetFreq.count(ch)) {
                continue;
            }

            windowFreq[ch]++;
            int minWindowLength = INT_MAX;

            while (windowStart <= i && isMatched(targetFreq, windowFreq)) {
                minWindowLength = std::min(minWindowLength, i - windowStart + 1);

                char startChar = t[windowStart];
                auto it = windowFreq.find(startChar);
                if (it != windowFreq.end()) {
                    if (--(it->second) == 0) {
                        windowFreq.erase(it);
                    }
                }
                windowStart++;
            }

            if (minWindowLength != INT_MAX) {
                sum += minWindowLength;
                windowFreq.clear();
                windowStart = i + 1;
            }
        }

        return static_cast<int>(t.size()) - sum;
    }

private:
    bool isMatched(
        const std::unordered_map<char, int>& target,
        const std::unordered_map<char, int>& window
    ) {
        for (const auto& [ch, count] : target) {
            auto it = window.find(ch);
            if (it == window.end() || it->second < count) {
                return false;
            }
        }

        return true;
    }
};
```

```python
from collections import Counter

class ProgrammerString:
    def find_non_programmer_string_sections(self, t: str) -> int:
        target_freq = Counter("programmer")
        window_freq: Counter[str] = Counter()

        window_start = 0
        matched_sum = 0

        for i, ch in enumerate(t):
            if ch not in target_freq:
                continue

            window_freq[ch] += 1
            min_window_length: int | None = None

            while window_start <= i and self._is_matched(target_freq, window_freq):
                length = i - window_start + 1
                if min_window_length is None or length < min_window_length:
                    min_window_length = length

                start_char = t[window_start]
                if start_char in window_freq:
                    window_freq[start_char] -= 1
                    if window_freq[start_char] == 0:
                        del window_freq[start_char]
                window_start += 1

            if min_window_length is not None:
                matched_sum += min_window_length
                window_freq.clear()
                window_start = i + 1

        return len(t) - matched_sum

    def _is_matched(
        self, target: Counter[str], window: Counter[str]
    ) -> bool:
        return all(window.get(ch, 0) >= count for ch, count in target.items())
```

```rust
use std::collections::HashMap;

impl Solution {
    pub fn find_non_programmer_string_sections(t: String) -> i32 {
        let mut target_freq: HashMap<u8, usize> = HashMap::new();

        for &b in b"programmer" {
            *target_freq.entry(b).or_insert(0) += 1;
        }

        let bytes = t.as_bytes();
        let mut window_freq: HashMap<u8, usize> = HashMap::new();
        let mut window_start: usize = 0;
        let mut matched_sum: usize = 0;

        for (i, &ch) in bytes.iter().enumerate() {
            if !target_freq.contains_key(&ch) {
                continue;
            }

            *window_freq.entry(ch).or_insert(0) += 1;
            let mut min_window_len: Option<usize> = None;

            while window_start <= i && Self::is_matched(&target_freq, &window_freq) {
                let len = i - window_start + 1;
                min_window_len = Some(min_window_len.map_or(len, |best| best.min(len)));

                let start_char = bytes[window_start];
                if let Some(count) = window_freq.get_mut(&start_char) {
                    *count -= 1;
                    if *count == 0 {
                        window_freq.remove(&start_char);
                    }
                }
                window_start += 1;
            }

            if let Some(best_len) = min_window_len {
                matched_sum += best_len;
                window_freq.clear();
                window_start = i + 1;
            }
        }

        (bytes.len() - matched_sum) as i32
    }

    fn is_matched(target: &HashMap<u8, usize>, window: &HashMap<u8, usize>) -> bool {
        target
            .iter()
            .all(|(ch, &need)| window.get(ch).is_some_and(|&have| have >= need))
    }
}
```

## Dry Run

**Input:** `t = "xyzprogrammexxrabcprogrammermn"` (length `30`).

```
i=0..2   ("xyz"):          skipped (not in targetFreq)
i=3..14  ("programmexxr"): match at i=14!
  shrink windowStart: 0('x'), 1('y'), 2('z') -> minWindowLength = 14 - 3 + 1 = 12
  remove t[3]='p' -> match breaks -> sum = 12, clear map, windowStart = 15

i=15..27 ("abcprogrammer"): match at i=27!
  shrink windowStart: 15('a'), 16('b'), 17('c') -> minWindowLength = 27 - 18 + 1 = 10
  remove t[18]='p' -> match breaks -> sum = 22, clear map, windowStart = 28

i=28..29 ("mn"):           no match

Output: 30 - 22 = 8
```

## Complexity

Let $n = |t|$ and $M = 7$ be the number of distinct letters in `"programmer"`.

**Time.** Both `i` and `windowStart` advance monotonically from `0` to $n$ without ever moving backward. Each `isMatched` call inspects at most $M = 7$ keys in $O(M) = O(1)$ time:

$$
T(n) = O(n \cdot M) = O(n)
$$

**Space.** Both `targetFreq` and `windowFreq` store at most $M = 7$ entries:

$$
S(n) = O(M) = O(1)
$$

## Variants and Follow-Ups

- **Minimum Window Substring** ([minimum-window-substring.md](minimum-window-substring.md)): finds the single shortest cover window for an arbitrary pattern string `p` by replacing the $O(M)$ `isMatched` loop with a `formed == required` scalar counter for $O(|t| + |p|)$ time even when $|p|$ is large.
- **Count indices strictly between the first and last programmer strings:** When the problem asks for the number of characters strictly between the earliest-ending programmer string from the left and the latest-starting programmer string from the right, scan once from the left to find `leftEnd` and once from the right to find `rightStart`, returning `max(0, rightStart - leftEnd - 1)` in $O(n)$ time.
- **Find All Anagrams in a String** ([find-all-anagrams.md](find-all-anagrams.md)): restricts the cover window to exact length $|p|$ with zero interstitial characters.
