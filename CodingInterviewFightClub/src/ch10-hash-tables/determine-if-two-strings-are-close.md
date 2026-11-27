# 10.19 Determine If Two Strings Are Close

> **Source:** [`src/main/kotlin/string/hashtable/DetermineIfStringsAreClose.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/hashtable/DetermineIfStringsAreClose.kt)
> **Pattern:** char-set + frequency-multiset equality · **Core page**

## The Problem

Two strings `word1` and `word2` are considered *close* if one string can be transformed into the other through an arbitrary sequence of two operations:

1. **Character swap:** exchange the positions of any two existing characters within the string.
2. **Character relabeling:** transform every occurrence of one existing character into another existing character, and simultaneously transform every occurrence of the second character into the first.

Given `word1` and `word2`, determine whether they are close.

- Constraints: $1 \le \text{word1.length}, \text{word2.length} \le 10^5$; both strings consist exclusively of lowercase English letters.

## Examples

```
Example 1
Input:  word1 = "abc", word2 = "bca"
Output: true
Explanation:
  Both strings have the same character set {a, b, c} and sorted frequencies [1, 1, 1].
  Swapping index 1 and 2 gives "acb", and swapping index 0 and 2 gives "bca".

Example 2
Input:  word1 = "cabbba", word2 = "abbccc"
Output: true
Explanation:
  word1 has counts {c: 1, a: 2, b: 3} and word2 has counts {a: 1, b: 2, c: 3}.
  Both share the character set {a, b, c} and sorted frequency multiset [1, 2, 3].
  Swapping positions turns "cabbba" into "caabbb", relabeling b <-> c yields
  "baaccc", and relabeling a <-> b yields "abbccc".

Example 3
Input:  word1 = "uau", word2 = "ssx"
Output: false
Explanation:
  word1 has character set {a, u} while word2 has {s, x}.
  Even though both have sorted frequencies [1, 2], Operation 2 can only relabel
  characters already present in the string, so no transformation exists.
```

<figure>
<img src="../figures/ch10_determine_if_two_strings_are_close.svg" alt="Determine If Two Strings Are Close diagram"/>
</figure>

## Intuition: Two Operations Preserving Two Invariants

Compare `word1 = "cabbba"` (counts `{c: 1, a: 2, b: 3}`) and `word2 = "abbccc"` (counts `{a: 1, b: 2, c: 3}`). Both strings use the exact same set of letters `{a, b, c}` and the exact same sorted list of counts `[1, 2, 3]`, so relabeling existing letters and swapping positions can transform `"cabbba"` into `"abbccc"`. By contrast, `"uau"` (`{a: 1, u: 2}`) and `"ssx"` (`{x: 1, s: 2}`) share the sorted counts `[1, 2]` but use disjoint letter sets `{a, u}` and `{s, x}`, so no sequence of operations can bridge them.

Let $n$ denote the length of each string and $|\Sigma|$ denote the alphabet size ($26$ for lowercase English letters). A direct state-space search over the permitted transformations fails asymptotically: starting from `word1` and applying breadth-first or depth-first search over all single swaps and character relabelings explores up to $n!$ positional permutations and $|\Sigma|!$ symbol relabelings, which is intractable for $n \le 10^5$. Greedy simulation of individual swaps and relabelings also breaks down because relabeling cycles among multiple characters cannot be resolved locally without knowing the global frequency distribution.

Analyzing the algebraic effect of the two permitted operations yields an exact characterization of closeness. Let $f_1$ and $f_2$ denote the character-frequency maps of `word1` and `word2`, where $\text{dom}(f)$ is the set of distinct characters occurring in a string and $\text{val}(f)$ is its multiset of occurrence counts. Because every permutation of positions factors into two-element swaps, Operation 1 allows characters to be arranged in any order without changing $\text{dom}(f)$ or $\text{val}(f)$. Operation 2 exchanges the labels of two characters that already occur in the string; this reassigns which letter carries which count, leaving both $\text{dom}(f)$ and $\text{val}(f)$ unchanged. In the algorithm, testing `freq1.keys == freq2.keys` and `freq1.values.sorted() == freq2.values.sorted()` checks both invariants directly in $O(n)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Two strings `word1` and `word2` belong to the same equivalence orbit under positional swaps and character relabelings if and only if they have identical character domains ($\text{dom}(f_1) = \text{dom}(f_2)$) and identical frequency multisets ($\text{sort}(\text{val}(f_1)) = \text{sort}(\text{val}(f_2))$). Checking these two algebraic invariants reduces an exponential transformation search to $O(n)$ time and $O(1)$ auxiliary space over a fixed alphabet.

</div>

<div class="callout warn">
<span class="label">Boundary trap</span>

Verifying only the sorted frequency multisets without verifying character-set equality produces false positives. For example, `"uau"` and `"ssx"` both have the sorted frequency multiset $[1, 2]$, yet Operation 2 can only relabel characters that already occur in the string; because $\{u, a\} \neq \{s, x\}$, no sequence of operations can transform one into the other.

</div>

Consequently, two strings are close if and only if they satisfy two structural invariants: they share the exact same set of distinct characters, and they exhibit the exact same multiset of character frequencies. Both conditions can be checked directly against their frequency maps:

```kotlin
return when {
    freq1.keys != freq2.keys -> false        // different characters
    freq1.values.sorted() != freq2.values.sorted() -> false   // different frequency counts
    else -> true
}
```

The key-set equality test (`freq1.keys != freq2.keys`) enforces the domain invariant. A relabeling operation operates exclusively on characters that already occur in the string, so no sequence of swaps or relabelings can eliminate an existing symbol or introduce a novel one. If `word1` contains `'u'` while `word2` contains `'s'` and lacks `'u'`, the two strings occupy disjoint character domains and cannot be transformed into one another.

The sorted-values comparison (`freq1.values.sorted() != freq2.values.sorted()`) enforces the frequency-multiset invariant. Relabeling permutes the mapping from characters to their occurrence counts, leaving the underlying multiset of counts intact. Sorting the value collections places both multisets into canonical non-decreasing order so that element-wise equality establishes multiset equivalence.

The table below traces both invariants on a positive instance (`"cabbba"` vs `"abbccc"`) and a negative instance (`"uau"` vs `"ssx"`):

| Stage | `"cabbba"` vs `"abbccc"` | `"uau"` vs `"ssx"` | Outcome |
|---|---|---|---|
| Length check | $6 = 6$ | $3 = 3$ | Both proceed |
| Frequency maps | `{c:1, a:2, b:3}` vs `{a:1, b:2, c:3}` | `{a:1, u:2}` vs `{x:1, s:2}` | Tallied in $O(n)$ |
| Domain invariant (`keys`) | `{a, b, c} == {a, b, c}` | `{a, u} != {s, x}` | Second pair returns `false` |
| Multiset invariant (`sorted(values)`) | `[1, 2, 3] == [1, 2, 3]` | Skipped | First pair returns `true` |

## Approach 1: Two-Invariant Verification (Optimal)

```kotlin
class DetermineIfStringsAreClose {
    /**
     * @param word1 first string
     * @param word2 second string
     * @return      true iff the strings are close
     */
    fun closeStrings(word1: String, word2: String): Boolean {
        if (word1.length != word2.length) return false

        val freq1 = mutableMapOf<Char, Int>().apply {
            word1.forEach { ch -> this[ch] = this.getOrDefault(ch, 0) + 1 }
        }
        val freq2 = mutableMapOf<Char, Int>().apply {
            word2.forEach { ch -> this[ch] = this.getOrDefault(ch, 0) + 1 }
        }

        return when {
            freq1.keys != freq2.keys -> false
            freq1.values.sorted() != freq2.values.sorted() -> false
            else -> true
        }
    }
}
```

```java
import java.util.*;

public class DetermineIfTwoStringsAreClose {
    /**
     * @param word1 first string
     * @param word2 second string
     * @return      true iff the strings are close
     */
    public boolean closeStrings(String word1, String word2) {
        int[] a = new int[26], b = new int[26];

        for (char c : word1.toCharArray()) a[c - 'a']++;
        for (char c : word2.toCharArray()) b[c - 'a']++;

        for (int i = 0; i < 26; i++) {
            if ((a[i] == 0) != (b[i] == 0)) return false;      // char sets differ
        }

        Arrays.sort(a);
        Arrays.sort(b);
        return Arrays.equals(a, b);                            // frequency multisets match
    }
}
```

```cpp
#include <string>
#include <array>
#include <algorithm>

class DetermineIfTwoStringsAreClose {
public:
    /**
     * @param word1 first string
     * @param word2 second string
     * @return      true iff the strings are close
     */
    bool closeStrings(std::string word1, std::string word2) {
        std::array<int, 26> a{}, b{};

        for (char c : word1) a[c - 'a']++;
        for (char c : word2) b[c - 'a']++;

        for (int i = 0; i < 26; i++) {
            if ((a[i] == 0) != (b[i] == 0)) return false;      // char sets differ
        }

        std::sort(a.begin(), a.end());
        std::sort(b.begin(), b.end());
        return a == b;                                         // frequency multisets match
    }
};
```

```python
def close_strings(word1: str, word2: str) -> bool:
    """
    @param word1: first string
    @param word2: second string
    @return:      true iff the strings are close
    """
    if len(word1) != len(word2):
        return False

    from collections import Counter
    f1, f2 = Counter(word1), Counter(word2)

    return set(f1.keys()) == set(f2.keys()) and sorted(f1.values()) == sorted(f2.values())
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param word1 first string
    /// @param word2 second string
    /// @return      true iff the strings are close
    pub fn close_strings(word1: String, word2: String) -> bool {
        let mut f1: HashMap<char, i32> = HashMap::new();
        let mut f2: HashMap<char, i32> = HashMap::new();

        for c in word1.chars() { *f1.entry(c).or_insert(0) += 1; }
        for c in word2.chars() { *f2.entry(c).or_insert(0) += 1; }

        if f1.keys().collect::<std::collections::HashSet<_>>()
            != f2.keys().collect::<std::collections::HashSet<_>>() { return false; }

        let mut v1: Vec<i32> = f1.values().map(|&v| v).collect();
        let mut v2: Vec<i32> = f2.values().map(|&v| v).collect();
        v1.sort_unstable();
        v2.sort_unstable();
        v1 == v2
    }
}
```

## Dry Run

**Input:** `word1 = "cabbba"`, `word2 = "abbccc"`.

```
freq1: c:1, a:2, b:3.  freq2: a:1, b:2, c:3.
keys: {c,a,b} == {a,b,c} ✓
values sorted: [1,2,3] == [1,2,3] ✓

