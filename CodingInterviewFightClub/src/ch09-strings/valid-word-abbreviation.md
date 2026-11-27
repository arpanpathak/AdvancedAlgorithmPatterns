# 9.32 Valid Word Abbreviation

> **Source**: [`src/main/kotlin/string/ValidWordAbbreviation.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ValidWordAbbreviation.kt)
> **Pattern**: two-pointer expansion · **Core page**

## The Problem

Given a non-empty string `word` and an abbreviation string `abbr`, determine whether `abbr` is a valid abbreviation of `word`. A valid abbreviation replaces any number of non-adjacent, non-empty substrings of `word` with their respective lengths written in base 10 without leading zeros.

- Constraints: $1 \le \text{word.length} \le 100$; $1 \le \text{abbr.length} \le 100$; `word` consists of lowercase English letters, and `abbr` consists of lowercase English letters and digits.

## Examples

```
Input:  word = "internationalization", abbr = "i12iz4n"
Output: true
Explanation: Expanding abbr against word (length 20):
             - 'i'  matches word[0] = 'i'
             - "12" skips 12 characters ("nternational", indices 1..12)
             - "iz" matches word[13..14] = "iz"
             - "4"  skips 4 characters ("atio", indices 15..18)
             - 'n'  matches word[19] = 'n'
             Both pointers reach the end simultaneously (1 + 12 + 2 + 4 + 1 = 20).
```

```
Input:  word = "apple", abbr = "a2e"
Output: false
Explanation: 'a' matches word[0] = 'a', and "2" skips 2 characters ("pp", indices 1..2).
             The next character 'e' in abbr is compared against word[3] = 'l', which mismatches
             (valid length-5 abbreviation would be "a3e").
```

<figure>
<img src="../figures/ch09_valid_word_abbreviation.svg" alt="Valid Word Abbreviation diagram"/>
</figure>

## Intuition: Synchronized Two-Pointer Expansion

Walk through `word = "internationalization"` alongside `abbr = "i12iz4n"`. Starting at the front of both strings, `'i'` matches `word[0]`, the digit run `"12"` jumps the word cursor forward by $12$ characters over `"nternational"` to index `13` (`'i'`), `'i'` and `'z'` match `word[13]` and `word[14]`, `'4'` jumps over `"atio"` to index `19`, and `'n'` matches `word[19]`. Both cursors land at the exact ends of their strings. By contrast, on `word = "apple"` and `abbr = "a2e"`, `'a'` matches `word[0]`, `'2'` jumps over `"pp"` to `word[3] = 'l'`, and `'e'` mismatches `'l'`, returning `false`.

A wildcard-expansion baseline expands `abbr` into an explicit pattern string by replacing each decimal skip count $k$ with $k$ placeholder characters and comparing the expanded buffer against `word` index by index. Beyond allocating $\Theta(|\text{word}|)$ auxiliary memory (where $|\text{word}|$ is the length of `word`), an adversarial abbreviation such as `"999999999"` encodes a skip length far exceeding `word.length`, triggering massive unnecessary allocation before a length mismatch is detected.

Validating an abbreviation does not require materializing an expanded string; instead, two indices `i` (into `word`) and `j` (into `abbr`) walk forward in lockstep while maintaining the prefix-alignment invariant that `abbr[0..j)` is a valid abbreviation of `word[0..i)`. Whenever `abbr[j]` is a lowercase letter, it must match `word[i]` directly, and both pointers advance by one. Whenever `abbr[j]` is a decimal digit, the algorithm first checks for an illegal leading zero (`abbr[j] == '0'`) and immediately rejects if found; otherwise, it parses the entire maximal run of consecutive digits into an integer skip count `count` and advances `i` by `count`. After the loop terminates, `abbr` is valid if and only if both pointers have reached the exact end of their respective strings (`i == word.length && j == abbr.length`), which simultaneously detects both skip overshoots (`i > word.length`) and unconsumed trailing characters.

```kotlin
var i = 0
var j = 0

while (i < word.length && j < abbr.length) {
    if (abbr[j].isDigit()) {
        if (abbr[j] == '0') return false

        var count = 0
        while (j < abbr.length && abbr[j].isDigit()) {
            count = count * 10 + (abbr[j] - '0')
            j++
        }
        i += count
    } else {
        if (word[i] != abbr[j]) return false
        i++
        j++
    }
}
return i == word.length && j == abbr.length
```

<div class="callout keyidea">
<span class="label">Key idea</span>

The two cursors maintain the invariant that `abbr[0..j)` validly abbreviates `word[0..i)`. Checking `i == word.length && j == abbr.length` upon loop exit simultaneously rejects skip overshoots (`i > word.length`), incomplete coverage of `word` (`i < word.length`), and unconsumed trailing tokens in `abbr` (`j < abbr.length`) in $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Leading zeros (`abbr[j] == '0'` at the start of any digit run) must be rejected immediately because the specification forbids both empty-substring replacements (`"a0b"`) and zero-padded counts (`"a02"`). In addition, consecutive digits form a single base-10 skip length (`"12"` skips $12$ characters rather than $1$ followed by $2$); when `abbr` is not length-capped to small values, capping `count` against `word.length - i` prevents signed 32-bit overflow.

</div>

Tracing `word = "internationalization"` (length $20$) against `abbr = "i12iz4n"` (length $7$) shows each synchronized cursor advance:

| Step | `(i, j)` before | Token in `abbr` | Operation | `(i, j)` after |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `(0, 0)` | `'i'` | Match `word[0] == 'i'` | `(1, 1)` |
| 2 | `(1, 1)` | `"12"` | Parse `count = 12`; `i += 12` | `(13, 3)` |
| 3 | `(13, 3)` | `'i'` | Match `word[13] == 'i'` | `(14, 4)` |
| 4 | `(14, 4)` | `'z'` | Match `word[14] == 'z'` | `(15, 5)` |
| 5 | `(15, 5)` | `"4"` | Parse `count = 4`; `i += 4` | `(19, 6)` |
| 6 | `(19, 6)` | `'n'` | Match `word[19] == 'n'` | `(20, 7)` $\to$ `true` |

## Approach 1: Two-Pointer Expansion (Optimal Reference Implementation)

The reference implementation performs the synchronized traversal in a single pass with constant auxiliary memory. Multi-digit skip lengths are accumulated iteratively via `count = count * 10 + (abbr[j] - '0')`, avoiding substring slicing or exception-prone integer parsing.

```kotlin
class ValidWordAbbreviation {
    /**
     * @param word full word
     * @param abbr abbreviation
     * @return     true iff valid
     */
    fun validWordAbbreviation(word: String, abbr: String): Boolean {
        var i = 0
        var j = 0

        while (i < word.length && j < abbr.length) {
            if (abbr[j].isDigit()) {
                if (abbr[j] == '0') return false

                var count = 0
                while (j < abbr.length && abbr[j].isDigit()) {
                    count = count * 10 + (abbr[j] - '0')
                    j++
                }
                i += count
            } else {
                if (word[i] != abbr[j]) return false
                i++
                j++
            }
        }
        return i == word.length && j == abbr.length
    }
}
```

```java
public class ValidWordAbbreviation {
    /**
     * @param word full word
     * @param abbr abbreviation
     * @return     true iff valid
     */
    public boolean validWordAbbreviation(String word, String abbr) {
        int i = 0, j = 0;

        while (i < word.length() && j < abbr.length()) {
            if (Character.isDigit(abbr.charAt(j))) {
                if (abbr.charAt(j) == '0') return false;

                int count = 0;

                while (j < abbr.length() && Character.isDigit(abbr.charAt(j))) {
                    count = count * 10 + (abbr.charAt(j) - '0');
                    j++;
                }
                i += count;
            } else {
                if (word.charAt(i) != abbr.charAt(j)) return false;
                i++;
                j++;
            }
        }

        return i == word.length() && j == abbr.length();
    }
}
```

```cpp
#include <string>
#include <cctype>

class ValidWordAbbreviation {
public:
    /**
     * @param word full word
     * @param abbr abbreviation
     * @return     true iff valid
     */
    bool validWordAbbreviation(std::string word, std::string abbr) {
        int i = 0, j = 0;

        while (i < (int)word.size() && j < (int)abbr.size()) {
            if (std::isdigit(abbr[j])) {
                if (abbr[j] == '0') return false;

                int count = 0;

                while (j < (int)abbr.size() && std::isdigit(abbr[j])) {
                    count = count * 10 + (abbr[j] - '0');
                    j++;
                }
                i += count;
            } else {
                if (word[i] != abbr[j]) return false;
                i++;
                j++;
            }
        }

        return i == (int)word.size() && j == (int)abbr.size();
    }
};
```

```python
def valid_word_abbreviation(word: str, abbr: str) -> bool:
    """
    @param word: full word
    @param abbr: abbreviation
    @return:     true iff valid
    """
    i = j = 0

    while i < len(word) and j < len(abbr):
        if abbr[j].isdigit():
            if abbr[j] == "0":
                return False

            count = 0

            while j < len(abbr) and abbr[j].isdigit():
                count = count * 10 + int(abbr[j])
                j += 1
            i += count
        else:
            if word[i] != abbr[j]:
                return False
            i += 1
            j += 1

    return i == len(word) and j == len(abbr)
```

```rust
impl Solution {
    /// @param word full word
    /// @param abbr abbreviation
    /// @return     true iff valid
    pub fn valid_word_abbreviation(word: String, abbr: String) -> bool {
        let w: Vec<char> = word.chars().collect();
        let a: Vec<char> = abbr.chars().collect();
        let (mut i, mut j) = (0, 0);

        while i < w.len() && j < a.len() {
            if a[j].is_ascii_digit() {
                if a[j] == '0' { return false; }

                let mut count = 0;

                while j < a.len() && a[j].is_ascii_digit() {
                    count = count * 10 + a[j] as i32 - '0' as i32;
                    j += 1;
                }
                i += count as usize;
            } else {
                if w[i] != a[j] { return false; }
                i += 1;
                j += 1;
            }
        }
        i == w.len() && j == a.len()
    }
}
```

## Dry run

**Input:** `word = "internationalization", abbr = "i12iz4n"`.

```
i: match i.  12: i += 12.  i: match.  z: mismatch?  word[1+12]= 'i'? 
"internationalization": i(0) + 12 = position 13 = 'i'?  i12iz4n: i, skip 12, i, z, skip 4, n.
word: i-n-t-e-r-n-a-t-i-o-n-a-l-i-z-a-t-i-o-n (20).  i(0), skip 12 -> 13='i', skip... 
word[13]='i' match 'i'.  'z': word[14]='z' ✓.  skip 4 -> 18, 'n': word[18]='n' ✓.
Output: true ✓
```

Walking through the 20-character word (`"internationalization"`) with `i = 0` and `j = 0`: `'i'` matches `word[0]`, advancing `i` to `1` and `j` to `1`. The digit run `"12"` parses to `count = 12`, advancing `i` to `13` (`word[13] == 'i'`) and `j` to `3`. Next, `'i'` matches `word[13]` (`i = 14`, `j = 4`) and `'z'` matches `word[14]` (`i = 15`, `j = 5`). The digit `'4'` advances `i` to `19` (`word[19] == 'n'`) and `j` to `6`. Finally, `'n'` matches `word[19]`, leaving `i == 20 == word.length` and `j == 7 == abbr.length`, so the function returns `true`.

## Complexity

Let $n = |\text{word}| + |\text{abbr}|$ denote the combined length of `word` and `abbr`.

**Time.** Each character of `abbr` is processed once and pointer `i` advances monotonically across `word`:

$$
T(n) = O(n)
$$

Neither pointer ever moves backward, so total work is linear in the combined input length.

**Space.** Only constant-size scalar variables (`i`, `j`, and `count`) are allocated:

$$
S(n) = O(1)
$$

No expanded buffer or sliced substring is created.

## Variants & follow-ups

A common interview follow-up asks why leading zeros must be explicitly rejected. Allowing a leading zero permits both zero-length replacements (such as `"a0b"`, which encodes an empty substring) and non-canonical representations of the same skip count (such as `"a02"` versus `"a2"`). Checking `abbr[j] == '0'` at the start of every digit run enforces the canonical specification and prevents ambiguous abbreviations. Note also that multi-digit counts require iterative decimal accumulation so that `"12"` skips twelve characters rather than one followed by two adjacent skips.
