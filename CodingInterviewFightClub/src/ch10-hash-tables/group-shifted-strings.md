# 10.17 Group Shifted Strings

> **Source:** [`src/main/kotlin/string/hashtable/GroupShiftedStrings.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/hashtable/GroupShiftedStrings.kt)
> **Pattern:** gap-sequence keys · **Core page**

## The Problem

Given an array `strings` of lowercase English strings, partition the collection into groups such that all strings within a group are **circular shifts** of one another. A string $s$ can be shifted by advancing every character by the same uniform offset modulo $26$, wrapping `'z'` back to `'a'`. The groups and the strings within each group may be returned in any order.

- Constraints: $1 \le \text{strings.length} \le 200$; $1 \le \text{strings}[i].\text{length} \le 100$; every string consists solely of lowercase English letters.

## Examples

```
Example 1
Input:  strings = ["abc", "bcd", "acef", "xyz", "az", "ba", "a", "z"]
Output: [["abc", "bcd", "xyz"], ["acef"], ["az", "ba"], ["a", "z"]]
Explanation:
  Adjacent forward gaps (mod 26):
  "abc" -> (1, 1), "bcd" -> (1, 1), "xyz" -> (1, 1)  => same group ["abc", "bcd", "xyz"].
  "acef" -> (2, 2, 1)                                => unique group ["acef"].
  "az" -> (25), "ba" -> ((-1 + 26) % 26) = (25)      => same group ["az", "ba"].
  "a" -> (), "z" -> ()                               => all length-1 strings form ["a", "z"].

Example 2
Input:  strings = ["za", "ab", "cd", "y"]
Output: [["za", "ab", "cd"], ["y"]]
Explanation:
  "za" has gap ('a' - 'z' + 26) % 26 = 1, matching "ab" (gap 1) and "cd" (gap 1).
  "y" has length 1 (empty gap tuple) and forms its own group ["y"].
```

<figure>
<img src="../figures/ch10_group_shifted_strings.svg" alt="Group Shifted Strings diagram"/>
</figure>

## Intuition: The Shift-Class Key Is the Sequence of Gaps

Consider `strings = ["abc", "bcd", "xyz", "az", "ba"]` and measure the forward step between adjacent letters on the 26-letter alphabet circle. In `"abc"`, `'b' - 'a' = 1` and `'c' - 'b' = 1`, producing the gap sequence `(1, 1)`; both `"bcd"` and `"xyz"` produce the exact same `(1, 1)` and land in the same hash bucket. Across the `'z'`-to-`'a'` wrap-around, `"az"` steps forward by `'z' - 'a' = 25`, while `"ba"` steps forward by `('a' - 'b' + 26) % 26 = 25`, placing both in bucket `(25)`.

A pairwise-comparison baseline tests each incoming string against a representative from every previously created group, checking whether all character positions differ by a constant offset modulo $26$. Across $n$ strings of maximum length $L$, when all $n$ strings belong to distinct shift classes, this quadratic baseline performs $\Theta(n^2 \cdot L)$ character inspections because it treats equivalence as a pairwise test rather than computing a canonical class representative in $O(L)$ time.

Formalizing circular shifts proves why adjacent differences are exact. Let $s$ be a string of length $|s|$, let $i$ index adjacent positions ($1 \le i < |s|$), and let $T_c$ denote a uniform circular shift that adds a constant offset $c \pmod{26}$ to every character of $s$. Because $c$ cancels in every adjacent difference:

$$(s[i] + c) - (s[i - 1] + c) \equiv s[i] - s[i - 1] \pmod{26}$$

Conversely, any two equal-length strings $s_1$ and $s_2$ with identical modular gap sequences differ at every index by the exact same constant offset $(s_2[0] - s_1[0] + 26) \bmod 26$. In the algorithm, this invariance-and-completeness property means that computing the normalized adjacent-difference key in one $O(|s|)$ pass routes every shifted copy directly into the same hash bucket without comparing against prior strings:

<div class="callout keyidea">
<span class="label">Key idea</span>

The adjacent-difference vector $g(s)_i = (s[i] - s[i - 1] + 26) \bmod 26$ for $1 \le i < |s|$ is both invariant under uniform circular shifts and complete across equal-length strings. Mapping each string directly to its canonical key $g(s)$ partitions all $n$ strings into shift-equivalence classes in $O(n \cdot L)$ expected time.

</div>

<div class="callout warn">
<span class="label">Negative remainder and delimiter traps</span>

Two implementation pitfalls corrupt gap-sequence keys. First, in Kotlin, Java, C++, and Rust, the remainder operator `%` preserves the sign of the dividend, so wrap-around differences such as `'a' - 'b' = -1` must be normalized as `(diff + 26) % 26` rather than `diff % 26`. Second, concatenating multi-digit gaps into a string without a delimiter causes collisions between distinct sequences such as $(1, 1)$ and $(11)$; keys must either append an explicit separator (`'#'`) or use structured sequence types (`tuple`, `Vec<i32>`).

</div>

```kotlin
private fun getKey(str: String): String = buildString {
    for (i in 1 until str.length) {
        append(((str[i] - str[i - 1] + 26) % 26).toString())
    }
}
// "abc" -> "11", "bcd" -> "11", "az" -> "25", "ba" -> "25"
```

Adding $26$ prior to taking the remainder modulo $26$ handles negative ASCII differences cleanly. In languages such as Kotlin, Java, and C++, the `%` operator preserves the sign of the dividend; for example, in `"za"`, `'a' - 'z'` evaluates to $-25$, so `(-25 + 26) % 26` normalizes the circular forward distance to $1$. This modular normalization ensures that the canonical key is exact across the alphabet boundary, extending the canonical-key paradigm of [9.2](../ch09-strings/group-anagrams.md) from character-frequency vectors to differential gap sequences. Note also that concatenating multi-digit gaps without a delimiter (as in the compact Kotlin helper) can theoretically collide between sequences such as $(1, 1)$ and $(11)$ in general inputs, which is why the Java and C++ variants append a `'#'` separator and the Python and Rust implementations key directly on structured tuples or vectors of integers.

Grouping by the gap sequence works because a uniform shift alters the absolute starting character of a string while leaving all internal adjacent intervals untouched. Consequently, the gap sequence serves as a complete invariant for shift-equivalence classes. Inserting each string via `computeIfAbsent(key) { mutableListOf() }.add(str)` partitions the input into its equivalence classes in a single linear pass, mirroring the grouping pattern established in [9.2](../ch09-strings/group-anagrams.md).

The table below traces key extraction and group construction on `strings = ["abc", "bcd", "acef", "xyz", "az", "ba", "a", "z"]`:

| String `s` | Length | Adjacent modular gaps `(s[i] - s[i-1] + 26) % 26` | Canonical key | Group members after insert |
|---|---|---|---|---|
| `"abc"` | `3` | `(1, 1)` | `(1, 1)` | `["abc"]` |
| `"bcd"` | `3` | `(1, 1)` | `(1, 1)` | `["abc", "bcd"]` |
| `"acef"` | `4` | `(2, 2, 1)` | `(2, 2, 1)` | `["acef"]` |
| `"xyz"` | `3` | `(1, 1)` | `(1, 1)` | `["abc", "bcd", "xyz"]` |
| `"az"` | `2` | `(25)` | `(25)` | `["az"]` |
| `"ba"` | `2` | `((-1 + 26) % 26) = (25)` | `(25)` | `["az", "ba"]` |
| `"a"` | `1` | `()` | `()` | `["a"]` |
| `"z"` | `1` | `()` | `()` | `["a", "z"]` |

## Approach 1: Pairwise Shift Comparison ($O(n^2 \cdot L)$)

A direct baseline compares each unassigned string against representative members of existing groups, checking whether the character-by-character modular offset between the two strings is constant across all indices. While this approach is correct and requires no canonical key serialization, comparing every pair of strings incurs $O(n^2 \cdot L)$ time in the worst case when all strings fall into distinct shift classes.

## Approach 2: Gap-Sequence Keys (Optimal)

```kotlin
class GroupShiftedStrings {
    /**
     * @param strings input strings
     * @return        groups of shift-equivalent strings
     */
    fun groupStrings(strings: Array<String>): List<List<String>> {
        val map = mutableMapOf<String, MutableList<String>>()

        for (str in strings) {
            val key = getKey(str)
            map.computeIfAbsent(key) { mutableListOf() }.add(str)
        }
        return map.values.toList()
    }

    private fun getKey(str: String): String = buildString {
        for (i in 1 until str.length) {
            append(((str[i] - str[i - 1] + 26) % 26).toString())
        }
    }
}
```

```java
import java.util.*;

public class GroupShiftedStrings {
    /**
     * @param strings input strings
     * @return        groups of shift-equivalent strings
     */
    public List<List<String>> groupStrings(String[] strings) {
        Map<String, List<String>> map = new HashMap<>();

        for (String s : strings) {
            String key = getKey(s);
            map.computeIfAbsent(key, k -> new ArrayList<>()).add(s);
        }

        return new ArrayList<>(map.values());
    }

    private String getKey(String s) {
        StringBuilder sb = new StringBuilder();

        for (int i = 1; i < s.length(); i++) {
            int gap = (s.charAt(i) - s.charAt(i - 1) + 26) % 26;
            sb.append(gap).append('#');
        }

        return sb.toString();
    }
}
```

```cpp
#include <string>
#include <unordered_map>
#include <vector>

class GroupShiftedStrings {
    std::string key(const std::string& s) {
        std::string k;

        for (int i = 1; i < (int)s.size(); i++) {
            int gap = (s[i] - s[i - 1] + 26) % 26;
            k += std::to_string(gap) + "#";
        }

        return k;
    }

public:
    /**
     * @param strings input strings
     * @return        groups of shift-equivalent strings
     */
    std::vector<std::vector<std::string>> groupStrings(std::vector<std::string>& strings) {
        std::unordered_map<std::string, std::vector<std::string>> map;

        for (const std::string& s : strings) {
            map[key(s)].push_back(s);
        }

        std::vector<std::vector<std::string>> result;

        for (auto& [_, group] : map) result.push_back(group);
        return result;
    }
};
```

```python
def group_strings(strings: list[str]) -> list[list[str]]:
    """
    @param strings: input strings
    @return:        groups of shift-equivalent strings
    """
    groups = {}

    for s in strings:
        gaps = tuple((ord(s[i]) - ord(s[i - 1])) % 26 for i in range(1, len(s)))
        groups.setdefault(gaps, []).append(s)

    return list(groups.values())
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param strings input strings
    /// @return        groups of shift-equivalent strings
    pub fn group_strings(strings: Vec<String>) -> Vec<Vec<String>> {
        let mut groups: HashMap<Vec<i32>, Vec<String>> = HashMap::new();

        for s in strings {
            let bytes = s.as_bytes();
            let gaps: Vec<i32> = (1..bytes.len())
                .map(|i| ((bytes[i] as i32 - bytes[i - 1] as i32) % 26 + 26) % 26)
                .collect();
            groups.entry(gaps).or_default().push(s);
        }

        groups.into_values().collect()
    }
}
```

## Dry run

**Input:** `strings = ["abc","bcd","acef","xyz","az","ba","a","z"]`.

```
"abc": gaps (1,1).   "bcd": (1,1).   "xyz": (1,1).   -> group key (1,1): [abc, bcd, xyz]
"acef": gaps (2,2,1). -> alone
"az": (25).  "ba": ('a'-'b' = -1, +26 -> 25).  -> group (25): [az, ba]
"a": empty gaps.  "z": empty gaps.  -> group (): [a, z]

