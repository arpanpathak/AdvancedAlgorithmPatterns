# 8.8 Decode String

> **Source:** [`src/main/kotlin/string/stack/DecodeString.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/stack/DecodeString.kt)
> **Pattern:** Recursion with a shared index (or two explicit stacks) · **Core page**

## The Problem

Given an encoded string such as `"3[a]2[bc]"`, return its decoded string. The encoding rule `k[encoded_string]` specifies that `encoded_string` inside the square brackets is repeated `k` times. Bracketed expressions may be nested arbitrarily, as in `"3[a2[c]]"`.

- Constraints: the input string is well-formed; `k` fits in a 32-bit signed integer; repeat counts satisfy $k \ge 1$.

## Examples

```
Input:  s = "3[a]2[bc]"
Output: "aaabcbc"
Explanation: "3[a]" expands to "aaa" and "2[bc]" expands to "bcbc"; concatenating
  both parts produces "aaabcbc".

Input:  s = "3[a2[c]]"
Output: "accaccacc"
Explanation: The inner "2[c]" expands to "cc", forming "a2[c]" -> "acc". The outer
  multiplier repeats "acc" 3 times to yield "accaccacc".

Input:  s = "2[abc]3[cd]ef"
Output: "abcabccdcdcdef"
Explanation: "2[abc]" -> "abcabc", "3[cd]" -> "cdcdcd", and the trailing literal
  "ef" is appended unchanged, giving "abcabccdcdcdef".
```

<figure>
<img src="../figures/ch08_decode_string.svg" alt="Decode String diagram"/>
</figure>

## Intuition: `k[` Opens a Recursive Subproblem and the Shared Index Acts as the Stack

Consider `s = "3[a2[c]]"`. Reading `3[` opens an outer frame that waits to repeat whatever lies inside the outer brackets three times. Inside that frame, `'a'` appends directly to its buffer, and `2[` opens a nested frame that reads `'c'`, stops at `']'`, and returns `"c"` to its caller. The middle frame appends two copies of `"c"` to form `"acc"`, stops at its own `']'`, and returns `"acc"` to the outer frame, which repeats it three times to produce `"accaccacc"`. By contrast, repeatedly scanning an input of length $n$ to locate the innermost `[` and `]` pair and rewriting the entire string on each expansion degrades to $O(n \cdot M)$ time (where $M$ is the decoded output length) because outer characters are re-copied at every nesting level. Passing substring slices into recursive calls also incurs redundant scans to find matching closing brackets.

The encoded string conforms to a context-free grammar: `string := (digit '[' string ']' | char)*`. Because every `[` introduces an independent sub-expression that terminates at its matching `]`, a single-pass recursive descent parser with a shared read cursor `index` visits every input character once: upon reading a multi-digit multiplier `k`, it skips `[`, recursively decodes the enclosed substring until `s[index] == ']'`, skips `]`, and appends `k` copies to the current frame's buffer.

<div class="callout keyidea">
<span class="label">Key idea</span>

The call stack implicitly stores each enclosing frame's partial `StringBuilder` and multiplier `k`, while a single shared cursor `index` advances monotonically across `s`, guaranteeing that every input character is scanned once in $O(\text{output length})$ total time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Passing `index` by value into recursive calls breaks the single-pass invariant because the caller would re-read characters already consumed by the nested frame. Multi-digit repeat counts (such as `"100[a]"`) must also be accumulated via `k = k * 10 + (digit - '0')` rather than reading a single digit.

</div>

Tracing `s = "3[a2[c]]"` illustrates how the shared cursor advances across nested frames:

| Step | Active Frame | `index` | Input Token | Frame Buffer After Step |
|---|---|---|---|---|
| 1 | Outer (`k = 3`) | `0 -> 2` | `3`, `[` | Recurse into inner frame |
| 2 | Inner 1 (`k = 2`) | `2 -> 3` | `'a'` | `"a"` |
| 3 | Inner 1 (`k = 2`) | `3 -> 5` | `2`, `[` | Recurse into inner frame 2 |
| 4 | Inner 2 | `5 -> 6` | `'c'`, then `']'` | Returns `"c"` |
| 5 | Inner 1 | `6 -> 7` | Skip `']'`, repeat `"c"` x 2 | `"acc"`, then hits `']'`, returns `"acc"` |
| 6 | Outer | `7 -> 8` | Skip `']'`, repeat `"acc"` x 3 | `"accaccacc"` |

Two standard implementations realize this grammar: recursive descent with a shared `index` (the repository implementation), and its iterative counterpart using two explicit stacks (`countStack` and `strStack`). Both execute the identical state transitions.

## Approach 1: Two Explicit Stacks (Iterative)

Maintaining a `countStack` and a `strStack` (pushing both on `[`, popping and repeating on `]`) achieves the same $O(\text{result length})$ time complexity without using call-stack recursion.

## Approach 2: Recursive Descent with a Shared Index (Optimal)

```kotlin
class DecodeString {
    private var index = 0

    /**
     * @param s encoded string
     * @return  decoded string
     */
    fun decodeString(s: String): String {
        val result = StringBuilder()

        while (index < s.length && s[index] != ']') {
            val ch = s[index]
            when {
                !ch.isDigit() -> {                 // plain character: copy it
                    result.append(ch)
                    index++
                }
                else -> {                          // digit: parse k, recurse into the brackets
                    var k = 0
                    while (index < s.length && s[index].isDigit()) {
                        k = k * 10 + (s[index++] - '0')
                    }
                    index++                        // skip '['
                    val nested = decodeString(s)   // recursively decode the inside
                    index++                        // skip ']'

                    repeat(k) { result.append(nested) }
                }
            }
        }
        return result.toString()
    }
}
```

```java
public class DecodeString {
    private int index = 0;

    /**
     * @param s encoded string
     * @return  decoded string
     */
    public String decodeString(String s) {
        StringBuilder result = new StringBuilder();

        while (index < s.length() && s.charAt(index) != ']') {
            char ch = s.charAt(index);
            if (!Character.isDigit(ch)) {            // plain character: copy it
                result.append(ch);
                index++;
            } else {                                 // digit: parse k, recurse into the brackets
                int k = 0;

                while (index < s.length() && Character.isDigit(s.charAt(index))) {
                    k = k * 10 + (s.charAt(index++) - '0');
                }
                index++;                             // skip '['
                String nested = decodeString(s);     // recursively decode the inside
                index++;                             // skip ']'

                result.append(nested.repeat(k));
            }
        }

        return result.toString();
    }
}
```

```cpp
#include <string>

class DecodeString {
    std::string s;
    int i = 0;

    std::string decode() {
        std::string result;

        while (i < (int)s.size() && s[i] != ']') {
            if (!std::isdigit(s[i])) {               // plain character: copy it
                result += s[i++];
            } else {                                 // digit: parse k, recurse into the brackets
                int k = 0;

                while (i < (int)s.size() && std::isdigit(s[i])) k = k * 10 + (s[i++] - '0');
                i++;                                 // skip '['
                std::string nested = decode();       // recursively decode the inside
                i++;                                 // skip ']'

                while (k--) result += nested;
            }
        }

        return result;
    }

public:
    /**
     * @param str encoded string
     * @return    decoded string
     */
    std::string decodeString(std::string str) {
        s = str;
        return decode();
    }
};
```

```python
class DecodeString:
    """@param s: encoded string"""

    def __init__(self):
        self.index = 0

    def decode_string(self, s: str) -> str:
        """@return: decoded string"""
        result = []

        while self.index < len(s) and s[self.index] != "]":
            ch = s[self.index]
            if not ch.isdigit():                 # plain character: copy it
                result.append(ch)
                self.index += 1
            else:                                # digit: parse k, recurse into the brackets
                k = 0

                while self.index < len(s) and s[self.index].isdigit():
                    k = k * 10 + int(s[self.index]); self.index += 1
                self.index += 1                  # skip '['
                nested = self.decode_string(s)   # recursively decode the inside
                self.index += 1                  # skip ']'
                result.append(nested * k)

        return "".join(result)
```

```rust
impl Solution {
    /// @param s encoded string
    /// @return  decoded string
    pub fn decode_string(s: String) -> String {
        let bytes = s.as_bytes();
        let mut i = 0;

        fn decode(bytes: &[u8], i: &mut usize) -> String {
            let mut result = String::new();

            while *i < bytes.len() && bytes[*i] != b']' {
                if !bytes[*i].is_ascii_digit() {
                    result.push(bytes[*i] as char);
                    *i += 1;
                    continue;
                }
                let mut k = 0;

                while *i < bytes.len() && bytes[*i].is_ascii_digit() {
                    k = k * 10 + (bytes[*i] - b'0') as usize;
                    *i += 1;
                }
                *i += 1; // skip '['
                let nested = decode(bytes, i);
                *i += 1; // skip ']'
                result.push_str(&nested.repeat(k));
            }

            result
        }

        decode(bytes, &mut i)
    }
}
```

## Dry Run

**Input:** `s = "3[a2[c]]"`.

```
decodeString():
  index=0: '3' is digit -> k = 3.  index=2 (past '[').  recurse:
    index=2: 'a' -> copy.  result="a".  index=3.
    index=3: '2' is digit -> k=2.  index=5 (past '[').  recurse:
      index=5: 'c' -> copy.  result="c".  index=6.
      index=6: ']' -> stop.  return "c".
    index=6: skip ']' -> index=7.  repeat "c" 2 times -> "acc".  result="a"+"cc"="acc".
    index=7: ']' -> stop.  return "acc".
  index=7: skip ']' -> index=8.  repeat "acc" 3 times -> "accaccacc".

Output: "accaccacc" ✓
```

The call stack mirrors the bracket structure: each `[` enters a new activation frame and each `]` exits it, while the shared index advances the cursor monotonically across all frames. The innermost `"c"` is decoded first and expanded outward according to the nesting hierarchy.

## Complexity

**Time.** Each character in the decoded output is appended once, and each `k`-fold repetition writes `k` copies of its inner string:

$$
T(n) = O(\text{result length})
$$

**Space.** Auxiliary space consists of the recursion stack (bounded by maximum bracket nesting depth) plus the output buffer:

$$
S(n) = O(\text{nesting depth} + \text{result length})
$$

## Variants and Follow-Ups

- **Simplify Path / Remove All Adjacent Duplicates** (`string/stack/`): related stack-based string processing problems, where Decode String represents the nested grammar case.
- **Two-stack iterative version:** uses `countStack` and `strStack` with identical asymptotic complexity and no call-stack recursion.
- **Interview follow-up:** *Why does a shared index succeed where a by-value index fails?* The inner call must advance the same scan cursor; a by-value index would cause the caller to re-scan from the opening bracket upon return. A shared field or mutable reference acts as a single cursor across all activation frames, and each frame's `while` guard (`s[index] != ']'`) transfers control back to the caller at the matching delimiter.
