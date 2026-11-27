# 2.41 String Chain

> **Source**: [`src/main/kotlin/string/dynamic_programming/LongestStringChain.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/dynamic_programming/LongestStringChain.kt)
> **Pattern**: sorted-length DP · **Core page**

## The Problem

Given an array of words, find the length of the longest word chain such that each word in the chain is formed by inserting a single character at any position in the preceding word.

- Constraints: at most $1000$ words; each word has length at most $16$.

## Examples

```
Example 1
Input:  words = ["a", "b", "ba", "bca", "bda", "bdca"]
Output: 4
Explanation:
  One longest word chain is "a" -> "ba" -> "bda" -> "bdca" (length 4),
  inserting 'b', 'd', and 'c' in turn. ("a" -> "ba" -> "bca" -> "bdca"
  also achieves length 4.)

Example 2
Input:  words = ["xbc", "pcxbcf", "xb", "cxbc", "pcxbc"]
Output: 5
Explanation:
  All 5 words form a single chain: "xb" -> "xbc" -> "cxbc" -> "pcxbc" -> "pcxbcf",
  inserting 'c', 'c', 'p', and 'f' respectively.
```

<figure>
<img src="../figures/ch02_string_chain.svg" alt="String Chain diagram"/>
</figure>

## Intuition: Sort by Length So Each Word Extends Its Best Single-Character Deletion

Consider the example `words = ["a", "b", "ba", "bca", "bda", "bdca"]` and look at the longest word `"bdca"`. Instead of testing whether every shorter word in the array can grow into `"bdca"`, reverse the perspective and delete one character at a time from `"bdca"` to produce its four candidate predecessors: `"dca"`, `"bca"`, `"bda"`, and `"bdc"`. Both `"bca"` and `"bda"` already terminate chains of length `3` (built from `"a" -> "ba"`), so `"bdca"` extends either of them to length `3 + 1 = 4`. Processing `words` from shortest to longest guarantees that every shorter candidate deletion already has its final chain length recorded before any longer word queries it.

An exhaustive search over $n$ words that enumerates ordered subsets of chain length $k$ ($1 \le k \le n$) and validates adjacent predecessor links inspects up to $\sum_{k=1}^{n} \frac{n!}{(n - k)!}$ chains, which is intractable for $n = 1000$. Even a pairwise quadratic comparison over unsorted words fails if states are computed in input order, because a shorter predecessor may appear after a longer successor in `words`. Similarly, a greedy heuristic that grows a single chain from the shortest word by picking the first valid extension can terminate prematurely: on `["a", "ab", "ac", "acd", "acde"]`, extending `"a"` to `"ab"` stalls at length 2, whereas extending `"a"` to `"ac"` reaches length 4 (`"a" -> "ac" -> "acd" -> "acde"`).

The predecessor relation induces a Directed Acyclic Graph (DAG) stratified strictly by word length: whenever word $u$ precedes word $v$, the length identity $|u| = |v| - 1$ holds. Sorting `words` in ascending order of length therefore establishes a valid topological ordering of this DAG. For any word $w$ of character length $|w|$ (also denoted $L$), define the minimal sufficient state `dp[w]` as the length of the longest valid word chain ending at $w$. Deleting the character at zero-based index $i$ ($0 \le i < |w|$) yields the candidate predecessor string $w[0..i-1] + w[i+1..|w|-1]$; taking the best predecessor across all $i$ (with absent predecessors contributing $0$) gives the optimal substructure recurrence:

$$
dp[w] = 1 + \max_{0 \le i < |w|} dp\!\big(w[0..i-1] + w[i+1..|w|-1]\big)
$$

In the algorithm, the inner loop builds each single-character deletion `prev` of `word`, probes the hash map `dp` in expected constant time per character-hash, and updates `dp[word]` with the largest extended chain length. Instead of scanning all $O(n)$ earlier words to test whether each is a predecessor of `word`, deleting each of the $L = |w|$ characters and probing the hash map evaluates all valid predecessors in $O(L^2)$ time per word. As the sorted array is traversed, `dp` accumulates finalized chain lengths for every shorter length layer, and `maxLen` tracks the global maximum across all terminating words.

| Sorted Step | `word` | Candidate Deletions (`prev`) | Hits in `dp` | `dp[word]` | Running `maxLen` |
| :---: | :---: | :--- | :--- | :---: | :---: |
| 1 | `"a"` | `""` | none | 1 | 1 |
| 2 | `"b"` | `""` | none | 1 | 1 |
| 3 | `"ba"` | `"a"`, `"b"` | `dp["a"]=1`, `dp["b"]=1` | 2 | 2 |
| 4 | `"bca"` | `"ca"`, `"ba"`, `"bc"` | `dp["ba"]=2` | 3 | 3 |
| 5 | `"bda"` | `"da"`, `"ba"`, `"bd"` | `dp["ba"]=2` | 3 | 3 |
| 6 | `"bdca"` | `"dca"`, `"bca"`, `"bda"`, `"bdc"` | `dp["bca"]=3`, `dp["bda"]=3` | 4 | 4 |

<div class="callout keyidea">
<span class="label">Key idea</span>

Sorting by ascending word length topologically orders the predecessor DAG so every valid predecessor <code>prev</code> of length $|w| - 1$ is finalized before <code>word</code> is evaluated. Generating all $L$ single-character deletions and querying a hash map replaces $O(n)$ pairwise predecessor scans with $O(L)$ lookups per word, reducing total work from $O(n^2 \cdot L)$ to $O(n \log n + n \cdot L^2)$.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Every word forms a valid chain of length 1 by itself, so <code>dp[word]</code> must be initialized to <code>1</code> before testing deletions. For single-character words, deleting index 0 produces the empty string <code>""</code>, which is absent from <code>dp</code> and safely resolves to <code>0</code> via default lookup. Because the input may contain words that never extend any shorter word, the final answer is the global maximum across all map values rather than the last sorted entry.

</div>

```kotlin
words.sortBy { it.length }
val dp = mutableMapOf<String, Int>()
var maxLen = 1

for (word in words) {
    dp[word] = 1
    for (i in word.indices) {
        val prev = word.removeRange(i, i + 1)
        dp[word] = maxOf(dp[word]!!, (dp[prev] ?: 0) + 1)
    }
    maxLen = maxOf(maxLen, dp[word]!!)
}
return maxLen
```

**Why sort by length?** Every valid predecessor has length strictly less than the current word. Processing words in ascending order of length guarantees that `dp[prev]` is finalized before it is queried. This structure is the string analogue of the Longest Increasing Subsequence ([2.19](longest-increasing-subsequence.md)) recurrence.

## Approach 1: Sorted-length DP (reference implementation, optimal)

```kotlin
class LongestStringChain {
    /**
     * @param words input words
     * @return      longest chain length
     */
    fun longestStrChain(words: Array<String>): Int {
        words.sortBy { it.length }
        val dp = mutableMapOf<String, Int>()
        var maxLen = 1

        for (word in words) {
            dp[word] = 1
            for (i in word.indices) {
                val prev = word.removeRange(i, i + 1)
                dp[word] = maxOf(dp[word]!!, (dp[prev] ?: 0) + 1)
            }
            maxLen = maxOf(maxLen, dp[word]!!)
        }
        return maxLen
    }
}
```

```java
import java.util.*;

public class LongestStringChain {
    /**
     * @param words input words
     * @return      longest chain length
     */
    public int longestStrChain(String[] words) {
        Arrays.sort(words, (a, b) -> a.length() - b.length());
        Map<String, Integer> dp = new HashMap<>();
        int best = 1;

        for (String word : words) {
            int cur = 1;

            for (int i = 0; i < word.length(); i++) {
                String prev = word.substring(0, i) + word.substring(i + 1);
                cur = Math.max(cur, dp.getOrDefault(prev, 0) + 1);
            }
            dp.put(word, cur);
            best = Math.max(best, cur);
        }

        return best;
    }
}
```

```cpp
#include <vector>
#include <string>
#include <unordered_map>
#include <algorithm>

class LongestStringChain {
public:
    /**
     * @param words input words
     * @return      longest chain length
     */
    int longestStrChain(std::vector<std::string>& words) {
        std::sort(words.begin(), words.end(),
                  [](auto& a, auto& b) { return a.size() < b.size(); });

        std::unordered_map<std::string, int> dp;
        int best = 1;

        for (auto& word : words) {
            int cur = 1;

            for (int i = 0; i < (int)word.size(); i++) {
                std::string prev = word.substr(0, i) + word.substr(i + 1);
                if (dp.count(prev)) cur = std::max(cur, dp[prev] + 1);
            }
            dp[word] = cur;
            best = std::max(best, cur);
        }

        return best;
    }
};
```

```python
def longest_str_chain(words: list[str]) -> int:
    """
    @param words: input words
    @return:      longest chain length
    """
    dp = {}
    best = 1

    for word in sorted(words, key=len):
        cur = 1

        for i in range(len(word)):
            prev = word[:i] + word[i + 1:]
            cur = max(cur, dp.get(prev, 0) + 1)
        dp[word] = cur
        best = max(best, cur)

    return best
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param words input words
    /// @return      longest chain length
    pub fn longest_str_chain(mut words: Vec<String>) -> i32 {
        words.sort_by_key(String::len);
        let mut dp: HashMap<String, i32> = HashMap::new();
        let mut best = 1;

        for word in words {
            let chars: Vec<char> = word.chars().collect();
            let cur = (0..chars.len())
                .map(|i| {
                    let prev: String = chars[..i].iter().chain(&chars[i + 1..]).collect();
                    dp.get(&prev).map_or(0, |&v| v) + 1
                })
                .max()
                .unwrap_or(1);

            dp.insert(word, cur);
            best = best.max(cur);
        }

        best
    }
}
```

## Dry run

**Input:** `words = ["a","b","ba","bca","bda","bdca"]`.

```
sorted: a, b, ba, bca, bda, bdca.
a: prev "" -> 1.  b: 1.  ba: prev a -> 2 (or b -> 2).
bca: prev ba -> 3 (ca? no).  bda: prev ba -> 3.
bdca: prev bca -> 4 (bda -> 4 too).
Output: 4 ✓
```

## Complexity

**Time.** Let $n$ be the number of words, $L$ be the maximum word length ($L \le 16$), and $T(n, L)$ be the worst-case running time. Sorting takes $O(n \log n)$, and each of the $n$ words generates $L$ candidate predecessors of length $O(L)$ (giving $O(n \log n + n \cdot L^2)$ overall, dominated by the $O(n \cdot L^2)$ deletion-and-lookup work when $L^2 \ge \log n$):

$$
T(n, L) = O(n \cdot L^2)
$$

For each word in length-sorted order, slicing out one character and hashing the resulting length-$(L - 1)$ string runs $L$ times, avoiding an $O(n^2 \cdot L)$ pairwise comparison across all words.

**Space.** Let $S(n)$ denote the auxiliary memory used by the DP table. The hash map stores at most $n$ entries:

$$
S(n) = O(n)
$$

Each distinct word in `words` occupies one key-value entry in `dp` (holding $O(n \cdot L)$ characters in total when counting string storage).

## Variants and follow-ups

- **Longest Increasing Subsequence** ([2.19](longest-increasing-subsequence.md)): the numeric counterpart over ordered values.
- **Follow-up question:** "Why must predecessors be strictly shorter?" Each step in a chain inserts exactly one character, so sorting by ascending word length establishes a topological order in which every predecessor's state is finalized before it is referenced.