Output: true ✓   (transform: a->c? no — the classic: c->a, b->c, a->b... the multiset 1,2,3
maps onto itself)

Input: "uau" vs "ssx": keys {u,a} != {s,x} -> false ✓
```

The trace illustrates both necessity and sufficiency. For `"cabbba"` and `"abbccc"`, both strings span the character set $\{a, b, c\}$ and share the sorted frequency vector $[1, 2, 3]$; a cyclic relabeling maps the counts of $a$, $b$, and $c$ onto those of `word2`, and positional swaps then align the characters. By contrast, `"uau"` and `"ssx"` fail the character-set check immediately because $\{u, a\} \neq \{s, x\}$. Positional swaps alone correspond to the degenerate case in which both the character sets and the unpermuted character-to-frequency mappings already agree.

## Complexity

**Time.** Constructing the frequency tables requires a single linear scan of each string, and sorting at most $|\Sigma| = 26$ frequency values takes $O(|\Sigma| \log |\Sigma|) = O(1)$ time:

$$
T(n) = O(n)
$$

**Space.** Storing the frequency counts over the fixed 26-letter lowercase English alphabet requires constant auxiliary storage:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

**Group Anagrams** ([9.2](../ch09-strings/group-anagrams.md)) applies frequency vectors to partition strings into equivalence classes under positional permutation alone, without the character-relabeling operation.

**Sufficiency proof (interview follow-up).** An interviewer may ask why equality of character sets and frequency multisets is sufficient as well as necessary. Operation 2 acts as a transposition on the shared character set $S$: swapping the labels of two characters transposes their assigned counts. Because transpositions generate the entire symmetric group $\text{Sym}(S)$, any permutation of the frequency assignment over $S$ is achievable through a finite sequence of Operation 2 applications. Once each character holds its target frequency in `word2`, the two strings are anagrams of one another, and Operation 1 (which generates all positional permutations) transforms one directly into the other.
