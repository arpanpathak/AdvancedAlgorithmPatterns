# 10.30 First Letter To Appear Twice

> **Source**: [`src/main/kotlin/bitset/FirstLetterToAppearTwice.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/bitset/FirstLetterToAppearTwice.kt)
> **Pattern**: bitmask duplicate detection · **Core page**

## The Problem

Given a string `s` consisting of lowercase English letters, return the first letter whose second occurrence appears earliest when scanning `s` from left to right. The input is guaranteed to contain at least one repeated letter.

- Constraints: $2 \le n \le 1000$; `s` consists exclusively of lowercase English letters.

## Examples

```
Example 1
Input:  s = "abccbaacz"
Output: "c"
Explanation:
  Scanning left to right: 'a' (index 0), 'b' (index 1), 'c' (index 2) are all new.
  At index 3, 'c' appears for the second time before 'b' (index 4) or 'a' (index 5),
  so 'c' is the first letter to appear twice.

Example 2
Input:  s = "abcdd"
Output: "d"
Explanation:
  Characters 'a', 'b', 'c', and 'd' at indices 0 through 3 are all distinct.
  At index 4, 'd' repeats for the first time, returning "d".
```

<figure>
<img src="../figures/ch10_first_letter_to_appear_twice.svg" alt="First Letter To Appear Twice diagram"/>
</figure>

## Intuition: 26-Bit Membership Bitmask

Trace `s = "abccbaacz"` with a single integer `bits = 0` whose low bits represent `'a'` (bit `0`), `'b'` (bit `1`), and `'c'` (bit `2`). Reading `'a'`, `'b'`, and `'c'` turns on those three bits in sequence (`0001`, `0011`, `0111`). When the next character `'c'` arrives at index `3`, testing bit `2` (`0111 & 0100 != 0`) immediately reveals that `'c'` has already appeared and returns `'c'` in one bitwise operation.

Let $n$ denote the length of `s` and $|\Sigma|$ denote the alphabet size ($26$ for lowercase English letters). A nested-loop baseline that checks, for each index $i$, whether `s[i]` appeared in the prefix `s[0..i-1]` re-scans previously inspected characters repeatedly, incurring $O(n^2)$ comparisons in general (bounded by $O(|\Sigma|^2)$ once a duplicate is forced). Replacing the prefix scan with a `HashSet<Char>` lowers the asymptotic runtime to $O(n)$, but incurs heap allocation, character boxing on managed runtimes, hash evaluation, and bucket probing on every step even though the input alphabet contains only 26 symbols.

Because $|\Sigma| = 26 \le 32$, a single 32-bit integer `bits` suffices to encode the seen-character set $S_i = \{s[0], \dots, s[i - 1]\}$ before index $i$. Mapping each letter `ch` to bit offset $k = \text{ch} - \text{'a'}$ maintains the invariant that bit $k$ of `bits` is $1$ if and only if character `'a' + k` belongs to $S_i$. In the algorithm, each iteration computes `bit = 1 << (ch - 'a')`, returns `ch` immediately if `(bits & bit) != 0`, and otherwise records `ch` with `bits |= bit`:

<div class="callout keyidea">
<span class="label">Key idea</span>

Encoding the seen-character set $S_i \subseteq \{0, \dots, 25\}$ in a single 32-bit integer `bits` reduces membership testing to `(bits & (1 << offset)) != 0` and insertion to `bits |= (1 << offset)`. By the pigeonhole principle, the scan terminates within at most 27 iterations in $O(1)$ space with zero heap allocation.

</div>

<div class="callout warn">
<span class="label">Problem definition and alphabet bounds</span>

The specification asks for the letter whose *second* occurrence appears earliest, not the letter whose *first* occurrence appears earliest. In `"abccbaacz"`, `'a'` appears first at index $0$, yet `'c'` completes its second occurrence at index $3$ ahead of `'b'` (index $4$) and `'a'` (index $5$). In addition, a 32-bit bitmask is valid only when $|\Sigma| \le 32$; broader character sets such as ASCII or Unicode require a 64-bit word, a boolean array, or a hash set.

</div>

```kotlin
var bits = 0

for (ch in s) {
    val bit = 1 shl (ch - 'a')

    if (bits and bit != 0) return ch
    bits = bits or bit
}
return ' '
```

The table below traces the bitmask state progression on `s = "abccbaacz"`:

| Index `i` | `ch` | `offset = ch - 'a'` | `bit = 1 << offset` | `bits & bit != 0` | `bits` after (low 4 bits) | Action |
|---|---|---|---|---|---|---|
| `0` | `'a'` | `0` | `0001` | `false` | `0001` | Record `'a'` |
| `1` | `'b'` | `1` | `0010` | `false` | `0011` | Record `'b'` |
| `2` | `'c'` | `2` | `0100` | `false` | `0111` | Record `'c'` |
| `3` | `'c'` | `2` | `0100` | `true` | `0111` | Return `'c'` |

## Approach 1: Bitmask Duplicate Detection (Optimal)

```kotlin
class FirstLetterToAppearTwice {
    /**
     * @param s input string
     * @return  first repeated letter
     */
    fun repeatedCharacter(s: String): Char {
        var bits = 0

        for (ch in s) {
            val bit = 1 shl (ch - 'a')

            if (bits and bit != 0) return ch
            bits = bits or bit
        }
        return ' '
    }
}
```

```java
public class FirstLetterToAppearTwice {
    /**
     * @param s input string
     * @return  first repeated letter
     */
    public char repeatedCharacter(String s) {
        int bits = 0;

        for (char c : s.toCharArray()) {
            int bit = 1 << (c - 'a');

            if ((bits & bit) != 0) return c;
            bits |= bit;
        }

        return ' ';
    }
}
```

```cpp
#include <string>

class FirstLetterToAppearTwice {
public:
    /**
     * @param s input string
     * @return  first repeated letter
     */
    char repeatedCharacter(std::string s) {
        int bits = 0;

        for (char c : s) {
            int bit = 1 << (c - 'a');

            if (bits & bit) return c;
            bits |= bit;
        }

        return ' ';
    }
};
```

```python
def repeated_character(s: str) -> str:
    """
    @param s: input string
    @return:  first repeated letter
    """
    seen = 0

    for ch in s:
        bit = 1 << (ord(ch) - ord("a"))

        if seen & bit:
            return ch
        seen |= bit

    return " "
```

```rust
impl Solution {
    /// @param s input string
    /// @return  first repeated letter
    pub fn repeated_character(s: String) -> char {
        let mut bits: u32 = 0;

        for c in s.chars() {
            let bit = 1u32 << (c as u32 - 'a' as u32);

            if bits & bit != 0 { return c; }
            bits |= bit;
        }
        ' '
    }
}
```

## Reading the Code: Detailed Walkthrough

```kotlin
var bits = 0
for (ch in s) {
    val bit = 1 shl (ch - 'a')
    if (bits and bit != 0) return ch
    bits = bits or bit
}
return ' '
```

Because the domain contains 26 lowercase English letters and a 32-bit `Int` provides 32 addressable bit positions, the entire membership set fits inside a single machine word without heap allocation or hash-table overhead. Each bit position encodes the Boolean predicate indicating whether its corresponding letter has been observed earlier in the scan.

The offset expression `ch - 'a'` maps each lowercase letter into the contiguous integer range $0$ through $25$, sending `'a'` to $0$, `'b'` to $1$, and `'z'` to $25$. Shifting `1` left by this offset (`1 shl (ch - 'a')`) constructs a one-hot bitmask with a single active bit at the letter's designated slot; for example, `'c'` maps to offset $2$ and yields `1 << 2 = 4` (binary `...000100`).

Membership testing reduces to a single bitwise conjunction: `bits and bit != 0`. The accumulator `bits` maintains the invariant that bit $k$ is set if and only if the $k$-th letter has appeared at an earlier index. If the conjunction is non-zero, the current character is encountering its second occurrence, and the function returns immediately. Otherwise, the bitwise disjunction `bits = bits or bit` records the character's first sighting for all subsequent positions. Compared with a `HashSet<Char>`, the bitmask performs membership queries and insertions in single CPU instructions with zero heap allocation (see [ch16](../ch16-bit-manipulation/pattern-primer.md) for broader bit-manipulation techniques).

Tracing `s = "abccbaacz"`, the first three characters set bit 0 (`'a'`), bit 1 (`'b'`), and bit 2 (`'c'`). At index 3, the second `'c'` tests `bits and (1 << 2)`, which evaluates to non-zero, terminating the scan and returning `'c'`.

## Dry Run

**Input:** `s = "abccbaacz"`.

```
i   ch    offset   bit (low 4)   bits before   bits & bit != 0   bits after   action
0   'a'   0        0001          0000          false             0001         mark 'a'
1   'b'   1        0010          0001          false             0011         mark 'b'
2   'c'   2        0100          0011          false             0111         mark 'c'
3   'c'   2        0100          0111          true              0111         return 'c'
```

## Complexity

**Time.** The algorithm performs a single left-to-right pass over the string, executing constant-time bitwise operations per character (and by the pigeonhole principle, terminates within at most 27 iterations):

$$
T(n) = O(n)
$$

**Space.** State is confined to a single 32-bit integer register:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

**Bitmask versus hash set (interview follow-up).** An interviewer may ask why a bitmask is preferable to a `HashSet<Char>`. Because all 26 lowercase English letters fit comfortably within a 32-bit integer, set membership and insertion reduce to single-cycle bitwise AND and OR instructions with zero dynamic memory allocation and no hashing overhead. If the input alphabet were expanded to arbitrary Unicode characters, a hash set would be required to accommodate the unbounded character domain.