Output: [[abc,bcd,xyz],[acef],[az,ba],[a,z]] ✓
```

The modular wrap-around (`% 26`) enforces shift invariance across the alphabet boundary: `"az"` and `"ba"` both have a forward circular step of $25$, the former directly via `'z' - 'a' = 25` and the latter via `('a' - 'b' + 26) % 26 = 25`. Single-character strings such as `"a"` and `"z"` have zero adjacent pairs and thus share the empty gap sequence, which correctly places all single-character strings into one group since every single character can be shifted into any other. Because a string of length $L$ produces exactly $L - 1$ gaps, the length of the gap sequence implicitly encodes the string length, so no separate length prefix is required when gaps are delimited or stored as tuples.

## Complexity

**Time Complexity.** Computing the canonical gap key examines each character of each string once, and hash table insertion takes $O(L)$ expected time to hash the key of length $O(L)$, yielding linear total time in the combined input size:

$$
T(n, L) = O(n \cdot L)
$$

**Space Complexity.** The hash map stores every input string and its associated canonical key, requiring memory proportional to the total number of characters across all strings:

$$
S(n, L) = O(n \cdot L)
$$

## Variants & Follow-Ups

**Group Anagrams ([9.2](../ch09-strings/group-anagrams.md)).** Group Anagrams applies the identical canonical-key partitioning architecture, substituting order-independent character frequency vectors in place of order-dependent modular gap sequences. Both problems reduce equivalence-class partitioning to finding a computable function $f(s)$ such that $s_1 \sim s_2 \iff f(s_1) = f(s_2)$.

**Why Gaps Define the Shift Class Without Identifying the String.** A frequent conceptual follow-up asks why the gap sequence suffices as a canonical key even though it discards the original string's starting character. Because a uniform circular shift adds the same offset $c \pmod{26}$ to every character, the gap sequence is *invariant* under shifting (every shifted copy maps to the same key) and *complete* (two strings of equal length with identical gap sequences differ at every index by the exact constant $(s_2[0] - s_1[0] + 26) \bmod 26$). Invariance and completeness are the exact mathematical properties required of a canonical equivalence-class representative.
