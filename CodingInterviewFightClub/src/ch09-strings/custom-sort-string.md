# 9.22 Custom Sort String

> **Source**: [`src/main/kotlin/string/sorting/CustomSortString.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/sorting/CustomSortString.kt) (+ `CustomSortString_Linear.kt`)
> **Pattern**: custom-order sorting · **Core page**

## The Problem

Given two strings `order` and `s`, where all characters in `order` are distinct and define a custom precedence order, permute the characters of `s` so that any characters appearing in `order` follow the same relative order. Characters in `s` that do not appear in `order` may appear in any position.

- Constraints: $1 \le |order| \le 26$; $1 \le |s| \le 200$; both strings consist of lowercase English letters.

## Examples

```
Input:  order = "cba", s = "abcd"
Output: "cbad"
Explanation: The string order assigns ranks c -> 0, b -> 1, a -> 2.
             In s = "abcd", the characters 'c', 'b', and 'a' must appear in the relative order "cba".
             Character 'd' is absent from order and may appear anywhere; placing it at the end yields "cbad".
```

```
Input:  order = "bcafg", s = "abcd"
Output: "bcad"
Explanation: Characters 'f' and 'g' in order do not appear in s and are skipped.
             The remaining characters of s that appear in order are 'b', 'c', and 'a', ranked b -> 0, c -> 1, a -> 2.
             Ordering them as "bca" and appending the unranked character 'd' produces "bcad".
```

<figure>
<img src="../figures/ch09_custom_sort_string.svg" alt="Custom Sort String diagram"/>
</figure>

## Intuition: Rank Mapping vs. Frequency Counting

Consider `order = "cba"` and `s = "abcd"`. The string `order` specifies that `'c'` comes before `'b'` and `'b'` comes before `'a'`, while `'d'` has no constraint. Rather than comparing pairs of characters inside `s`, counting how many times each letter appears in `s` (`a: 1, b: 1, c: 1, d: 1`) lets the algorithm walk through `order` (`'c'`, then `'b'`, then `'a'`), emit each letter according to its count to build `"cba"`, and finally append any leftover letter (`'d'`) to produce `"cbad"`.

By contrast, a direct nested baseline iterates over each character $c$ in `order` and scans the entire string `s` to collect matching occurrences of $c$, followed by another scan to gather characters absent from `order`. That nested traversal performs $\Theta(|order| \cdot |s|)$ character comparisons. Even sorting `s` with a comparison-based sort keyed by a rank table requires $\Theta(|s| \log |s|)$ comparisons, which does not exploit the fixed 26-letter alphabet.

Two complementary strategies follow from the problem structure depending on whether comparison sorting or fixed-alphabet counting is preferred.

First, assign each character in `order` its 0-based index as a sort rank, and assign unmentioned characters a sentinel rank (`Int.MAX_VALUE` or `26`) so they sort after all ordered characters:

```kotlin
val orderMap = mutableMapOf<Char, Int>()
order.forEachIndexed { index, ch -> orderMap[ch] = index }

return s.toCharArray().sortedBy { ch -> orderMap[ch] ?: Int.MAX_VALUE }
    .joinToString("")
```

Second, let $\Sigma = \{\text{'a'}, \dots, \text{'z'}\}$ be the fixed lowercase alphabet of size $|\Sigma| = 26$, let $O \subseteq \Sigma$ be the subset of distinct characters appearing in `order`, and let $f: \Sigma \to \mathbb{Z}_{\ge 0}$ be the frequency table mapping each letter $c \in \Sigma$ to its count in `s`. Because `order` defines a total order on $O$, the output is completely determined (up to the arbitrary placement of unordered letters in $\Sigma \setminus O$) by the counts $f(c)$. Physically, the algorithm tallies `s` into a 26-slot array `count`, walks `order` emitting each character $c$ exactly $f(c)$ times while zeroing its slot (`count[c - 'a'] = 0`, representing $f(c) \leftarrow 0$), and then sweeps `'a'..'z'` to emit all remaining characters with $f(c) > 0$. This eliminates comparison sorting altogether and reduces runtime to $O(|s| + |\Sigma|)$ (the same frequency-array discipline used in [Determine If Two Strings Are Close](../ch10-hash-tables/determine-if-two-strings-are-close.md)).

<div class="callout keyidea">
<span class="label">Key idea</span>

Over a fixed 26-letter alphabet, tallying character multiplicities of `s` into a frequency array decouples ordering from comparison sorting: emitting characters in `order` sequence and then draining remaining counts achieves $O(|s| + |\Sigma|)$ time and $O(1)$ auxiliary space.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Characters in `s` that do not appear in `order` must still be emitted with their full multiplicity. In the frequency-counting approach, failing to decrement or zero `count[c - 'a']` during the `order` pass causes ordered characters to be emitted a second time during the residual `'a'..'z'` sweep. In the comparison-sort approach, omitting a fallback sentinel rank such as `Int.MAX_VALUE` or `26` causes null-lookup failures or misplaces unordered characters.

</div>

The following table traces the linear frequency-counting algorithm on `order = "cba"` and `s = "abccd"`:

| Phase | Processed symbol | Non-zero `count` entries after step | Output buffer |
| :--- | :--- | :--- | :--- |
| Tally `s` | `"abccd"` | `a:1, b:1, c:2, d:1` | `""` |
| Emit `order[0]` | `'c'` (count `2`) | `a:1, b:1, d:1` | `"cc"` |
| Emit `order[1]` | `'b'` (count `1`) | `a:1, d:1` | `"ccb"` |
| Emit `order[2]` | `'a'` (count `1`) | `d:1` | `"ccba"` |
| Drain `'a'..'z'` | `'d'` (count `1`) | empty | `"ccbad"` |

## Approach 1: Rank-Map Comparison Sort

Let $n = |s|$ be the length of the input string. Map every character in `order` to its index and sort the characters of `s` by that rank key in $O(n \log n)$ time. This generalizes cleanly to arbitrary alphabets where a 26-element array is not applicable.

## Approach 2: Linear Frequency Counting (Optimal for Fixed Alphabets)

Tally character frequencies of `s` into a 26-element array, append each character of `order` as many times as it occurs in `s` (zeroing its count), and append any remaining characters from `'a'` through `'z'`.

```kotlin
class CustomSortString {
    /**
     * @param order custom character order
     * @param s     string to sort
     * @return      s sorted by order
     */
    fun customSortString(order: String, s: String): String {
        val orderMap = mutableMapOf<Char, Int>()
        order.forEachIndexed { index, ch -> orderMap[ch] = index }

        return s.toCharArray().sortedBy { ch -> orderMap[ch] ?: Int.MAX_VALUE }
            .joinToString("")
    }
}
```

```java
public class CustomSortString {
    /**
     * @param order custom character order
     * @param s     string to sort
     * @return      s sorted by order
     */
    public String customSortString(String order, String s) {
        int[] rank = new int[26];

        for (int i = 0; i < order.length(); i++) rank[order.charAt(i) - 'a'] = i;

        int[] count = new int[26];

        for (char c : s.toCharArray()) count[c - 'a']++;

        StringBuilder sb = new StringBuilder();

        for (char c : order.toCharArray()) {
            while (count[c - 'a']-- > 0) sb.append(c);
        }

        for (char c = 'a'; c <= 'z'; c++) {
            while (count[c - 'a']-- > 0) sb.append(c);
        }

        return sb.toString();
    }
}
```

```cpp
#include <string>
#include <array>

class CustomSortString {
public:
    /**
     * @param order custom character order
     * @param s     string to sort
     * @return      s sorted by order
     */
    std::string customSortString(std::string order, std::string s) {
        std::array<int, 26> count{};

        for (char c : s) count[c - 'a']++;

        std::string result;

        for (char c : order) while (count[c - 'a']-- > 0) result += c;
        for (char c = 'a'; c <= 'z'; c++) while (count[c - 'a']-- > 0) result += c;
        return result;
    }
};
```

```python
def custom_sort_string(order: str, s: str) -> str:
    """
    @param order: custom character order
    @param s:     string to sort
    @return:      s sorted by order
    """
    rank = {ch: i for i, ch in enumerate(order)}
    return "".join(sorted(s, key=lambda ch: rank.get(ch, 26)))
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param order custom character order
    /// @param s     string to sort
    /// @return      s sorted by order
    pub fn custom_sort_string(order: String, s: String) -> String {
        let rank: HashMap<char, usize> = order.chars().enumerate().map(|(i, c)| (c, i)).collect();

        let mut chars: Vec<char> = s.chars().collect();
        chars.sort_by_key(|c| rank.get(c).map_or(26, |&v| v));
        chars.into_iter().collect()
    }
}
```

## Dry Run

**Input:** `order = "cba"`, `s = "abcd"`.

```
ranks: c=0, b=1, a=2.  others -> MAX.
sort "abcd" by rank: c(0), b(1), a(2), d(MAX) -> "cbad" ✓
```

## Complexity

Let $n = |s|$ be the length of `s` over the fixed 26-letter alphabet ($|\Sigma| = 26$).

**Time.** Rank-map comparison sorting compares pairs of characters in `s` in $O(n \log n)$ time, whereas frequency counting tallies `s` and drains the 26 buckets in linear $O(n + |\Sigma|) = O(n)$ time:

$$
T(n) = O(n \log n) \quad \text{or} \quad O(n)
$$

**Space.** The rank map or 26-slot frequency array uses constant auxiliary space (excluding the $O(n)$ output string):

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why assign `Int.MAX_VALUE` (or `26`) to characters absent from `order`?" Characters absent from `order` have no precedence constraint and may appear in any order after the ordered characters. Assigning a uniform sentinel rank greater than all valid indices places them at the end while allowing stable sorting algorithms to preserve their original relative order.
