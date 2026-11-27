# 9.3 Isomorphic Strings

> **Source:** [`src/main/kotlin/string/IsomorphicString.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/IsomorphicString.kt)
> **Pattern:** pattern encoding · **Core page**

## The Problem

Given two strings `s` and `t` of equal length, return `true` if they are **isomorphic**: there exists a bijective (one-to-one) character substitution that transforms `s` into `t`, such that every occurrence of a character maps to the same target character and no two distinct characters map to the same target.

- Constraints: $1 \le n \le 5 \times 10^4$; printable ASCII characters.

## Examples

```
Input:  s = "egg", t = "add"
Output: true
Explanation: Mapping 'e' -> 'a' and 'g' -> 'd' is one-to-one and transforms "egg" into "add" consistently at every index.
```

```
Input:  s = "foo", t = "bar"
Output: false
Explanation: Index 0 maps 'f' -> 'b'. Index 1 maps 'o' -> 'a'.
             At index 2, 'o' would need to map to 'r', contradicting 'o' -> 'a'.
```

```
Input:  s = "ab", t = "aa"
Output: false
Explanation: Index 0 maps 'a' -> 'a'. At index 1, 'b' cannot also map to 'a' because two distinct characters in s may not share the same target in t.
```

<figure>
<img src="../figures/ch09_isomorphic_strings.svg" alt="Isomorphic Strings diagram"/>
</figure>

## Intuition: Canonical First-Occurrence Encoding

Strip away the specific letters of `s` and `t` and label each distinct character by the sequential ID of its first appearance (`0` for the first new letter, `1` for the second, and so on). Under this numbering, `s = "egg"` becomes `0 1 1` (`'e' -> 0`, `'g' -> 1`) and `t = "add"` also becomes `0 1 1`, confirming that they share the exact same repetition pattern. By contrast, `s = "foo"` encodes to `0 1 1` while `t = "bar"` encodes to `0 1 2`, and `s = "ab"` encodes to `0 1` while `t = "aa"` encodes to `0 0`. Comparing these two canonical ID sequences enforces one-to-one mapping in both directions at once.

Let $n = |s| = |t|$ be the shared length of both strings. A one-way baseline records `mapST[s[i]] = t[i]` and verifies that repeated characters in `s` always map to the same character in `t`. This check fails on pairs such as `s = "ab"` and `t = "aa"`, where both `'a' -> 'a'` and `'b' -> 'a'` satisfy single-valuedness yet violate injectivity because two distinct source characters collide on `'a'`. Conversely, checking every pair of character indices $(i, j)$ in $\{0, \dots, n - 1\}$ directly for $s[i] = s[j] \iff t[i] = t[j]$ costs $O(n^2)$ time, which reaches $2.5 \times 10^9$ comparisons for $n = 5 \times 10^4$.

The structural invariant that resolves both issues in linear time is that two equal-length strings `s` and `t` are isomorphic if and only if they induce the exact same equivalence partition of index positions $\{0, \dots, n - 1\}$: for every pair of indices $(i, j)$, $s[i] = s[j] \iff t[i] = t[j]$. In the algorithm, `encode()` replaces each character with its first-seen integer ID from `map`, converting that pairwise equivalence condition into a single $O(n)$ comparison `encode(s) == encode(t)`. This applies the [encode-then-equate](pattern-primer.md) pattern.

<div class="callout keyidea">
<span class="label">Key idea</span>

Assigning each distinct character the sequential ID of its first occurrence maps a string to the canonical form of its repetition partition. Two strings admit a bijective character substitution if and only if their canonical first-occurrence encodings are identical.

</div>

An alternative single-pass method maintains two synchronized maps (`mapST` and `mapTS`) to verify consistency in both directions. The encoding method instead builds one canonical representation per string using a single map per call.

<div class="callout warn">
<span class="label">Warning</span>

When serializing integer codes into a string, a delimiter between codes is mandatory. Without a separator, code `1` followed by code `2` and the single code `12` both produce `"12"`, causing false positives whenever a string contains more than 10 distinct ASCII characters. Append a space delimiter (`"0 1 1 "`) or compare integer sequences directly.

</div>

The following table traces the first-occurrence encoding of `s = "paper"` and `t = "title"` side by side:

| Index `i` | `s[i]` | `encode(s)` ID | `t[i]` | `encode(t)` ID | Encoded prefixes equal |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | `'p'` (new) | `0` | `'t'` (new) | `0` | `"0"` == `"0"` |
| 1 | `'a'` (new) | `1` | `'i'` (new) | `1` | `"0 1"` == `"0 1"` |
| 2 | `'p'` (seen) | `0` | `'t'` (seen) | `0` | `"0 1 0"` == `"0 1 0"` |
| 3 | `'e'` (new) | `2` | `'l'` (new) | `2` | `"0 1 0 2"` == `"0 1 0 2"` |
| 4 | `'r'` (new) | `3` | `'e'` (new) | `3` | `"0 1 0 2 3"` == `"0 1 0 2 3"` |

## Approach 1: Two Synchronized Maps (Single Pass)

Checking and updating `mapS[s[i]] = t[i]` alongside `mapT[t[i]] = s[i]` runs in $O(n)$ time and verifies both directions of the bijection simultaneously. Canonical encoding captures the same equivalence relation by transforming each string independently before comparing.

## Approach 2: First-Occurrence Encoding (Optimal)

```kotlin
class IsomorphicString {
    /**
     * @param s input string
     * @return  first-occurrence encoding, e.g. "egg" -> "0 1 1 "
     */
    fun encode(s: String): String {
        val map = mutableMapOf<Char, Int>()
        val sb = StringBuilder()
        var code = 0

        for (c in s) {
            if (c !in map) map[c] = code++      // first sighting gets a fresh code
            sb.append(map[c]).append(" ")       // every later sighting reuses it
        }
        return sb.toString()
    }

    /**
     * @param s first string
     * @param t second string
     * @return  true iff the strings have identical substitution patterns
     */
    fun isIsomorphic(s: String, t: String): Boolean {
        return encode(s) == encode(t)
    }
}
```

```java
import java.util.*;

public class IsomorphicStrings {
    /** @param s input string */
    private String encode(String s) {
        Map<Character, Integer> map = new HashMap<>();
        StringBuilder sb = new StringBuilder();
        int code = 0;

        for (char c : s.toCharArray()) {
            if (!map.containsKey(c)) map.put(c, code++);   // first sighting gets a fresh code
            sb.append(map.get(c)).append(' ');
        }

        return sb.toString();
    }

    /**
     * @param s first string
     * @param t second string
     * @return  true iff the strings have identical substitution patterns
     */
    public boolean isIsomorphic(String s, String t) {
        return encode(s).equals(encode(t));
    }
}
```

```cpp
#include <string>
#include <unordered_map>

class IsomorphicStrings {
    /** @param s input string */
    std::string encode(const std::string& s) {
        std::unordered_map<char, int> map;
        std::string out;
        int code = 0;

        for (char c : s) {
            if (!map.count(c)) map[c] = code++;            // first sighting gets a fresh code
            out += std::to_string(map[c]) + " ";
        }

        return out;
    }

public:
    /**
     * @param s first string
     * @param t second string
     * @return  true iff the strings have identical substitution patterns
     */
    bool isIsomorphic(std::string s, std::string t) {
        return encode(s) == encode(t);
    }
};
```

```python
def is_isomorphic(s: str, t: str) -> bool:
    """
    @param s: first string
    @param t: second string
    @return:  true iff the strings have identical substitution patterns
    """

    def encode(x: str) -> str:
        first = {}
        parts = []

        for c in x:
            if c not in first:
                first[c] = len(first)      # first sighting gets a fresh code
            parts.append(str(first[c]))

        return " ".join(parts)

    return encode(s) == encode(t)
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param s first string
    /// @param t second string
    /// @return  true iff the strings have identical substitution patterns
    pub fn is_isomorphic(s: String, t: String) -> bool {
        fn encode(x: &str) -> Vec<usize> {
            let mut first = HashMap::new();
            x.chars()
                .map(|c| {
                    let next = first.len();
                    *first.entry(c).or_insert(next)
                })
                .collect()
        }
        encode(&s) == encode(&t)
    }
}
```

## Dry Run

**Input:** `s = "paper"`, `t = "title"`.

```
encode("paper"):
  'p' new -> code 0.  encode so far: "0"
  'a' new -> code 1.                     "0 1"
  'p' seen -> code 0.                    "0 1 0"
  'e' new -> code 2.                     "0 1 0 2"
  'r' new -> code 3.                     "0 1 0 2 3"
  -> "0 1 0 2 3"

