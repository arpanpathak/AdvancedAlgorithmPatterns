# 9.2 Group Anagrams

> **Source:** [`src/main/kotlin/string/GroupAnagrams.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/GroupAnagrams.kt)
> **Pattern:** frequency-vector key · **Core page**

## The Problem

Given an array of strings `strs`, partition the strings into groups such that all strings in the same group are **anagrams** of one another. Two strings are anagrams if they contain the exact same characters with identical frequencies (that is, one can be obtained by permuting the characters of the other). Both the groups and the strings within each group may be returned in any order.

- Constraints: $1 \le n \le 10^4$; $0 \le L \le 100$ (word length); lowercase English letters only.

## Examples

```
Input:  strs = ["eat", "tea", "tan", "ate", "nat", "bat"]
Output: [["bat"], ["nat", "tan"], ["ate", "eat", "tea"]]
Explanation: Grouping strings by their sorted character signature:
             - "aet" -> ["eat", "tea", "ate"] (all have 1 'a', 1 'e', 1 't')
             - "ant" -> ["tan", "nat"]        (all have 1 'a', 1 'n', 1 't')
             - "abt" -> ["bat"]               (unique signature)
```

```
Input:  strs = [""]
Output: [[""]]
Explanation: The array contains a single empty string, which forms one singleton group containing "".
```

<figure>
<img src="../figures/ch09_group_anagrams.svg" alt="Group Anagrams diagram"/>
</figure>

## Intuition: Canonical Keys for Multiset Equivalence

Consider `strs = ["eat", "tea", "tan", "ate", "nat", "bat"]`. The words `"eat"`, `"tea"`, and `"ate"` share the exact same letter inventory: one `'a'`, one `'e'`, and one `'t'`. Instead of comparing words pairwise or sorting each word's characters, stamp each word with its 26-slot letter tally (`{a:1, e:1, t:1}`, with `0` for all other letters) and place the word into the hash bucket keyed by that tally. Every anagram shares the same tally and lands in the same bucket in a single pass.

Let $n$ be the number of words in `strs`, $L$ be the maximum word length, and $\Sigma = 26$ be the fixed size of the lowercase English alphabet. A straightforward baseline compares every pair of words directly for anagram equivalence, requiring $O(n^2 \cdot L)$ time (up to $10^{10}$ character inspections when $n = 10^4$ and $L = 100$). A stronger baseline canonicalizes each word by sorting its characters (`"eat"` and `"tea"` both sort to `"aet"`), reducing the runtime to $O(n \cdot L \log L)$, yet it still pays a logarithmic sorting factor per word despite the fixed alphabet size.

The structural invariant that eliminates both bottlenecks is that anagram equivalence partitions the set $\Sigma^{\star}$ of all lowercase strings into equivalence classes that stand in bijection with 26-element non-negative integer frequency vectors $\mathbf{f}(w) \in \mathbb{N}^{26}$, where each coordinate $f_c(w)$ counts the occurrences of letter $c$ in word $w$. Two words $u, v \in \Sigma^{\star}$ are anagrams if and only if $\mathbf{f}(u) = \mathbf{f}(v)$. In the algorithm, scanning `word` populates the 26-element `count` array representing $\mathbf{f}(w)$ in $O(L)$ time, and looking up `anagramMap[count.toList()]` hashes the fixed-length vector in $O(\Sigma) = O(1)$ time to locate or initialize its bucket and append `word`. This applies the encode-then-equate pattern introduced in the [pattern primer](pattern-primer.md) and generalizes the single-pair check in [9.1](valid-anagram.md).

<div class="callout keyidea">
<span class="label">Key idea</span>

Each anagram equivalence class is uniquely identified by its 26-element frequency vector $\mathbf{f}(w) \in \mathbb{N}^{26}$. Counting characters in $O(L)$ time and indexing a hash map by $\mathbf{f}(w)$ partitions all $n$ words in $O(n \cdot L)$ total time without sorting.

</div>

In Kotlin, `count.toList()` converts the 26-element `IntArray` into a `List<Int>`, which provides structural equality and hashing suitable for map keys. The Java and C++ implementations serialize the counts into a delimited string (`"1#0#..."`), while Python uses `tuple(count)` and Rust uses the fixed-size array `[i32; 26]` directly. Any hashable representation that establishes a bijection with character multisets is valid.

<div class="callout warn">
<span class="label">Warning</span>

Two key-construction errors break correctness. First, using the *set* of distinct characters rather than character *frequencies* collapses non-anagrams such as `"aab"` and `"abb"` into `{a, b}`. Second, serializing counts into a string without an explicit delimiter causes collisions once any count reaches two digits: a count of `1` followed by `10` and a count of `11` followed by `0` both concatenate to `"110"`. Use a structured tuple/list/array key or insert a delimiter such as `'#'` after every count.

</div>

The following table traces the state progression of the hash map on `strs = ["eat", "tea", "tan", "ate", "nat", "bat"]`:

| Step | Word | Non-zero frequency vector | Map lookup | Bucket after insertion |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `"eat"` | `{a:1, e:1, t:1}` | New key | `["eat"]` |
| 2 | `"tea"` | `{a:1, e:1, t:1}` | Existing key | `["eat", "tea"]` |
| 3 | `"tan"` | `{a:1, n:1, t:1}` | New key | `["tan"]` |
| 4 | `"ate"` | `{a:1, e:1, t:1}` | Existing key | `["eat", "tea", "ate"]` |
| 5 | `"nat"` | `{a:1, n:1, t:1}` | Existing key | `["tan", "nat"]` |
| 6 | `"bat"` | `{a:1, b:1, t:1}` | New key | `["bat"]` |

## Approach 1: Group by Sorted Word

Mapping each word to its sorted form (`map[sorted(word)] += word`) runs in $O(n \cdot L \log L)$ time. Although concise, it incurs an extra $\log L$ factor compared to linear counting over a fixed 26-letter alphabet.

## Approach 2: Frequency-Vector Keys (Optimal)

```kotlin
class GroupAnagrams {
    /**
     * @param strs array of words
     * @return     words grouped by anagram class
     */
    fun groupAnagrams(strs: Array<String>): List<List<String>> {
        val anagramMap = mutableMapOf<List<Int>, MutableList<String>>()  // frequency vector -> bucket

        for (word in strs) {
            val count = IntArray(26)
            word.forEach { count[it - 'a']++ }           // canonical form: the counts
            anagramMap.getOrPut(count.toList()) { mutableListOf() }.add(word)
        }
        return anagramMap.values.toList()
    }
}
```

```java
import java.util.*;

public class GroupAnagrams {
    /**
     * @param strs array of words
     * @return     words grouped by anagram class
     */
    public List<List<String>> groupAnagrams(String[] strs) {
        Map<String, List<String>> map = new HashMap<>();

        for (String word : strs) {
            int[] count = new int[26];

            for (char c : word.toCharArray()) count[c - 'a']++;

            StringBuilder key = new StringBuilder();     // canonical form: "1#2#0#..."

            for (int c : count) key.append(c).append('#');
            map.computeIfAbsent(key.toString(), k -> new ArrayList<>()).add(word);
        }

        return new ArrayList<>(map.values());
    }
}
```

```cpp
#include <string>
#include <unordered_map>
#include <vector>

class GroupAnagrams {
public:
    /**
     * @param strs array of words
     * @return     words grouped by anagram class
     */
    std::vector<std::vector<std::string>> groupAnagrams(std::vector<std::string>& strs) {
        std::unordered_map<std::string, std::vector<std::string>> map;

        for (auto& word : strs) {
            int count[26] = {0};

            for (char c : word) count[c - 'a']++;

            std::string key;                             // canonical form: counts concatenated

            for (int c : count) key += std::to_string(c) + "#";
            map[key].push_back(word);
        }

        std::vector<std::vector<std::string>> result;

        for (auto& [_, bucket] : map) result.push_back(bucket);
        return result;
    }
};
```

```python
def group_anagrams(strs: list[str]) -> list[list[str]]:
    """
    @param strs: array of words
    @return:     words grouped by anagram class
    """
    buckets: dict[tuple[int, ...], list[str]] = {}

    for word in strs:
        count = [0] * 26

        for c in word:
            count[ord(c) - ord('a')] += 1
        key = tuple(count)                     # canonical form: the counts
        buckets.setdefault(key, []).append(word)

    return list(buckets.values())
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param strs array of words
    /// @return     words grouped by anagram class
    pub fn group_anagrams(strs: Vec<String>) -> Vec<Vec<String>> {
        let mut buckets: HashMap<[i32; 26], Vec<String>> = HashMap::new();

        for word in strs {
            let mut count = [0i32; 26];

            for b in word.bytes() {
                count[(b - b'a') as usize] += 1;
            }
            buckets.entry(count).or_default().push(word);
        }

        buckets.into_values().collect()
    }
}
```

### 1. `GroupAnagrams.kt`: Using `List<Int>` as the Map Key

Instead of serializing character counts into a delimited string (`"1#2#0#..."`), the Kotlin implementation uses `count.toList()` directly as the map key, relying on the structural `equals` and `hashCode` semantics of `List<Int>`:

```kotlin
class GroupAnagrams {
    fun groupAnagrams(strs: Array<String>): List<List<String>> {
        val anagramMap = mutableMapOf<List<Int>, MutableList<String>>()  // List<Int> as the key!
        for (word in strs) {
            val count = IntArray(26)
            word.forEach { count[it - 'a']++ }
            anagramMap.getOrPut(count.toList()) { mutableListOf() }.add(word)
        }
        return anagramMap.values.toList()
    }
}
```

Converting the `IntArray` to a `List<Int>` avoids string serialization while preserving content-based equality. Calling `getOrPut(count.toList()) { mutableListOf() }` combines bucket initialization and insertion in one expression. A serialized string key is straightforward to print when debugging, whereas a `List<Int>` key avoids string-formatting overhead.

## Dry Run

**Input:** `strs = ["eat","tea","tan","ate","nat","bat"]`.

```
"eat": count = {a:1,e:1,t:1} -> key -> bucket["eat"]
"tea": count = {a:1,e:1,t:1} -> same key -> bucket["eat","tea"]
"tan": count = {a:1,n:1,t:1} -> new key -> bucket["tan"]
"ate": count = {a:1,e:1,t:1} -> same as eat -> bucket["eat","tea","ate"]
"nat": count = {a:1,n:1,t:1} -> same as tan -> bucket["tan","nat"]
"bat": count = {a:1,b:1,t:1} -> new key -> bucket["bat"]

