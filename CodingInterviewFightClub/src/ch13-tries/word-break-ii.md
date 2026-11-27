# 13.8 Word Break II

> **Source:** [`src/main/kotlin/string/backtracking/WordBreak_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/backtracking/WordBreak_II.kt)
> **Pattern:** prefix backtracking · **Core page**

## The Problem

Given a non-empty string `s` and a dictionary `wordDict` of unique non-empty strings, return **all possible sentences** formed by partitioning `s` contiguously from start to end into a sequence of dictionary words separated by single spaces (with no leading or trailing spaces).

Each dictionary word in `wordDict` may be reused any number of times in a sentence, and dictionary words need not all appear. Output sentences may be returned in any order; if no valid segmentation covers all of `s`, return an empty list `[]`.

- Constraints: $1 \le |s| \le 20$; all dictionary words are unique, non-empty, and consist of lowercase English letters (`'a'` through `'z'`).

## Examples

**Example 1**

```
Input:  s = "catsanddog", wordDict = ["cat", "cats", "and", "sand", "dog"]
Output: ["cats and dog", "cat sand dog"]
```

Explanation: Two distinct segmentations partition `"catsanddog"` completely using dictionary words:
- `"cat"` (`s[0..2]`) + `"sand"` (`s[3..6]`) + `"dog"` (`s[7..9]`) yields `"cat sand dog"`.
- `"cats"` (`s[0..3]`) + `"and"` (`s[4..6]`) + `"dog"` (`s[7..9]`) yields `"cats and dog"`.

Both paths cover all 10 characters with no remainder.

**Example 2**

```
Input:  s = "pineapplepenapple", wordDict = ["apple", "pen", "applepen", "pine", "pineapple"]
Output: ["pine apple pen apple", "pineapple pen apple", "pine applepen apple"]
```

Explanation: Every valid segmentation reuses `"apple"` at the end (`s[12..16]`):
- `"pine"` (`0..3`) + `"apple"` (`4..8`) + `"pen"` (`9..11`) + `"apple"` (`12..16`) yields `"pine apple pen apple"`.
- `"pine"` (`0..3`) + `"applepen"` (`4..11`) + `"apple"` (`12..16`) yields `"pine applepen apple"`.
- `"pineapple"` (`0..8`) + `"pen"` (`9..11`) + `"apple"` (`12..16`) yields `"pineapple pen apple"`.

**Example 3**

```
Input:  s = "catsandog", wordDict = ["cats", "dog", "sand", "and", "cat"]
Output: []
```

Explanation: Both `"cat" + "sand"` and `"cats" + "and"` leave the remaining suffix `"og"`, which cannot be formed from `wordDict`. Because no complete segmentation exists, the output is `[]`.

<figure>
<img src="../figures/ch13_word_break_ii.svg" alt="Word Break II diagram"/>
</figure>

## Intuition: Extending Word Break from Reachability to Path Enumeration

Trace `s = "catsanddog"` with `wordDict = ["cat", "cats", "and", "sand", "dog"]`. Starting at index `0`, two prefixes match dictionary words: `"cat"` (indices `0..2`, advancing to index `3`) and `"cats"` (indices `0..3`, advancing to index `4`). From index `3`, matching `"sand"` lands on index `7` (`"dog"`); from index `4`, matching `"and"` lands on the exact same index `7` (`"dog"`). Both branches complete with `"dog"` at index `10`, emitting `"cat sand dog"` and `"cats and dog"`.

Word Break ([13.2](word-break.md)) answers a boolean reachability query ("does at least one valid segmentation exist?"), so memoizing a single boolean per index collapses overlapping subproblems into $O(n^2)$ time, where $n = |s|$ denotes the length of `s`. Word Break II asks for **every valid sentence**, meaning overlapping suffix paths cannot be merged into one boolean: because index `7` is reachable through both `"cat sand"` and `"cats and"`, both prefixes must be paired with every valid segmentation of `s[7..]`.

Generating all $2^{|s| - 1}$ possible space placements across the $|s| - 1$ gaps between characters and filtering afterward wastes exponential work on prefixes that do not exist in `wordDict`. Prefix backtracking prunes invalid prefixes immediately: at index `i`, test each substring `s[i..j]` ($i \le j < |s|$) against the dictionary `HashSet` (or walk a trie), and recurse to `j + 1` **only when `s[i..j]` is a valid dictionary word**:

<div class="callout keyidea">
<span class="label">Key idea</span>

Prefix backtracking maintains a single mutable path buffer (`StringBuilder` or token list) across the recursion tree. Recording `originalLength` before appending `prefix + " "` and restoring `current.setLength(originalLength)` after the recursive call returns enforces an exact undo invariant without allocating intermediate sentence copies at internal nodes.

</div>

For `s = "catsanddog"` and `wordDict = ["cat", "cats", "and", "sand", "dog"]`, the table below tracks the mutable buffer state across every matched split and rollback:

| Step | Call `i` | Matched `s[i..j]` | `current` Buffer After Append | Action / Outcome |
|------|----------|-------------------|-------------------------------|------------------|
| `1` | `0` | `"cat"` (`0..2`) | `"cat "` | Recurse `i = 3` |
| `2` | `3` | `"sand"` (`3..6`) | `"cat sand "` | Recurse `i = 7` |
| `3` | `7` | `"dog"` (`7..9`) | `"cat sand dog "` | `i == 10` -> emit `"cat sand dog"` |
| `4` | `3` | undo `"sand "` | `"cat "` | No more matches at `i = 3` |
| `5` | `0` | undo `"cat "`, match `"cats"` (`0..3`) | `"cats "` | Recurse `i = 4` |
| `6` | `4` | `"and"` (`4..6`) | `"cats and "` | Recurse `i = 7` |
| `7` | `7` | `"dog"` (`7..9`) | `"cats and dog "` | `i == 10` -> emit `"cats and dog"` |

```kotlin
fun permute(i: Int, current: StringBuilder) {
    if (i == s.length) { result.add(current.toString().trim()); return }

    for (j in i until s.length) {
        val prefix = s.substring(i, j + 1)
        if (set.contains(prefix)) {
            val originalLength = current.length
            current.append(prefix).append(" ")
            permute(j + 1, current)
            current.setLength(originalLength)     // undo
        }
    }
}
```

<div class="callout warn">
<span class="label">Dead-suffix trap</span>

When `|s|` is larger than 20 and `s` ends in an unsegmentable character (for example, `"aaaa...aaab"` with dictionary `["a", "aa", "aaa"]`), plain backtracking explores $O(2^{|s|})$ prefixes before failing at the final character. Under the constraint $|s| \le 20$ direct backtracking is fast; for larger inputs, either memoize `memo[i]: List<String>` or precompute the boolean reachability table from [13.2](word-break.md) to skip dead suffixes in $O(1)$ time.

</div>

**Trailing-space finalization:** Appending a trailing space after every matched word keeps the recursive step uniform without branching on whether the current word is the first or last token. When `i == s.length`, invoking `.trim()` removes the single trailing space to produce the finalized sentence.

## Approach 1: Dynamic Programming Reachability with Reconstruction

Computing the boolean `dp[i]` reachability table from [13.2](word-break.md) alongside lists of valid predecessor indices per position, followed by a depth-first traversal over those back-edges, also solves the problem and prunes dead suffixes early, at the cost of additional bookkeeping at small string lengths.

## Approach 2: Prefix Backtracking (Repository Version, Optimal)

```kotlin
class WordBreak_II {
    /**
     * @param s        the string to segment
     * @param wordDict dictionary words
     * @return         all sentences formed by valid segmentations
     */
    fun wordBreak(s: String, wordDict: List<String?>?): List<String> {
        val set = wordDict?.toSet() ?: emptySet()
        val result = mutableListOf<String>()

        fun permute(i: Int, current: StringBuilder) {
            if (i == s.length) {
                result.add(current.toString().trim())
                return
            }

            for (j in i until s.length) {
                val prefix = s.substring(i, j + 1)
                if (set.contains(prefix)) {
                    val originalLength = current.length
                    current.append(prefix).append(" ")
                    permute(j + 1, current)
                    current.setLength(originalLength)   // undo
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
    /**
     * @param s        the string to segment
     * @param wordDict dictionary words
     * @return         all sentences formed by valid segmentations
     */
    public List<String> wordBreak(String s, List<String> wordDict) {
        Set<String> set = new HashSet<>(wordDict);
        List<String> result = new ArrayList<>();
        backtrack(s, 0, new StringBuilder(), set, result);
        return result;
    }

    private void backtrack(String s, int i, StringBuilder cur, Set<String> set, List<String> result) {
        if (i == s.length()) {
            result.add(cur.toString().trim());
            return;
        }

        for (int j = i; j < s.length(); j++) {
            String prefix = s.substring(i, j + 1);
            if (set.contains(prefix)) {
                int len = cur.length();
                cur.append(prefix).append(' ');
                backtrack(s, j + 1, cur, set, result);
                cur.setLength(len);                       // undo
            }
        }
    }
}
```

```cpp
#include <string>
#include <unordered_set>
#include <vector>

class WordBreakII {
    void backtrack(const std::string& s, int i, std::string cur,
                   const std::unordered_set<std::string>& set,
                   std::vector<std::string>& result) {
        if (i == (int)s.size()) {
            result.push_back(cur.substr(0, cur.size() - 1));   // drop the trailing space
            return;
        }

        for (int j = i; j < (int)s.size(); j++) {
            std::string prefix = s.substr(i, j - i + 1);
            if (set.count(prefix)) {
                backtrack(s, j + 1, cur + prefix + " ", set, result);
            }
        }
    }

public:
    /**
     * @param s        the string to segment
     * @param wordDict dictionary words
     * @return         all sentences formed by valid segmentations
     */
    std::vector<std::string> wordBreak(std::string s, std::vector<std::string>& wordDict) {
        std::unordered_set<std::string> set(wordDict.begin(), wordDict.end());
        std::vector<std::string> result;
        backtrack(s, 0, "", set, result);
        return result;
    }
};
```

```python
def word_break(s: str, word_dict: list[str]) -> list[str]:
    """
    @param s:        the string to segment
    @param word_dict: dictionary words
    @return:         all sentences formed by valid segmentations
    """
    words = set(word_dict)
    result = []

    def backtrack(i: int, cur: list[str]) -> None:
        if i == len(s):
            result.append(" ".join(cur))
            return

        for j in range(i, len(s)):
            prefix = s[i:j + 1]
            if prefix in words:
                cur.append(prefix)
                backtrack(j + 1, cur)
                cur.pop()                       # undo

    backtrack(0, [])
    return result
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param s        the string to segment
    /// @param word_dict dictionary words
    /// @return         all sentences formed by valid segmentations
    pub fn word_break(s: String, word_dict: Vec<String>) -> Vec<String> {
        let words: HashSet<&str> = word_dict.iter().map(|w| w.as_str()).collect();
        let mut result = Vec::new();
        let mut cur = Vec::new();

        fn backtrack(s: &str, i: usize, words: &HashSet<&str>,
                     cur: &mut Vec<String>, result: &mut Vec<String>) {
            if i == s.len() {
                result.push(cur.join(" "));
                return;
            }

            for j in (i + 1)..=s.len() {
                let prefix = &s[i..j];
                if words.contains(prefix) {
                    cur.push(prefix.to_string());
                    backtrack(s, j, words, cur, result);
                    cur.pop();                          // undo
                }
            }
        }

        backtrack(&s, 0, &words, &mut cur, &mut result);
        result
    }
}
```

## Dry Run

**Input:** `s = "catsanddog"`, `wordDict = ["cat","cats","and","sand","dog"]`.

```
backtrack(0, ""): prefixes: "c","ca","cat" ✓ -> append "cat ".  backtrack(3, "cat ").
  backtrack(3): "s","sa","san","sand" ✓ -> append "sand ".  backtrack(7, "cat sand ").
    backtrack(7): "d","do","dog" ✓ -> append "dog ".  backtrack(10, ...): i == 10 -> add "cat sand dog" ✓.
  undo "sand ".  "sands" ✗, "sandsa" ✗ ... no more at index 3.
undo "cat ".  "cats" ✓ -> append "cats ".  backtrack(4, "cats ").
  backtrack(4): "a","an","and" ✓ -> append "and ".  backtrack(7, "cats and ").
    backtrack(7): "dog" ✓ -> add "cats and dog" ✓.

Output: ["cats and dog", "cat sand dog"] ✓
```

The two valid segmentations diverge at index $3$ (`"cat"` versus `"cats"`) and reconverge at index $7$ (`"dog"`). Restoring the buffer via `setLength(originalLength)` (or `pop()` in token-list implementations) allows the recursion to explore both branches from the same shared prefix state, adhering to the backtracking contract in [12.0](../ch12-backtracking/pattern-primer.md).

## Complexity

**Time.** Let $|s|$ be the length of the input string. Worst-case time is exponential and output-sensitive, proportional to the number of valid segmentations multiplied by $|s|$:

$$
T = O(\text{number of valid sentences} \times |s|)
$$

In the algorithm, each leaf reached at `i == s.length` copies the accumulated `current` buffer of length $O(|s|)$ into `result`, while invalid prefixes are pruned before recursing.

**Space.** Memory holds the recursion stack of depth at most $|s|$, the single mutable path buffer of length $O(|s|)$, and the output list of all valid sentences:

$$
S = O(|s| + \text{output})
$$

Reusing one `StringBuilder` via `setLength(originalLength)` avoids allocating intermediate sentence copies at internal recursion frames.

## Variants and Follow-Ups

- **Word Break** ([13.2](word-break.md)): The boolean dynamic programming formulation that this problem extends into full path enumeration.
- **Palindrome Partitioning** ([12.5](../ch12-backtracking/palindrome-partitioning.md)): Shares the same prefix-backtracking recursion structure, replacing dictionary membership tests with palindrome checks.
- **Follow-up question:** *When does memoized dynamic programming outperform plain backtracking?* For longer strings ($|s| > 30$) with dense dictionaries, overlapping suffixes are recomputed across distinct prefix splits. Caching `memo[i]` as the list of valid sentences for `s[i..]` collapses repeated suffix work, whereas unmemoized backtracking remains clean and sufficient under the $|s| \le 20$ constraint.
