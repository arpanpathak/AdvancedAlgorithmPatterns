# 12.15 Word Break II

> **Source**: [`src/main/kotlin/string/backtracking/WordBreak_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/backtracking/WordBreak_II.kt)
> **Pattern**: memoized sentence enumeration · **Core page**

## The Problem

Given a non-empty string `s` and a dictionary of distinct strings `wordDict`, insert spaces into `s` to construct sentences in which every space-separated word belongs to `wordDict`. Each dictionary word may be reused any number of times in a sentence, and all characters of `s` must be consumed in order with no overlap. Return all possible valid sentences in any order; if no valid segmentation exists, return an empty list `[]`.

- Constraints: $1 \le |s| \le 20$; $1 \le |\text{wordDict}| \le 1000$; strings consist of lowercase English letters.

## Examples

```
Input:  s = "catsanddog", wordDict = ["cat", "cats", "and", "sand", "dog"]
Output: ["cats and dog", "cat sand dog"]
Explanation: Two dictionary segmentations cover all 10 characters of s:
             "cat" + "sand" + "dog" -> "cat sand dog", and
             "cats" + "and" + "dog" -> "cats and dog".
```

```
Input:  s = "catsandog", wordDict = ["cats", "dog", "sand", "and", "cat"]
Output: []
Explanation: Matching prefix "cat" leaves "sandog" (whose prefix "sand" leaves "og"),
             and matching "cats" leaves "andog" (whose prefix "and" leaves "og").
             Because "og" cannot be formed from wordDict, no valid sentence exists.
```

<figure>
<img src="../figures/ch12_word_break_ii.svg" alt="Word Break II diagram"/>
</figure>

## Intuition: Backtracking Witness Generation over Dictionary Splits

Trace `s = "catsanddog"` with `wordDict = ["cat", "cats", "and", "sand", "dog"]`. From index `0`, two dictionary prefixes match: `"cat"` (advancing to `start = 3`, suffix `"sanddog"`) and `"cats"` (advancing to `start = 4`, suffix `"anddog"`). Both paths converge on index `7` (`"dog"`): once `"sand"` (`3..7`) computes and caches `memo[7] = ["dog"]`, the second branch `"and"` (`4..7`) reuses `memo[7]` directly without re-segmenting `"dog"`, combining to produce `"cat sand dog"` and `"cats and dog"`.

By contrast, unmemoized backtracking explores every dictionary-valid prefix cut from left to right. When an input contains many prefix factorizations that converge on an unsegmentable suffix (for example, `s = "aaaaaaaaaab"` with `wordDict = ["a", "aa", "aaa"]`), pure backtracking re-explores the failing suffix from index `start` exponentially many times before returning an empty list.

The structural invariant that eliminates redundant suffix exploration is **suffix-indexed optimal substructure**: for a string `s` of length $n$, the set of all valid sentences for the suffix `s[start..n)` depends *only* on the starting index `start`, never on how the prefix `s[0..start)` was partitioned. In the memoized algorithm, caching `memo[start]` as the complete list of valid suffix segmentations (including `[]` for dead-end suffixes) ensures each suffix index `start` is expanded at most once and reused in $O(1)$ lookup time on every subsequent arrival.

<div class="callout keyidea">
<span class="label">Key idea</span>

Whereas Word Break ([13.2](../ch13-tries/word-break.md)) computes a boolean reachability table, Word Break II lifts the same suffix recurrence into a witness generator: for every dictionary match `word = s[start..end)`, prepend `word` to every cached sentence in `memo[end]`. Caching empty lists `memo[start] = []` prunes repeated visits to dead-end suffixes in $O(1)$ time.

</div>

```kotlin
fun backtrack(start: Int, current: StringBuilder) {
    if (start == s.length) {
        result.add(current.toString().trim())
        return
    }

    for (end in start + 1..s.length) {
        val word = s.substring(start, end)
        if (word in wordSet) {
            current.append("$word ")
            backtrack(end, current)
            current.setLength(current.length - word.length - 1)
        }
    }
}
```

For `s = "catsanddog"` and `wordDict = ["cat", "cats", "and", "sand", "dog"]`, the memoized suffix table illustrates how both top-level prefixes share `memo[7]`:

| Suffix Index `start` | Substring `s[start..]` | Matching Prefix Cuts | Recursive Dependency | Cached `memo[start]` |
|----------------------|------------------------|----------------------|----------------------|----------------------|
| `10` | `""` | Base case | None | `[""]` |
| `7` | `"dog"` | `"dog"` (`7..10`) | `memo[10]` | `["dog"]` |
| `4` | `"anddog"` | `"and"` (`4..7`) | `memo[7]` (cache hit) | `["and dog"]` |
| `3` | `"sanddog"` | `"sand"` (`3..7`) | `memo[7]` (cache hit) | `["sand dog"]` |
| `0` | `"catsanddog"` | `"cat"` (`0..3`), `"cats"` (`0..4`) | `memo[3]`, `memo[4]` | `["cat sand dog", "cats and dog"]` |

<div class="callout warn">
<span class="label">Base-case sentinel trap</span>

In the memoized formulation, the base case `start == s.length` must return a one-element list containing the empty string `[""]`, *not* an empty list `[]`. An empty list `[]` represents an infeasible suffix (zero valid ways), which would cause the `for (suffix in solve(end))` loop to execute zero times and drop every valid sentence.

</div>

## Approach 1: Unmemoized Backtracking

Pure backtracking explores every valid split from left to right without caching suffix results, as shown in the Kotlin implementation below. When multiple prefixes converge on the same suffix index, unmemoized recursion recomputes that suffix repeatedly.

## Approach 2: Memoized Suffix Dynamic Programming (Optimal for Repeated Suffixes)

Caching `memo[start]` as the complete list of valid sentences for the suffix `s[start..]` ensures that each suffix index is solved at most once, following the top-down memoization pattern from [2.0](../ch02-dynamic-programming/pattern-primer.md). The Java, C++, Python, and Rust implementations below use this memoized formulation.

```kotlin
class WordBreak_II {
    /**
     * @param s        input string
     * @param wordDict dictionary
     * @return         all valid segmentations
     */
    fun wordBreak(s: String, wordDict: List<String?>?): List<String> {
        val set = wordDict?.toSet() ?: emptySet()
        val result = mutableListOf<String>()

        fun permute(i: Int, current: StringBuilder) {
            if (i == s.length) {
                result.add(current.toString().trim())
                return
            }

            for (end in i + 1..s.length) {
                val word = s.substring(i, end)
                if (word in set) {
                    current.append(word).append(' ')
                    permute(end, current)
                    current.setLength(current.length - word.length - 1)
                }
            }
        }

        permute(0, StringBuilder())
        return result
    }
}
```

```java
import java.util.*;

public class WordBreakII {
    private Map<Integer, List<String>> memo = new HashMap<>();

    private List<String> solve(String s, Set<String> set, int start) {
        if (memo.containsKey(start)) return memo.get(start);
        if (start == s.length()) return Arrays.asList("");

        List<String> result = new ArrayList<>();

        for (int end = start + 1; end <= s.length(); end++) {
            String word = s.substring(start, end);
            if (set.contains(word)) {
                for (String suffix : solve(s, set, end)) {
                    result.add(word + (suffix.isEmpty() ? "" : " " + suffix));
                }
            }
        }
        memo.put(start, result);
        return result;
    }

    /**
     * @param s        input string
     * @param wordDict dictionary
     * @return         all valid segmentations
     */
    public List<String> wordBreak(String s, List<String> wordDict) {
        return solve(s, new HashSet<>(wordDict), 0);
    }
}
```

```cpp
#include <string>
#include <vector>
#include <unordered_set>

class WordBreakII {
public:
    /**
     * @param s        input string
     * @param wordDict dictionary
     * @return         all valid segmentations
     */
    std::vector<std::string> wordBreak(std::string s, std::vector<std::string>& wordDict) {
        std::unordered_set<std::string> set(wordDict.begin(), wordDict.end());
        std::unordered_map<int, std::vector<std::string>> memo;

        std::function<std::vector<std::string>(int)> solve = [&](int start) {
            if (memo.count(start)) return memo[start];
            if (start == (int)s.size()) return std::vector<std::string>{""};

            std::vector<std::string> result;

            for (int end = start + 1; end <= (int)s.size(); end++) {
                std::string word = s.substr(start, end - start);
                if (set.count(word)) {
                    for (auto& suffix : solve(end)) {
                        result.push_back(word + (suffix.empty() ? "" : " " + suffix));
                    }
                }
            }

            return memo[start] = result;
        };

        return solve(0);
    }
};
```

```python
from functools import lru_cache

def word_break(s: str, word_dict: list[str]) -> list[str]:
    """
    @param s:        input string
    @param word_dict: dictionary
    @return:         all valid segmentations
    """
    word_set = set(word_dict)

    @lru_cache(None)
    def solve(start: int) -> list[str]:
        if start == len(s):
            return [""]

        sentences = []

        for end in range(start + 1, len(s) + 1):
            word = s[start:end]
            if word in word_set:
                for suffix in solve(end):
                    sentences.append(word + ("" if not suffix else " " + suffix))

        return sentences

    return solve(0)
```

```rust
use std::collections::{HashMap, HashSet};

impl Solution {
    /// @param s        input string
    /// @param word_dict dictionary
    /// @return         all valid segmentations
    pub fn word_break(s: String, word_dict: Vec<String>) -> Vec<String> {
        let set: HashSet<&str> = word_dict.iter().map(|w| w.as_str()).collect();
        let bytes: Vec<char> = s.chars().collect();

        fn solve(bytes: &Vec<char>, set: &HashSet<&str>, start: usize,
                 memo: &mut HashMap<usize, Vec<String>>) -> Vec<String> {
            if let Some(v) = memo.get(&start) { return v.clone(); }
            if start == bytes.len() { return vec![String::new()]; }

            let mut result = Vec::new();
            let mut word = String::new();

            for end in start..bytes.len() {
                word.push(bytes[end]);
                if set.contains(word.as_str()) {
                    for suffix in solve(bytes, set, end + 1, memo) {
                        if suffix.is_empty() { result.push(word.clone()); }
                        else { result.push(format!("{} {}", word, suffix)); }
                    }
                }
            }
            memo.insert(start, result.clone());
            result
        }

        solve(&bytes, &set, 0, &mut HashMap::new())
    }
}
```

## Dry run

**Input:** `s = "catsanddog", wordDict = ["cat","cats","and","sand","dog"]`.

```
start 0: "cat" in set -> recurse(3).  "cats" in set -> recurse(4).
  (3): "sand" -> (7): "dog" -> (10): [""] -> "sand dog".  => "cat sand dog"
  (4): "and" -> (7): "dog" -> => "cats and dog"
Output: ["cats and dog","cat sand dog"] ✓
```

## Complexity

Let $n$ denote the length of the input string `s`.

**Time.** Because a string of length $n$ can have up to $2^{n-1}$ valid segmentations in the worst case (for example, `s = "aaa..."` with dictionary `["a", "aa", ...]`), output-sensitive enumeration with memoization takes:

$$
T = O(n \cdot 2^n)
$$

This bound reflects constructing up to $2^{n-1}$ valid sentences of length $O(n)$, while `memo[start]` prevents repeated work on shared or dead-end suffixes.

**Space.** Storing the memoization table and the output sentences requires:

$$
S = O(n \cdot 2^n)
$$

Each cached suffix list and the returned output together hold up to $O(2^n)$ sentences of length $O(n)$, while the call stack itself has depth at most $O(n)$.

## Variants and Follow-Ups

**Word Break** ([13.2](../ch13-tries/word-break.md)) is the corresponding boolean feasibility problem, which runs in polynomial $O(n^2)$ time because it tracks only reachability rather than constructing all witness strings.

Memoization is particularly valuable when an input contains dead-end suffixes (suffixes that cannot be segmented at all) reached via many different prefix combinations: without caching, backtracking re-explores the failing suffix exponentially many times, whereas `memo[start] = []` records the dead end once and prunes all subsequent arrivals in $O(1)$ time. Under the small constraint $|s| \le 20$, unmemoized backtracking can still pass, but memoizing `memo[start]` is the robust general solution.
