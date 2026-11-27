# 9.15 Text Justification

> **Source:** [`src/main/kotlin/simulation/TextJustification.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/simulation/TextJustification.kt)
> **Pattern:** Greedy line-packing and space distribution · **Core page**

## The Problem

Given an array of words and a line width `maxWidth`, format the words into full-width lines of exact length `maxWidth`. Pack as many words as possible onto each line in order (separated by at least one space). Distribute extra spaces as evenly as possible between words on every line except the last; if the number of spaces does not divide evenly among the gaps, assign one extra space to the leftmost gaps. Left-justify the final line and any line containing a single word, padding trailing positions with spaces.

- Constraints: $1 \le \text{words.length} \le 300$; $1 \le |\text{words}[i]| \le \text{maxWidth} \le 100$.

## Examples

```
Input:  words = ["This", "is", "an", "example", "of", "text", "justification."], maxWidth = 16
Output: [
  "This    is    an",
  "example  of text",
  "justification.  "
]
Explanation:
  - Line 1: ["This", "is", "an"] uses 4 + 2 + 2 = 8 letters, leaving 8 spaces across 2 gaps -> 4 spaces each.
  - Line 2: ["example", "of", "text"] uses 7 + 2 + 4 = 13 letters, leaving 3 spaces across 2 gaps -> 2 spaces
            in the left gap and 1 space in the right gap.
  - Line 3: ["justification."] is the last line (14 letters) -> left-justified with 2 trailing spaces.
```

```
Input:  words = ["What", "must", "be", "acknowledgment", "shall", "be"], maxWidth = 16
Output: [
  "What   must   be",
  "acknowledgment  ",
  "shall be        "
]
Explanation:
  - Line 1: ["What", "must", "be"] uses 4 + 4 + 2 = 10 letters, leaving 6 spaces across 2 gaps -> 3 spaces each.
  - Line 2: ["acknowledgment"] is a single-word line (14 letters) -> left-justified with 2 trailing spaces.
  - Line 3: ["shall", "be"] is the last line -> joined by 1 space ("shall be", len 8) plus 8 trailing spaces.
```

<figure>
<img src="../figures/ch09_text_justification.svg" alt="Text Justification diagram"/>
</figure>

## Intuition: Greedy Packing With Two Spacing Rules

Walk through `words = ["This","is","an","example","of","text","justification."]` with `maxWidth = 16`. Packing `"This"` (`4`), `"is"` (`2`), and `"an"` (`2`) uses `8` letters plus `2` mandatory separating spaces (`10 <= 16`). Attempting to add `"example"` (`7` letters) would require `8 + 7 + 3 = 18 > 16`, so the first line closes with `3` words, `16 - 8 = 8` total spaces, and `2` gaps, assigning `8 / 2 = 4` spaces to each gap (`"This    is    an"`). On the second line (`"example"`, `"of"`, `"text"`, totaling `13` letters), `16 - 13 = 3` spaces must fill `2` gaps: `3 / 2 = 1` base space goes into every gap and the `3 % 2 = 1` leftover space goes to the leftmost gap (`"example  of text"`).

Unlike Knuth-Plass dynamic-programming typesetting (which minimizes global raggedness across an entire paragraph), full text justification specifies a deterministic **greedy packing** rule: each line must contain as many consecutive words as fit within `maxWidth`. Attempting to construct the justified string incrementally while adding words fails because the total number of spaces per gap depends on the final word count of the line, which is unknown until the next word overflows `maxWidth`.

Separating line construction into two decoupled phases resolves this dependency cleanly. First, a **greedy packing loop** accumulates words into `currentLine` while tracking `currentLength` (the sum of word lengths excluding spaces). When $k = \text{currentLine.size}$ words are already buffered, adding a $(k + 1)$-th word requires $k$ separating spaces (one gap before each word after the first), so the exact overflow test is `currentLength + word.length + currentLine.size > maxWidth`. Whenever this inequality holds, the loop flushes `currentLine` through `justifyLine`, resets the buffer, and places `word` at the start of the new line. Second, once a line closes, a **space-distribution helper** partitions `spaces = maxWidth - currentLength` across `gaps = words.size - 1` inter-word slots via Euclidean division: every gap receives `base = spaces / gaps` spaces, and the leftmost `extra = spaces % gaps` gaps each receive one additional space. In the output builder, gap index `i` (for `0 <= i < gaps`) emits `base + 1` spaces when `i < extra` and `base` spaces otherwise, guaranteeing an exact line length of `maxWidth`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Buffering each line's word list before formatting decouples line-break detection from space allocation. Integer division (`base = spaces / gaps`) and remainder (`extra = spaces % gaps`) deterministically assign exact gap widths in $O(\text{maxWidth})$ time per line, guaranteeing that every full line sums to `currentLength + gaps * base + extra == maxWidth`.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two boundary cases break the division formula `spaces / gaps`: a **single-word line** (`gaps == 0`, which triggers division by zero) and the **final line** (which must be left-justified with single inter-word spaces rather than stretched). Both cases must be handled explicitly by joining with single spaces and right-padding the remainder to `maxWidth`.

</div>

Tracing `words = ["This","is","an","example","of","text","justification."]`, `maxWidth = 16` illustrates the overflow trigger and space distribution on each emitted line:

| Word Scanned | `currentLength + word.len + size` | Fits (`<= 16`)? | Emitted Line Calculation | Output String (Length 16) |
|---|---|---|---|---|
| `"This"`, `"is"`, `"an"` | `4`, `7`, `10` | Yes | Buffered `["This","is","an"]`, `len = 8` | Pending |
| `"example"` | `8 + 7 + 3 = 18` | No (Flush) | `spaces = 8`, `gaps = 2` -> `base = 4, extra = 0` | `"This    is    an"` |
| `"example"`, `"of"`, `"text"` | `7`, `10`, `15` | Yes | Buffered `["example","of","text"]`, `len = 13` | Pending |
| `"justification."` | `13 + 14 + 3 = 30` | No (Flush) | `spaces = 3`, `gaps = 2` -> `base = 1, extra = 1` | `"example  of text"` |
| End of input | Final flush | Last line | Left-justified: `"justification."` + 2 spaces | `"justification.  "` |

<figure>
<img src="../figures/ch09_text_justification_trace.svg" alt="Text Justification Packing and Space Distribution Trace"/>
</figure>

```
pack:  currentLine = []; currentLength = 0
       if currentLength + word.length + currentLine.size > maxWidth:   # +1 space per gap
           emit justifyLine(currentLine, ...)
       add word

justifyLine(words, currentLength, maxWidth):
    spaces = maxWidth - currentLength           # to distribute
    gaps = words.size - 1
    if gaps == 0: pad the single word on the right
    base = spaces / gaps; extra = spaces % gaps
    join words with base spaces; the first `extra` gaps receive +1

justifyLastLine(words, maxWidth):
    words joined with single spaces, right-padded to maxWidth
```

## Approach 1: Greedy Line-Packing With Two Justification Helpers (Optimal)

```kotlin
class TextJustification {
    /**
     * @param words    words to format
     * @param maxWidth line width
     * @return         justified lines
     */
    fun fullJustify(words: Array<String>, maxWidth: Int): List<String> {
        val result = mutableListOf<String>()
        var currentLine = mutableListOf<String>()
        var currentLength = 0

        for (word in words) {
            if (currentLength + word.length + currentLine.size > maxWidth) {
                result.add(justifyLine(currentLine, currentLength, maxWidth))
                currentLine = mutableListOf()
                currentLength = 0
            }
            currentLine.add(word)
            currentLength += word.length
        }

        result.add(justifyLastLine(currentLine, maxWidth))
        return result
    }

    private fun justifyLine(words: List<String>, currentLength: Int, maxWidth: Int): String {
        val spaces = maxWidth - currentLength
        val gaps = words.size - 1

        if (gaps == 0) return words[0] + " ".repeat(spaces)

        val base = spaces / gaps
        val extra = spaces % gaps

        return buildString {
            for (i in words.indices) {
                append(words[i])
                if (i < gaps) {
                    append(" ".repeat(base + if (i < extra) 1 else 0))
                }
            }
        }
    }

    private fun justifyLastLine(words: List<String>, maxWidth: Int): String {
        val joined = words.joinToString(" ")
        return joined + " ".repeat(maxWidth - joined.length)
    }
}
```

```java
import java.util.*;

public class TextJustification {
    /**
     * @param words    words to format
     * @param maxWidth line width
     * @return         justified lines
     */
    public List<String> fullJustify(String[] words, int maxWidth) {
        List<String> result = new ArrayList<>();
        List<String> line = new ArrayList<>();
        int length = 0;

        for (String word : words) {
            if (length + word.length() + line.size() > maxWidth) {
                result.add(justify(line, length, maxWidth, false));
                line.clear();
                length = 0;
            }
            line.add(word);
            length += word.length();
        }
        result.add(justify(line, length, maxWidth, true));
        return result;
    }

    private String justify(List<String> words, int len, int max, boolean last) {
        int spaces = max - len;
        int gaps = words.size() - 1;

        if (last || gaps == 0) {
            String joined = String.join(" ", words);

            while (joined.length() < max) joined += " ";
            return joined;
        }

        int base = spaces / gaps, extra = spaces % gaps;
        StringBuilder sb = new StringBuilder();

        for (int i = 0; i < words.size(); i++) {
            sb.append(words.get(i));
            if (i < gaps) {
                for (int s = 0; s < base + (i < extra ? 1 : 0); s++) sb.append(' ');
            }
        }

        return sb.toString();
    }
}
```

```cpp
#include <string>
#include <vector>

class TextJustification {
    std::string justify(const std::vector<std::string>& words, int len, int max, bool last) {
        int spaces = max - len;
        int gaps = (int)words.size() - 1;

        if (last || gaps == 0) {
            std::string joined;

            for (int i = 0; i < (int)words.size(); i++) {
                if (i) joined += ' ';
                joined += words[i];
            }
            joined.append(max - joined.size(), ' ');
            return joined;
        }

        int base = spaces / gaps, extra = spaces % gaps;
        std::string result;

        for (int i = 0; i < (int)words.size(); i++) {
            result += words[i];
            if (i < gaps) result.append(base + (i < extra ? 1 : 0), ' ');
        }

        return result;
    }

public:
    /**
     * @param words    words to format
     * @param maxWidth line width
     * @return         justified lines
     */
    std::vector<std::string> fullJustify(std::vector<std::string>& words, int maxWidth) {
        std::vector<std::string> result;
        std::vector<std::string> line;
        int length = 0;

        for (const std::string& word : words) {
            if (length + (int)word.size() + (int)line.size() > maxWidth) {
                result.push_back(justify(line, length, maxWidth, false));
                line.clear();
                length = 0;
            }
            line.push_back(word);
            length += word.size();
        }
        result.push_back(justify(line, length, maxWidth, true));
        return result;
    }
};
```

```python
def full_justify(words: list[str], max_width: int) -> list[str]:
    """
    @param words:    words to format
    @param max_width: line width
    @return:          justified lines
    """
    def justify(words, length, last=False):
        spaces = max_width - length
        gaps = len(words) - 1

        if last or gaps == 0:
            joined = " ".join(words)
            return joined + " " * (max_width - len(joined))

        base, extra = divmod(spaces, gaps)
        result = []

        for i, word in enumerate(words):
            result.append(word)
            if i < gaps:
                result.append(" " * (base + (1 if i < extra else 0)))

        return "".join(result)

    result = []
    line, length = [], 0

    for word in words:
        if length + len(word) + len(line) > max_width:
            result.append(justify(line, length))
            line, length = [], 0
        line.append(word)
        length += len(word)

    result.append(justify(line, length, last=True))
    return result
```

```rust
impl Solution {
    /// @param words     words to format
    /// @param max_width line width
    /// @return          justified lines
    pub fn full_justify(words: Vec<String>, max_width: i32) -> Vec<String> {
        let max_w = max_width as usize;
        let mut result = Vec::new();
        let mut line: Vec<&str> = Vec::new();
        let mut length = 0;

        for word in &words {
            if length + word.len() + line.len() > max_w {
                result.push(Self::justify(&line, length, max_w, false));
                line.clear();
                length = 0;
            }
            line.push(word);
            length += word.len();
        }
        result.push(Self::justify(&line, length, max_w, true));
        result
    }

    fn justify(words: &[&str], len: usize, max_w: usize, last: bool) -> String {
        let gaps = words.len() - 1;
        if last || gaps == 0 {
            return format!("{:<width$}", words.join(" "), width = max_w);
        }

        let spaces = max_w - len;
        let (base, extra) = (spaces / gaps, spaces % gaps);
        let mut out = String::with_capacity(max_w);

        for (i, w) in words.iter().enumerate() {
            out.push_str(w);
            if i < gaps {
                let pad = base + usize::from(i < extra);
                out.extend(std::iter::repeat(' ').take(pad));
            }
        }

        out
    }
}
```

## Dry Run

**Input:** `words = ["This","is","an","example","of","text","justification."]`, `maxWidth = 16`.

```
pack: "This" (4) -> "is" (4+2+1=7) -> "an" (7+2+2=11) -> "example": 11+7+3=21 > 16 -> emit [This,is,an]
      justify: length=7, spaces=9, gaps=2.  base=4, extra=1.
      "This" + 5 spaces + "is" + 4 spaces + "an" = "This    is    an"

pack: "example"(7) -> "of" (7+2+1=10) -> "text" (10+4+2=16) -> "justification.": 16+14+3 > 16 -> emit
      justify: length=11, spaces=5, gaps=2.  base=2, extra=1.
      "example  of text"

last: "justification." + pad to 16 = "justification.  "
```

The `+ currentLine.size` term in the packing condition accounts for inter-word spaces: it rejects `"example"` on the first line because adding its 7 characters plus the 3 mandatory gaps exceeds 16. The quotient-and-remainder distribution assigns `base` spaces to each gap and distributes the `extra` spaces to the leftmost gaps, while the final line uses single spaces followed by trailing padding.

## Complexity

Let $n$ be the number of input words and $w = \text{maxWidth}$ be the target line width.

**Time.** Each word is inspected once during packing and copied once during line formatting, emitting at most $n$ lines of $w$ characters each:

$$
T(n, w) = O(n \cdot w)
$$

In the worst case where every word occupies its own line, the formatter pads each of the $n$ lines out to width $w$, writing $O(n \cdot w)$ characters in total.

**Space.** The output buffer stores all formatted lines of exact width $w$:

$$
S(n, w) = O(n \cdot w)
$$

The temporary `currentLine` list holds at most $O(w)$ characters at any moment, so the output list dominates memory usage.

## Variants and Follow-Ups

- **Word-wrap and line-breaking family:** Replaces greedy line-packing with dynamic programming to minimize a global raggedness cost (such as the Knuth-Plass algorithm).
- **Design rationale:** The final line is left-justified because no subsequent line follows it to require right-edge alignment, so words are separated by single spaces and padded on the right. Separating `justifyLine` and `justifyLastLine` makes the two formatting rules explicit; merging them under a boolean `last` parameter reduces duplication.
