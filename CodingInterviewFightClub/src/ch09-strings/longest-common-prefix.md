# 9.5 Longest Common Prefix

> **Source:** [`src/main/kotlin/string/LongestCommonPrefix.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/LongestCommonPrefix.kt)
> **Pattern:** vertical scan · **Core page**

## The Problem

Given an array of strings `strs`, return the **longest common prefix** shared by every string in `strs` (that is, the longest contiguous substring starting at index `0` that appears at the start of every `strs[i]`). If no non-empty common prefix exists (including when any string in `strs` is empty), return the empty string `""`.

- Constraints: $1 \le n \le 200$; $0 \le L \le 200$; lowercase English letters only.

## Examples

```
Input:  strs = ["flower", "flow", "flight"]
Output: "fl"
Explanation: Comparing character by character from index 0:
             - Index 0: 'f' matches across all three strings.
             - Index 1: 'l' matches across all three strings.
             - Index 2: 'o' ("flower", "flow") != 'i' ("flight"), so comparison stops.
             The longest common prefix is "fl".
```

```
Input:  strs = ["dog", "racecar", "car"]
Output: ""
Explanation: At index 0, the strings begin with 'd', 'r', and 'c', which do not match.
             No common prefix exists, so return "".
```

<figure>
<img src="../figures/ch09_longest_common_prefix.svg" alt="Longest Common Prefix diagram"/>
</figure>

## Intuition: Position-by-Position Comparison

Picture stacking the input strings vertically like rows in a grid. For `strs = ["flower", "flow", "flight"]`, column `0` holds `f, f, f` (all match), column `1` holds `l, l, l` (all match), and column `2` holds `o, o, i`. Scanning top to bottom down each column stops immediately at column `2` upon seeing `'i' != 'o'`, returning `"fl"` without ever reading the remaining letters of `"flower"` or `"flight"`.

Let $n$ be the number of strings in `strs`, let $L$ be the maximum string length, and let $p$ be the length of the longest common prefix. Sorting all $n$ strings lexicographically and computing the common prefix of only the first and last strings is correct, yet sorting performs $O(n \log n)$ string comparisons of length up to $L$, costing $O(n \cdot L \log n)$ time. A horizontal scan that iteratively trims `prefix = LCP(prefix, strs[j])` improves the worst case to $O(n \cdot L)$, but it can inspect up to $O(n \cdot L)$ characters across identical prefixes before encountering an empty or mismatching string at the end of the array.

The structural invariant that enables optimal early stopping is that the longest common prefix length $p$ is the smallest column index $i \ge 0$ for which at least one string `strs[j]` (with $1 \le j < n$) either terminates ($i \ge |\text{strs}[j]|$) or differs from the reference character ($\text{strs}[j][i] \neq \text{strs}[0][i]$). In the algorithm, the outer loop advances column index `i` across `strs[0]` while the inner loop checks `strs[j][i]` across all remaining strings, halting and returning `strs[0].substring(0, i)` at the exact first out-of-bounds length or character mismatch after at most $O(n \cdot (p + 1))$ comparisons.

<div class="callout keyidea">
<span class="label">Key idea</span>

Scanning column by column with `strs[0]` as the reference finds the earliest column $i = p$ where any string ends or disagrees. Work is bounded by $O(n \cdot (p + 1))$ character comparisons and $O(1)$ auxiliary space, stopping immediately when the shared prefix is short.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Always evaluate `i >= strs[j].length` before accessing `strs[j][i]`. When `strs[0]` is longer than a later string (for example, `["flower", "fl"]`), every character up to the shorter length matches, so omitting the length guard triggers an index-out-of-bounds error at `i = 2`.

</div>

The following table traces the vertical column scan on `strs = ["flower", "flow", "flight"]`:

| Column `i` | Reference `strs[0][i]` | `strs[1][i]` (`"flow"`) | `strs[2][i]` (`"flight"`) | Column agrees | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `0` | `'f'` | `'f'` (match) | `'f'` (match) | Yes | Advance to `i = 1` |
| `1` | `'l'` | `'l'` (match) | `'l'` (match) | Yes | Advance to `i = 2` |
| `2` | `'o'` | `'o'` (match) | `'i'` (mismatch) | No | Return `strs[0].substring(0, 2)` = `"fl"` |

## Approach 1: Horizontal Scan (Pairwise Reduction)

Computing `prefix = LCP(prefix, strs[i])` iteratively trims the prefix across all strings. This takes $O(n \cdot L)$ time in the worst case, though it can inspect characters beyond the final common prefix length when shorter or differing strings appear late in the array.

## Approach 2: Vertical Scan (Optimal)

```kotlin
class LongestCommonPrefix {
    /**
     * @param strs array of strings
     * @return     longest prefix shared by all of them, "" if none
     */
    fun longestCommonPrefix(strs: Array<String>): String {
        if (strs.isEmpty()) return ""

        // Use the first string as the reference
        for (i in strs[0].indices) {
            val char = strs[0][i]
            // Compare this character with the corresponding character in all other strings
            for (j in 1 until strs.size) {
                // If the current string is shorter or the characters don't match, return the prefix so far
                if (i >= strs[j].length || strs[j][i] != char) {
                    return strs[0].substring(0, i)
                }
            }
        }
        return strs[0]          // no mismatch found: the entire first string is the prefix
    }
}
```

```java
public class LongestCommonPrefix {
    /**
     * @param strs array of strings
     * @return     longest prefix shared by all of them, "" if none
     */
    public String longestCommonPrefix(String[] strs) {
        if (strs.length == 0) return "";

        for (int i = 0; i < strs[0].length(); i++) {
            char c = strs[0].charAt(i);

            for (int j = 1; j < strs.length; j++) {
                if (i >= strs[j].length() || strs[j].charAt(i) != c) {
                    return strs[0].substring(0, i);
                }
            }
        }

        return strs[0];
    }
}
```

```cpp
#include <string>
#include <vector>

class LongestCommonPrefix {
public:
    /**
     * @param strs array of strings
     * @return     longest prefix shared by all of them, "" if none
     */
    std::string longestCommonPrefix(std::vector<std::string>& strs) {
        if (strs.empty()) return "";

        for (int i = 0; i < (int)strs[0].size(); i++) {
            char c = strs[0][i];

            for (int j = 1; j < (int)strs.size(); j++) {
                if (i >= (int)strs[j].size() || strs[j][i] != c) {
                    return strs[0].substr(0, i);
                }
            }
        }

        return strs[0];
    }
};
```

```python
def longest_common_prefix(strs: list[str]) -> str:
    """
    @param strs: array of strings
    @return:     longest prefix shared by all of them, "" if none
    """
    if not strs:
        return ""

    for i, c in enumerate(strs[0]):          # vertical: column by column
        for word in strs[1:]:
            if i >= len(word) or word[i] != c:
                return strs[0][:i]           # first disagreement ends the prefix

    return strs[0]
```

```rust
impl Solution {
    /// @param strs array of strings
    /// @return     longest prefix shared by all of them, "" if none
    pub fn longest_common_prefix(strs: Vec<String>) -> String {
        let Some(first) = strs.first() else {
            return String::new();
        };

        for (i, &c) in first.as_bytes().iter().enumerate() {
            if strs[1..].iter().any(|w| w.as_bytes().get(i) != Some(&c)) {
                return first[..i].to_string();
            }
        }

        first.clone()
    }
}
```

## Dry Run

**Input:** `strs = ["flower","flow","flight"]`.

```
reference = "flower"

i=0 'f': 'f' == strs[1][0] 'f'? yes.  'f' == strs[2][0] 'f'? yes.   prefix "f"
i=1 'l': 'l' == "flow"[1] 'l'? yes.    'l' == "flight"[1] 'l'? yes.  prefix "fl"
i=2 'o': 'o' == "flow"[2] 'o'? yes.    'o' == "flight"[2] 'i'? NO -> return "fl" ✓
```

The second example terminates at the first column: comparing `"dog"` with `"racecar"` finds `'d' != 'r'` at `i = 0`, returning `""` after a single comparison. Because of early stopping, the vertical scan inspects only $O(n \cdot p)$ characters, where $p$ is the length of the resulting common prefix.

## Complexity

Let $n$ be the number of strings in `strs` and $L$ be the maximum length among them.

**Time.** Worst case when all strings are identical and every column across all $n$ strings is checked:

$$
T(n, L) = O(n \cdot L)
$$

In practice, early stopping halts at the first mismatching column $p$, performing $O(n \cdot (p + 1))$ character comparisons.

**Space.** Constant auxiliary space for the loop indices beyond the returned output substring:

$$
S(n, L) = O(1)
$$

## Variants and Follow-Ups

- **Sorting-based approach:** Sorting the array lexicographically guarantees that the longest common prefix of all strings equals the longest common prefix of the first and last strings. This runs in $O(nL \log n)$ time.
- **Trie approach** ([`src/main/kotlin/trie/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/trie/)): Inserting all strings into a trie reduces the problem to walking from the root while each node has exactly one child and does not mark the end of a word.
- **Merge Strings Alternately** ([`src/main/kotlin/string/MergeStringAlternatively.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/MergeStringAlternatively.kt)): uses the same index-aligned traversal across multiple strings.
- **Interview follow-up:** "How do horizontal and vertical scans compare?" A horizontal scan performs pairwise prefix reduction and can re-examine long prefixes before reaching a short string at the end of the array. A vertical scan stops at the first mismatching column, minimizing work when the common prefix is short. Both share the same $O(n \cdot L)$ worst-case bound.
