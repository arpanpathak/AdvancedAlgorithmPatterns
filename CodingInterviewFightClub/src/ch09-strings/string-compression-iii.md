# 9.25 String Compression III

> **Source**: [`src/main/kotlin/string/StringCompression_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/StringCompression_II.kt)
> **Pattern**: run-length with a 9-cap · **Core page**

## The Problem

Compress a lowercase string `word` into consecutive `count + char` pairs, where each run count is capped at `9`. Runs longer than `9` identical characters are partitioned into chunks of length at most `9`.

- Constraints: $n \le 2 \times 10^5$; lowercase English letters.

## Examples

```
Input:  word = "abcde"
Output: "1a1b1c1d1e"
Explanation: Each consecutive character differs from the next, forming five runs of length 1:
             1 'a' ("1a"), 1 'b' ("1b"), 1 'c' ("1c"), 1 'd' ("1d"), and 1 'e' ("1e").
```

```
Input:  word = "aaaaaaaaaaaaa"
Output: "9a4a"
Explanation: The input consists of 13 consecutive 'a' characters.
             Because each emitted chunk has maximum length 9, the run splits into 9 'a's ("9a")
             followed by the remaining 4 'a's ("4a"), producing "9a4a".
```

<figure>
<img src="../figures/ch09_string_compression_iii.svg" alt="String Compression III diagram"/>
</figure>

## Intuition: Run-Length Encoding with a Nine-Character Chunk Bound

Take `word = "aaaaaaaaaaaaa"` (13 consecutive `'a'` characters) from the examples. Because each encoded count must be a single digit between `1` and `9`, a scanner advancing index `i` across identical letters stops as soon as `count` reaches `9`, emits `"9a"`, and leaves `i` pointing at the tenth `'a'`. The next outer iteration begins right at `i`, counts the remaining `4` occurrences of `'a'`, and emits `"4a"`, producing `"9a4a"` in a single pass without any division or remainder logic.

### Why Two-Stage Division and Immutable Concatenation Are Inferior

Let $n$ denote the length of `word`. A two-stage baseline first groups `word` into unbounded `(char, totalLength)` runs and then splits each run using integer division (`totalLength / 9` full chunks of `9` followed by a remainder chunk when `totalLength % 9 != 0`). This adds intermediate storage and extra remainder branches. Worse, building the output via repeated concatenation onto an immutable string (`compressed += "$count$ch"`) copies the entire prefix on every emitted pair; on a string with no repeated adjacent letters (such as `"ababab..."`), emitting $n$ chunks degrades time complexity to $O(n^2)$ because each concatenation allocates and copies all prior output characters.

### Bounded-Run Monotonic Scan Invariant

This problem modifies the run-length encoding from [String Compression (9.21)](string-compression.md) by bounding each emitted count to a single decimal digit (`1` through `9`). Let $L \ge 1$ denote the length of any maximal contiguous run of identical characters. That run decomposes uniquely into $\lfloor (L - 1) / 9 \rfloor$ full chunks of length $9$ followed by one final chunk of length $((L - 1) \bmod 9) + 1 \in [1, 9]$. In the algorithm, enforcing the compound inner guard `i < word.length && word[i] == ch && count < 9` produces this exact decomposition automatically by halting the inner loop every `9` characters and letting the outer loop resume from index `i` with `count` reset to `0`. This guard maintains two invariants:

1. Upon exiting the inner loop, `count` equals $\min(9, \text{remaining run length}) \in [1, 9]$, and `i` points to the exact first unconsumed character.
2. Every outer iteration advances `i` by `count >= 1`, so each character in `word` is inspected at most once across the entire execution.

<div class="callout keyidea">
<span class="label">Key idea</span>

Adding `count < 9` directly to the inner run-scanning loop unifies multi-chunk splitting and normal run boundaries into a single monotonic $O(n)$ pass over `word`, while appending to a mutable buffer avoids quadratic string copies.

</div>

<div class="callout warn">
<span class="label">Pitfall</span>

Two boundary cases merit attention. First, when a run length is an exact multiple of `9` (for example, $18$ consecutive `'a'` characters), division-based baselines can emit a spurious `"0a"` chunk unless they guard `remainder > 0`; the `count < 9` loop never produces a zero count because each outer iteration starts only when `i < word.length` and consumes at least one character. Second, the encoded string can expand up to $2n$ characters when adjacent characters are distinct (such as `"abcde"` -> `"1a1b1c1d1e"`).

</div>

### Step-by-Step State Progression

Tracing `word = "aaaaaaaaaaaaabb"` ($13$ occurrences of `'a'` followed by $2$ occurrences of `'b'`, length $15$):

| Outer Iteration | Start `i` | `ch` | Inner Loop Stop Condition | `count` | End `i` | Emitted Chunk | Buffer |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `'a'` | `count == 9` | `9` | `9` | `"9a"` | `"9a"` |
| 2 | `9` | `'a'` | `word[13] == 'b' != 'a'` | `4` | `13` | `"4a"` | `"9a4a"` |
| 3 | `13` | `'b'` | `i == 15 == word.length` | `2` | `15` | `"2b"` | `"9a4a2b"` |

```kotlin
while (i < word.length) {
    val ch = word[i]
    var count = 0

    while (i < word.length && word[i] == ch && count < 9) {
        i++
        count++
    }

    compressed.append(count).append(ch)
}
```

**Why bound the inner loop at 9?** The output encoding permits only single-digit run lengths, so a run of 13 identical characters must be emitted as `"9a4a"`. Terminating the inner loop at `count < 9` leaves the index `i` at the start of the remaining characters in the same run, allowing the outer loop to resume counting automatically.

## Approach 1: 9-Capped Run-Length Encoding (Optimal)

```kotlin
class StringCompression_II {
    /**
     * @param word input string
     * @return     9-capped run-length encoding
     */
    fun compressedString(word: String): String {
        val compressed = StringBuilder()
        var i = 0

        while (i < word.length) {
            val ch = word[i]
            var count = 0

            while (i < word.length && word[i] == ch && count < 9) {
                i++
                count++
            }

            compressed.append(count).append(ch)
        }
        return compressed.toString()
    }
}
```

```java
public class StringCompressionIII {
    /**
     * @param word input string
     * @return     9-capped run-length encoding
     */
    public String compressedString(String word) {
        StringBuilder sb = new StringBuilder();
        int i = 0;

        while (i < word.length()) {
            char ch = word.charAt(i);
            int count = 0;

            while (i < word.length() && word.charAt(i) == ch && count < 9) {
                i++;
                count++;
            }

            sb.append(count).append(ch);
        }

        return sb.toString();
    }
}
```

```cpp
#include <string>

class StringCompressionIII {
public:
    /**
     * @param word input string
     * @return     9-capped run-length encoding
     */
    std::string compressedString(std::string word) {
        std::string result;
        int i = 0;

        while (i < (int)word.size()) {
            char ch = word[i];
            int count = 0;

            while (i < (int)word.size() && word[i] == ch && count < 9) {
                i++;
                count++;
            }

            result += std::to_string(count);
            result += ch;
        }

        return result;
    }
};
```

```python
def compressed_string(word: str) -> str:
    """
    @param word: input string
    @return:     9-capped run-length encoding
    """
    result = []
    i = 0

    while i < len(word):
        ch = word[i]
        count = 0

        while i < len(word) and word[i] == ch and count < 9:
            i += 1
            count += 1

        result.append(f"{count}{ch}")

    return "".join(result)
```

```rust
impl Solution {
    /// @param word input string
    /// @return     9-capped run-length encoding
    pub fn compressed_string(word: String) -> String {
        let bytes = word.as_bytes();
        let mut result = String::with_capacity(bytes.len() * 2);
        let mut i = 0;

        while i < bytes.len() {
            let ch = bytes[i];
            let mut count = 0u8;

            while i < bytes.len() && bytes[i] == ch && count < 9 {
                i += 1;
                count += 1;
            }

            result.push((b'0' + count) as char);
            result.push(ch as char);
        }

        result
    }
}
```

## Dry Run

**Input:** `word = "aaaaaaaaaaaaa"` (13 occurrences of `'a'`).

```
i=0 'a': count to 9 (i=9).  emit "9a".  outer resumes at i=9.
count 4 (i=13).  emit "4a".
Output: "9a4a" ✓
```

## Complexity

Let $n$ be the length of the input string `word`.

**Time.** The read index `i` advances monotonically through the string in a single linear pass:

$$
T(n) = O(n)
$$

Every increment of `i` consumes one input character, and appending `count` and `ch` to a mutable buffer takes $O(1)$ amortized time per chunk.

**Space.** The compressed output string requires at most $2n$ characters:

$$
S(n) = O(n)
$$

The worst case occurs when no two adjacent characters match (such as `"abcde"`), emitting two output characters per input character.

## Variants and Follow-Ups

- **String Compression** ([9.21](string-compression.md)): in-place run-length encoding supporting arbitrary multi-digit counts.
- **Interview follow-up:** *Why does terminating the inner loop at `count < 9` suffice without special-case division?* When a run exceeds 9 characters, stopping the inner loop leaves `i` at the next uncounted character of the same run. The next iteration of the outer loop resumes from `i`, emitting consecutive chunks such as `"9a"` and `"4a"` uniformly.
