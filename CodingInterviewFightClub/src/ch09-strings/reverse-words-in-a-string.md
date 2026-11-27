# 9.6 Reverse Words In A String

> **Source:** [`src/main/kotlin/string/ReverseWordsInString.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ReverseWordsInString.kt)
> **Pattern:** split + two pointers · **Core page**

## The Problem

Given a string `s`, return a string containing its words in reverse order. A word is defined as a maximal sequence of non-space characters. The returned string must contain no leading or trailing spaces, and words must be separated by a single space.

- Constraints: $1 \le n \le 10^4$; printable ASCII characters.

## Examples

```
Input:  s = "the sky is blue"
Output: "blue is sky the"
Explanation: Extracting the four words ["the", "sky", "is", "blue"], reversing their order to
             ["blue", "is", "sky", "the"], and joining with single spaces produces "blue is sky the".
```

```
Input:  s = "  hello world  "
Output: "world hello"
Explanation: Leading and trailing spaces are discarded, leaving words ["hello", "world"].
             Reversing them and joining with a single space yields "world hello".
```

```
Input:  s = "a good   example"
Output: "example good a"
Explanation: Multiple consecutive spaces between "good" and "example" collapse to one separator,
             producing words ["a", "good", "example"] -> reversed "example good a".
```

<figure>
<img src="../figures/ch09_reverse_words_in_a_string.svg" alt="Reverse Words In A String diagram"/>
</figure>

## Intuition: Reverse Word Order Rather Than Characters

Consider `s = "a good   example"` from the examples. Treating each word as a separate card gives `["a", "good", "example"]` once the extra spaces are discarded. Swapping cards from the outside inward exchanges `"a"` with `"example"` while `"good"` stays in the center, leaving `["example", "good", "a"]`; joining those cards with a single space produces `"example good a"`.

### Why Direct Character Reversal and Repeated Prepending Fail

Two distinct reversal operations arise in string problems:

1. Reversing all characters across the string (`"the sky"` -> `"yks eht"`), which alters spelling.
2. Reversing the sequence of word tokens (`"the sky"` -> `"sky the"`), which preserves each word intact.

Reversing the full character sequence alone fails because each word becomes spelled backward. Conversely, let $n$ denote the length of `s`. Scanning words from left to right and prepending each word onto an immutable output string (`result = word + " " + result`) copies all previously accumulated characters on every word. On an input with $\Theta(n)$ single-character words, repeated string concatenation degrades time complexity to $O(n^2)$ because each prepend allocates and copies a growing prefix.

### Token-Sequence Partition Invariant

Every valid input string partitions uniquely into alternating runs of spaces and $k$ maximal non-space substrings (words) $w_0, w_1, \dots, w_{k-1}$ in their original left-to-right order. The required output is the exact reversed sequence $w_{k-1}, w_{k-2}, \dots, w_0$ joined by single spaces, with all leading, trailing, and repeated internal spaces eliminated. In the algorithm, `split` and empty-token filtering materialize `[w_0, ..., w_{k-1}]`, two converging pointers `start` (from `0`) and `end` (from `k - 1`) swap `words[start]` with `words[end]` in place (as in the array reversal from [Chapter 3](../ch03-arrays/index.md)), and a single join inserts one `" "` between consecutive words in $O(n)$ total time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Decoupling whitespace normalization (extracting $w_0, \dots, w_{k-1}$) from order reversal reduces the problem to $\lfloor k / 2 \rfloor$ pointer swaps followed by a single linear join, avoiding quadratic string concatenation.

</div>

<div class="callout warn">
<span class="label">Pitfall</span>

Splitting on a literal single space (`s.split(" ")`) emits empty strings for every leading space, trailing space, and adjacent pair of spaces inside a multi-space run. Omitting the non-empty filter leaves empty tokens in the list, which reintroduce extra spaces when joined. In Java, `s.trim().split("\\s+")` collapses whitespace runs during tokenization, while Rust uses `split_whitespace()`.

</div>

### Step-by-Step State Progression

Tracing `s = "  a   good  example "` through split, filter, two-pointer reversal, and join:

| Stage | Operation | Intermediate State | Notes |
| :--- | :--- | :--- | :--- |
| 1 | `s.split(" ")` | `["", "", "a", "", "", "good", "", "example", ""]` | Literal delimiter emits empty tokens |
| 2 | `filter { it.isNotEmpty() }` | `["a", "good", "example"]` | `k = 3`, `start = 0`, `end = 2` |
| 3 | Swap `words[0]` and `words[2]` | `["example", "good", "a"]` | `start = 1`, `end = 1` -> loop ends |
| 4 | `joinToString(" ")` | `"example good a"` | Single space between adjacent words |

**Why use an explicit two-pointer reversal instead of `reversed()`?** Both produce identical results in linear time. The explicit two-pointer loop demonstrates in-place reversal over a mutable sequence without allocating a second reversed list.

## Approach 1: Two-Pass In-Place Character Reversal

Reversing the entire character buffer and then reversing each individual word achieves $O(n)$ time and $O(1)$ auxiliary space in languages with mutable strings (such as C++). Compressing redundant whitespace in place requires careful index bookkeeping. The token-based approach below trades $O(n)$ auxiliary memory for simpler control flow.

## Approach 2: Split, Reverse, and Join (Optimal)

```kotlin
class ReverseWordsInString {
    /**
     * @param s input string with words separated by spaces
     * @return  the words in reverse order, single-spaced
     */
    fun reverseWords(s: String): String {
        val words = s.split(" ").filter { it.isNotEmpty() }.toMutableList()

        // Two pointers over the word list
        var (start, end) = Pair(0, words.lastIndex)
        while (start < end) {
            words[end] = words[start].also { words[start] = words[end] }
            start++
            end--
        }
        return words.joinToString(separator = " ").trim()
    }
}
```

```java
public class ReverseWordsInAString {
    /**
     * @param s input string with words separated by spaces
     * @return  the words in reverse order, single-spaced
     */
    public String reverseWords(String s) {
        String[] words = s.trim().split("\\s+");       // regex: one or more spaces
        StringBuilder sb = new StringBuilder();

        for (int i = words.length - 1; i >= 0; i--) {  // walk the word list backward
            sb.append(words[i]);
            if (i > 0) sb.append(' ');
        }

        return sb.toString();
    }
}
```

```cpp
#include <algorithm>
#include <sstream>
#include <string>
#include <vector>

class ReverseWordsInAString {
public:
    /**
     * @param s input string with words separated by spaces
     * @return  the words in reverse order, single-spaced
     */
    std::string reverseWords(std::string s) {
        std::istringstream in(s);                    // tokenizes on whitespace
        std::vector<std::string> words;
        std::string word;

        while (in >> word) words.push_back(word);

        std::reverse(words.begin(), words.end());    // reverse the word list

        std::string result;

        for (int i = 0; i < (int)words.size(); i++) {
            if (i > 0) result += ' ';
            result += words[i];
        }

        return result;
    }
};
```

```python
def reverse_words(s: str) -> str:
    """
    @param s: input string with words separated by spaces
    @return:  the words in reverse order, single-spaced
    """
    return " ".join(s.split()[::-1])       # split() with no args splits on any whitespace
```

```rust
impl Solution {
    /// @param s input string with words separated by spaces
    /// @return  the words in reverse order, single-spaced
    pub fn reverse_words(s: String) -> String {
        s.split_whitespace()
            .rev()
            .collect::<Vec<_>>()
            .join(" ")
    }
}
```

### Reference Kotlin Variant: `ReverseWordsInString.kt` (Split, Filter, Swap)

This section highlights the split-filter-swap structure in [9.6](../ch09-strings/reverse-words-in-a-string.md):

```kotlin
class ReverseWordsInString {
    fun reverseWords(s: String): String {
        val words = s.split(" ").filter { it.isNotEmpty() }.toMutableList()

        var (start, end) = Pair(0, words.lastIndex)
        while (start < end) {
            words[end] = words[start].also { words[start] = words[end] }   // the also-swap
            start++
            end--
        }
        return words.joinToString(separator = " ").trim()
    }
}
```

**Implementation notes:** The pipeline `split(" ").filter { it.isNotEmpty() }` handles multiple consecutive spaces declaratively, replacing manual whitespace skipping. The `also` scope function performs an idiomatic Kotlin element exchange without a temporary variable, and `joinToString` reconstructs the single-spaced result in $O(n)$ time.

## Dry Run

**Input:** `s = "a good   example"` (three spaces between `"good"` and `"example"`).

```
split(" "):  ["a", "good", "", "", "example"]
filter non-empty: ["a", "good", "example"]
two-pointer reverse:
  swap positions 0 and 2 -> ["example", "good", "a"]
join with single spaces: "example good a" ✓
```

The three consecutive spaces produce two empty tokens, which `filter { it.isNotEmpty() }` removes. The same filter eliminates leading and trailing spaces in `"  hello world  "`, reducing `["", "", "hello", "world", "", ""]` to `["hello", "world"]` and yielding `"world hello"`.

## Complexity

Let $n$ be the length of the input string `s`.

**Time.** Splitting, filtering, reversing, and joining each traverse the characters or tokens linearly:

$$
T(n) = O(n)
$$

Each character of `s` is inspected during tokenization and copied once into the final joined output, while the two-pointer loop performs at most $\lfloor k / 2 \rfloor \le n / 2$ reference swaps across the $k$ words.

**Space.** Storing the list of word tokens and the output string requires linear space:

$$
S(n) = O(n)
$$

The combined lengths of all extracted words cannot exceed $n$, so the token list and output buffer together remain bounded by $O(n)$.

## Variants and Follow-Ups

- **Reverse Words In A String III:** Reverse the characters within each word while preserving word order by reversing each token individually rather than reversing the token list.
- **In-place character reversal:** Reverse the full character buffer and then reverse each word in place for $O(1)$ auxiliary space when mutable character arrays are permitted.
- **Validate IP Address** ([9.7](validate-ip-address.md)): applies delimiter-based splitting to validate fixed-format segments rather than reordering them.
- **Interview follow-up:** *Why does `split(" ")` emit empty strings?* Because `" "` acts as a literal single-character delimiter, adjacent delimiters and boundary spaces produce empty substrings. Filtering empty tokens resolves this behavior explicitly, whereas `split("\\s+")` in Java or `split_whitespace()` in Rust collapse whitespace runs during tokenization.