encode("title"):
  't' new -> 0.                          "0"
  'i' new -> 1.                          "0 1"
  't' seen -> 0.                         "0 1 0"
  'l' new -> 2.                          "0 1 0 2"
  'e' new -> 3.                          "0 1 0 2 3"
  -> "0 1 0 2 3"

Encodings equal -> true ✓   (the pattern "a b a c d" matches "a b a c d")
```

For the negative example `s = "ab"` and `t = "aa"`, the encodings `"0 1"` and `"0 0"` differ. Because distinct characters in `s` receive distinct first-occurrence codes, equality of the encoded sequences enforces the bijection structurally.

## Complexity

Let $n = |s| = |t|$ be the length of each string and $\Sigma$ be the alphabet size (at most 128 for printable ASCII).

**Time.** Each call to `encode()` performs one linear pass over $n$ characters with $O(1)$ average-case map lookups, followed by an $O(n)$ comparison of the two encodings:

$$
T(n) = O(n)
$$

**Space.** Each hash map stores at most $\Sigma$ distinct character-to-ID entries, while the serialized encoded strings occupy $O(n)$ space:

$$
S(n) = O(\Sigma) \subseteq O(n)
$$

## Variants and Follow-Ups

- **Word Pattern:** applies the same isomorphism check with words as tokens (for example, `"abba"` versus `["dog", "cat", "cat", "dog"]`) by encoding both sequences and comparing them.
- **Valid Anagram** ([9.1](valid-anagram.md)): anagrams ignore character order while preserving character counts, whereas isomorphism preserves positional repetition structure while allowing bijective relabeling.
- **Find And Replace Pattern and Word Square** ([`src/main/kotlin/string/backtracking/WordSquare.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/backtracking/WordSquare.kt)): groups words by their canonical pattern encoding as a hash key, mirroring the frequency-vector grouping in [9.2](group-anagrams.md).
- **Analysis question:** *Why is one map per string sufficient?* A single map per string captures that string's internal repetition structure. Two strings are isomorphic if and only if their repetition structures are identical, so comparing the two canonical encodings verifies the existence of a bijection without explicitly materializing the mapping between `s` and `t`.