buckets: {"a1e1t1": ["eat","tea","ate"], "a1n1t1": ["tan","nat"], "a1b1t1": ["bat"]}
Output: [["eat","tea","ate"],["tan","nat"],["bat"]] ✓
```

The words `"eat"` and `"tea"` are never compared directly against each other; both map to the same 26-element frequency vector and are placed into the same hash bucket. Conversely, `"tan"` and `"bat"` share length 3 and the letters `'a'` and `'t'`, but differ in their third letter, producing distinct frequency vectors and separate buckets.

## Complexity

Let $n$ be the number of words in `strs` and $L$ be the maximum word length.

**Time.** Each of the $n$ words is scanned once in $O(L)$ time to populate its 26-element frequency vector and inserted into the hash map in $O(1)$ average time:

$$
T(n, L) = O(n \cdot L)
$$

**Space.** The hash map stores all $n$ input strings across its buckets along with one constant-size 26-element key per distinct anagram class:

$$
S(n, L) = O(n \cdot L)
$$

## Variants and Follow-Ups

- **Valid Anagram** ([9.1](valid-anagram.md)): checks a single pair of strings; grouping anagrams generalizes this equivalence relation to an arbitrary collection.
- **Count Words With A Given Prefix** ([`src/main/kotlin/string/CountWordsWithAGivenPrefix.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/CountWordsWithAGivenPrefix.kt)): groups strings by shared prefixes rather than character multisets; a trie ([`src/main/kotlin/trie/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/trie/)) structures this prefix partitioning.
- **Find Duplicate File In System**: partitions records by canonical content hash using the same map-of-buckets structure.
- **Analysis question:** *Why is a frequency vector preferable to sorting each word?* Sorting costs $O(L \log L)$ per word, whereas counting over a fixed 26-letter alphabet costs $O(L)$. Over $10^4$ words of length $100$, linear counting avoids sorting overhead and directly expresses the multiset definition of an anagram; for very short strings or large Unicode alphabets, sorting remains a practical alternative.
