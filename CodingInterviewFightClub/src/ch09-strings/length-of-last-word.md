# 9.16 Length Of Last Word

> **Source:** [`src/main/kotlin/string/LengthOfLastWord.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/LengthOfLastWord.kt)
> **Pattern:** backward scan · **Core page**

## The Problem

Given a string `s` consisting of English letters and spaces `' '`, return the length of the **last word** in `s`. A word is defined as a maximal contiguous substring consisting of non-space characters. The string may include leading spaces, trailing spaces, or multiple consecutive spaces between words, and is guaranteed to contain at least one word.

- Constraints: $1 \le n \le 10^4$; `s` consists of English letters and spaces `' '`, with at least one word.

## Examples

```
Input:  s = "Hello World"
Output: 5
Explanation: The words in s are "Hello" and "World".
             The last word is "World", which has length 5.
```

```
Input:  s = "   fly me   to   the moon  "
Output: 4
Explanation: Skipping the two trailing spaces reaches the final non-space run "moon" (indices 21..24).
             Its length is 4.
```

<figure>
<img src="../figures/ch09_length_of_last_word.svg" alt="Length Of Last Word diagram"/>
</figure>

## Intuition: Skip Trailing Spaces, Then Count Non-Spaces

Consider `s = "   fly me   to   the moon  "`. Scanning from the left wastes work reading `"   fly me   to   the "` before ever reaching `"moon"`. Starting from the final index instead, skip the two trailing spaces, count the four letters `'n'`, `'o'`, `'o'`, `'m'`, stop at the space immediately before `'m'`, and return `4` without touching the earlier words.

Let $n = |s|$ be the length of the input string. A straightforward baseline trims the string and splits it on `' '` to extract the final token. Although concise, splitting scans the entire string from left to right and allocates an array containing every word substring, requiring $\Theta(n)$ auxiliary memory and inspecting the entire prefix even when the final word is only a few characters long.

The structural invariant that eliminates both allocations and prefix scanning is the right-to-left decomposition of any valid input: `s = prefix + last_word + trailing_spaces`, where `trailing_spaces` is a maximal (possibly empty) run of `' '` characters, `last_word` is a maximal non-empty run of non-space characters, and `prefix` is either empty or ends with `' '`. In the algorithm, scanning backward from `i = s.length - 1` maps directly onto these two rightmost blocks: the first `while` loop decrements `i` past `trailing_spaces`, and the second `while` loop increments `len` across `last_word` until `i` reaches the boundary space of `prefix` or `-1`:

```kotlin
var i = s.length - 1
var len = 0

while (i >= 0 && s[i] == ' ') i--     // skip trailing spaces
while (i >= 0 && s[i] != ' ') {
    len++
    i--
}
return len
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Traversing backward from `s.length - 1` isolates the trailing space block and the final word in two sequential `while` loops, achieving $O(1)$ auxiliary space and stopping immediately at the space preceding the last word.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Both loops require the bounds guard `i >= 0` before indexing `s[i]`. For a single-word input without leading spaces such as `"moon"`, the second loop decrements `i` all the way to `-1`; omitting `i >= 0` causes an out-of-bounds read.

</div>

The following table traces the backward scan on `s = "   fly me   to   the moon  "` (length 27, indices 0 through 26):

| Step | Index `i` | `s[i]` | Phase | `len` | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `26` | `' '` | Skip trailing spaces | `0` | Decrement `i` to `25` |
| 2 | `25` | `' '` | Skip trailing spaces | `0` | Decrement `i` to `24` |
| 3 | `24` | `'n'` | Count last word | `1` | Increment `len`, `i -> 23` |
| 4 | `23` | `'o'` | Count last word | `2` | Increment `len`, `i -> 22` |
| 5 | `22` | `'o'` | Count last word | `3` | Increment `len`, `i -> 21` |
| 6 | `21` | `'m'` | Count last word | `4` | Increment `len`, `i -> 20` |
| 7 | `20` | `' '` | Terminate | `4` | Stop loop, return `4` |

## Approach 1: Split and Filter

Evaluating `split(" ").filter { it.isNotEmpty() }.last().length` produces the correct result, but it allocates a list of all tokens in the string.

## Approach 2: Backward Scan (Optimal)

```kotlin
class LengthOfLastWord {
    /**
     * @param s input string
     * @return  length of the last word
     */
    fun lengthOfLastWord(s: String): Int {
        var i = s.length - 1
        var len = 0

        while (i >= 0 && s[i] == ' ') i--
        while (i >= 0 && s[i] != ' ') {
            len++
            i--
        }
        return len
    }
}
```

```java
public class LengthOfLastWord {
    /**
     * @param s input string
     * @return  length of the last word
     */
    public int lengthOfLastWord(String s) {
        int i = s.length() - 1, len = 0;

        while (i >= 0 && s.charAt(i) == ' ') i--;
        while (i >= 0 && s.charAt(i) != ' ') { len++; i--; }
        return len;
    }
}
```

```cpp
#include <string>

class LengthOfLastWord {
public:
    /**
     * @param s input string
     * @return  length of the last word
     */
    int lengthOfLastWord(std::string s) {
        int i = s.size() - 1, len = 0;

        while (i >= 0 && s[i] == ' ') i--;
        while (i >= 0 && s[i] != ' ') { len++; i--; }
        return len;
    }
};
```

```python
def length_of_last_word(s: str) -> int:
    """
    @param s: input string
    @return:  length of the last word
    """
    i, length = len(s) - 1, 0

    while i >= 0 and s[i] == " ":
        i -= 1
    while i >= 0 and s[i] != " ":
        length += 1
        i -= 1

    return length
```

```rust
impl Solution {
    /// @param s input string
    /// @return  length of the last word
    pub fn length_of_last_word(s: String) -> i32 {
        s.as_bytes()
            .iter()
            .rev()
            .skip_while(|&&b| b == b' ')
            .take_while(|&&b| b != b' ')
            .count() as i32
    }
}
```

## Reading the Code: Execution Walkthrough

```kotlin
var i = s.length - 1
var len = 0
while (i >= 0 && s[i] == ' ') i--     // skip trailing spaces
while (i >= 0 && s[i] != ' ') {
    len++
    i--
}
return len
```

Traversing the string **backward** locates the last word directly at the end of the input and terminates immediately after measuring it, without splitting or auxiliary allocations.

- **Initial index and trailing-space skip:** `i` starts at the last character (`s.length - 1`), and the first `while` loop decrements it past any trailing spaces. For `"   fly me   to   the moon  "`, it skips two spaces and stops at `'n'`. The `i >= 0` guard prevents an out-of-bounds read if the input consists entirely of spaces.
- **Counting non-space characters:** The second `while` loop counts the characters of the final word. It increments `len` and decrements `i` until it reaches either a space (the left boundary of the word) or the beginning of the string.
- **Boundary guard in the second loop:** The `i >= 0` condition is required for inputs such as `"moon"`, which have no leading space; omitting this guard would index `s[-1]` and cause an out-of-bounds error.
- **Comparison with splitting:** Calling `s.split(" ").filter { ... }.last()` allocates a list of every word in the string to retain a single element. The backward scan inspects only the trailing spaces and the last word, requiring time proportional to the length of the trailing suffix rather than tokenizing the entire string.

For `"   fly me   to   the moon  "`, the algorithm skips 2 spaces, counts `m,o,o,n` (length 4), stops at the space preceding `moon`, and returns `4`.

## Dry Run

**Input:** `s = "   fly me   to   the moon  "`.

```
skip trailing: i lands on 'n'.  count 'moon' = 4.  stop at the space.

Output: 4 ✓
```

## Complexity

Let $n = |s|$ be the length of the input string.

**Time.** Pointer `i` moves strictly leftward across at most $n$ characters (reaching index `-1` in the worst case when the entire string is a single word):

$$
T(n) = O(n)
$$

**Space.** Only the two scalar integer variables `i` and `len` are allocated:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Reverse Words In A String** ([9.6](reverse-words-in-a-string.md)): a related problem in the word-tokenization family.
- **Interview follow-up:** "Why scan backward?" Because the output depends only on the *last* word, a backward scan terminates as soon as that word is measured without inspecting the prefix of the string.
