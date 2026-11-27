# 2.24 Delete Operations For Two Strings

> **Source:** [`src/main/kotlin/string/dynamic_programming/DeleteOperationsForTwoStrings.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/dynamic_programming/DeleteOperationsForTwoStrings.kt)
> **Pattern:** LCS to deletions · **Core page**

## The Problem

Given two strings `word1` and `word2`, determine the minimum number of single-character deletions required to make the two strings identical. In each step, a single character may be deleted from either string.

- Constraints: $1 \le |\text{word1}|, |\text{word2}| \le 500$.

## Examples

```
Example 1
Input:  word1 = "sea", word2 = "eat"
Output: 2
Explanation:
  Deleting 's' from "sea" leaves "ea", and deleting 't' from "eat" leaves "ea".
  The longest common subsequence "ea" has length 2, so the minimum number of
  deletions is 3 + 3 - 2 * 2 = 2.

Example 2
Input:  word1 = "leetcode", word2 = "etco"
Output: 4
Explanation:
  "etco" is already a subsequence of "leetcode". Deleting 'l', 'e', 'd', and 'e'
  from "leetcode" (4 deletions) and 0 characters from "etco" makes both strings
  identical (8 + 4 - 2 * 4 = 4).
```

<figure>
<img src="../figures/ch02_delete_operations_for_two_strings.svg" alt="Delete Operations For Two Strings diagram"/>
</figure>

## Intuition: Deleting Everything Outside the LCS

Consider the first example, `word1 = "sea"` (length $m = 3$) and `word2 = "eat"` (length $n = 3$). To make both strings identical using deletions alone, the characters left standing in `word1` and `word2` must form the same sequence in the same relative order. Here `"ea"` is the longest shared subsequence (length $2$): keeping `"ea"` requires deleting `'s'` from `"sea"` ($3 - 2 = 1$ deletion) and deleting `'t'` from `"eat"` ($3 - 2 = 1$ deletion), for a total of $2$ deletions. Every character preserved in that shared subsequence saves one deletion in each string.

Let $m = |\text{word1}|$ and $n = |\text{word2}|$ denote the string lengths, and let $i \in \{0, 1, \dots, m\}$ and $j \in \{0, 1, \dots, n\}$ index prefix lengths of `word1` and `word2`. An exhaustive recursive search that branches on deleting either `word1[i - 1]` or `word2[j - 1]` at every character mismatch explores $O(2^{m + n})$ states in the worst case, which is intractable for strings of length up to 500. A greedy heuristic that always deletes from one fixed string (or from whichever string is currently shorter or longer) on a mismatch also fails. For example, given `word1 = "ab"` and `word2 = "xab"`, deleting from `word1` when `'a' != 'x'` removes both `'a'` and `'b'` and forces 5 total deletions, whereas deleting `'x'` from `word2` equalizes both strings in a single operation.

Two strings become identical through deletions if and only if the characters retained in both strings form a **common subsequence**, and every remaining character is removed. Minimizing the total number of deletions is therefore equivalent to maximizing the length of the retained common subsequence. Writing $w_1 = \text{word1}$ (of length $|w_1| = m$), $w_2 = \text{word2}$ (of length $|w_2| = n$), and letting $\text{LCS}(w_1, w_2)$ denote the length of their longest common subsequence, the minimum number of deletions is given by:

$$
\text{answer} = |w_1| + |w_2| - 2 \cdot \text{LCS}(w_1, w_2)
$$

In the algorithm, this identity means the dynamic programming table computes only the maximum shared subsequence length `dp[m][n]` and converts it into the exact deletion count with a single arithmetic expression at the end.

<div class="callout keyidea">
<span class="label">Key idea</span>

Minimizing character deletions is algebraically dual to maximizing retained characters: every character preserved in a common subsequence of length $L$ avoids one deletion in <code>word1</code> and one deletion in <code>word2</code>, so the total deletion cost is strictly $(|w_1| - L) + (|w_2| - L) = |w_1| + |w_2| - 2L$.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Omitting the factor of 2 in <code>m + n - 2 * LCS</code> undercounts the savings from shared characters because each LCS character is retained in both strings rather than in one. When the two strings share no common characters (<code>LCS = 0</code>), the formula correctly returns <code>m + n</code> (deleting every character from both strings); when the strings are identical (<code>LCS = m = n</code>), it correctly returns <code>0</code>.

</div>

### State Progression Table

For `word1 = "sea"` and `word2 = "eat"`, the LCS table `dp[i][j]` evolves row by row as follows, where `dp[i][j]` stores the longest common subsequence length of `word1[0..i)` and `word2[0..j)`:

| Row `i` (`word1[i-1]`) | `""` (`j=0`) | `e` (`j=1`) | `a` (`j=2`) | `t` (`j=3`) | Dominant Row Transition |
|---|---|---|---|---|---|
| `0` (`""`) | 0 | 0 | 0 | 0 | Empty prefix base case |
| `1` (`s`) | 0 | 0 | 0 | 0 | `'s'` matches no character in `"eat"` |
| `2` (`e`) | 0 | **1** | 1 | 1 | Match `'e'` at `(2,1)`: `dp[1][0] + 1 = 1` |
| `3` (`a`) | 0 | 1 | **2** | 2 | Match `'a'` at `(3,2)`: `dp[2][1] + 1 = 2` |

At completion, `dp[3][3] = 2`, yielding $3 + 3 - 2 \cdot 2 = 2$ deletions (`'s'` from `"sea"` and `'t'` from `"eat"`).

The repository implementation computes this longest common subsequence directly using the dynamic programming formulation from [2.3](longest-common-subsequence.md):

```kotlin
val dp = Array(word1.length + 1) { IntArray(word2.length + 1) }

for (i in 1..word1.length) {
    for (j in 1..word2.length) {
        dp[i][j] = when {
            word1[i - 1] == word2[j - 1] -> dp[i - 1][j - 1] + 1   // extend the LCS
            else -> maxOf(dp[i - 1][j], dp[i][j - 1])              // skip one char
        }
    }
}
return word1.length + word2.length - 2 * dp[word1.length][word2.length]
```

The recurrence reflects the standard longest common subsequence structure. When `word1[i - 1]` and `word2[j - 1]` match, the pair extends the optimal common subsequence of the preceding prefixes by one character, yielding `dp[i - 1][j - 1] + 1`. When the characters differ, at least one of them cannot appear at the end of a common subsequence of the two prefixes, so the table retains the larger value between omitting `word1[i - 1]` (`dp[i - 1][j]`) and omitting `word2[j - 1]` (`dp[i][j - 1]`). This uses the same two-dimensional table structure as [2.2](minimum-edit-distance.md), restricted to a deletions-only cost model.

The factor of two in `2 * LCS` follows directly from counting removals in each string separately. Every character preserved in the longest common subsequence is spared from deletion in `word1` and spared from deletion in `word2`. Consequently, `word1` requires $|w_1| - \text{LCS}(w_1, w_2)$ deletions and `word2` requires $|w_2| - \text{LCS}(w_1, w_2)$ deletions, summing to $|w_1| + |w_2| - 2 \cdot \text{LCS}(w_1, w_2)$.

## Approach 1: Direct Deletion Dynamic Programming

One can define `dp[i][j]` directly as the minimum number of deletions needed to equalize `word1[0..i-1]` and `word2[0..j-1]`, initializing `dp[i][0] = i` and `dp[0][j] = j`. On a character match, `dp[i][j] = dp[i - 1][j - 1]`; on a mismatch, `dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1])`. This formulation populates a table of identical dimensions and achieves the same asymptotic bounds as the LCS reduction, differing only in whether the table stores minimum deletions or maximum retained length.

## Approach 2: LCS Reduction (Repository Implementation, Optimal)

```kotlin
class DeleteOperationsForTwoStrings {
    /**
     * @param word1 first string
     * @param word2 second string
     * @return      minimum deletions to make them equal
     */
    fun minDistance(word1: String, word2: String): Int {
        val dp = Array(word1.length + 1) { IntArray(word2.length + 1) }   // LCS lengths

        for (i in 1..word1.length) {
            for (j in 1..word2.length) {
                dp[i][j] = when {
                    word1[i - 1] == word2[j - 1] -> dp[i - 1][j - 1] + 1
                    else -> maxOf(dp[i - 1][j], dp[i][j - 1])
                }
            }
        }

        return word1.length + word2.length - 2 * dp[word1.length][word2.length]
    }
}
```

```java
public class DeleteOperationsForTwoStrings {
    /**
     * @param word1 first string
     * @param word2 second string
     * @return      minimum deletions to make them equal
     */
    public int minDistance(String word1, String word2) {
        int m = word1.length(), n = word2.length();
        int[][] dp = new int[m + 1][n + 1];          // LCS lengths

        for (int i = 1; i <= m; i++) {
            for (int j = 1; j <= n; j++) {
                if (word1.charAt(i - 1) == word2.charAt(j - 1)) {
                    dp[i][j] = dp[i - 1][j - 1] + 1;
                } else {
                    dp[i][j] = Math.max(dp[i - 1][j], dp[i][j - 1]);
                }
            }
        }

        return m + n - 2 * dp[m][n];
    }
}
```

```cpp
#include <string>
#include <vector>
#include <algorithm>

class DeleteOperationsForTwoStrings {
public:
    /**
     * @param word1 first string
     * @param word2 second string
     * @return      minimum deletions to make them equal
     */
    int minDistance(std::string word1, std::string word2) {
        int m = word1.size(), n = word2.size();
        std::vector<std::vector<int>> dp(m + 1, std::vector<int>(n + 1, 0));   // LCS lengths

        for (int i = 1; i <= m; i++) {
            for (int j = 1; j <= n; j++) {
                if (word1[i - 1] == word2[j - 1]) dp[i][j] = dp[i - 1][j - 1] + 1;
                else dp[i][j] = std::max(dp[i - 1][j], dp[i][j - 1]);
            }
        }

        return m + n - 2 * dp[m][n];
    }
};
```

```python
def min_distance(word1: str, word2: str) -> int:
    """
    @param word1: first string
    @param word2: second string
    @return:      minimum deletions to make them equal
    """
    m, n = len(word1), len(word2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]   # LCS lengths

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if word1[i - 1] == word2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])

    return m + n - 2 * dp[m][n]
```

```rust
impl Solution {
    /// @param word1 first string
    /// @param word2 second string
    /// @return      minimum deletions to make them equal
    pub fn min_distance(word1: String, word2: String) -> i32 {
        let (b1, b2) = (word1.as_bytes(), word2.as_bytes());
        let (m, n) = (b1.len(), b2.len());
        let mut dp = vec![vec![0; n + 1]; m + 1];   // LCS lengths

        for i in 1..=m {
            for j in 1..=n {
                if b1[i - 1] == b2[j - 1] {
                    dp[i][j] = dp[i - 1][j - 1] + 1;
                } else {
                    dp[i][j] = dp[i - 1][j].max(dp[i][j - 1]);
                }
            }
        }
        (m + n - 2 * dp[m][n]) as i32
    }
}
```

## Dry Run

**Input:** `word1 = "sea"`, `word2 = "eat"`.

```
LCS table:
    ""  e  a  t
""   0  0  0  0
s    0  0  0  0
e    0  1  1  1
a    0  1  2  2

Row transitions:
i=1 ('s'): j=1 ('e'): mismatch -> max(0, 0) = 0;  j=2 ('a'): 0;               j=3 ('t'): 0
i=2 ('e'): j=1 ('e'): match    -> dp[1][0]+1 = 1; j=2 ('a'): max(0, 1) = 1;   j=3 ('t'): max(0, 1) = 1
i=3 ('a'): j=1 ('e'): mismatch -> max(1, 0) = 1;  j=2 ('a'): dp[2][1]+1 = 2;  j=3 ('t'): max(1, 2) = 2

LCS("sea", "eat") = 2 ("ea")
answer = 3 + 3 - 2 * 2 = 2
```

The completed table determines that the longest common subsequence is `"ea"`, which has length 2. Retaining `"ea"` requires deleting `'s'` from `"sea"` and `'t'` from `"eat"`, giving 2 deletions in total. The identity $m + n - 2 \cdot \text{LCS}$ translates the LCS length into the exact deletion count that a direct deletion-cost recurrence would produce.

## Complexity

Let $m = |\text{word1}|$ and $n = |\text{word2}|$ denote the lengths of the two input strings.

**Time.** Filling the $(m + 1) \times (n + 1)$ table performs constant work per cell:

$$
T(m, n) = O(m \cdot n)
$$

Each of the $(m + 1)(n + 1)$ cells is computed once in $O(1)$ time by inspecting `word1[i - 1]`, `word2[j - 1]`, and at most two adjacent table entries.

**Space.** Storing the full dynamic programming table requires quadratic space, though retaining only the previous and current rows reduces auxiliary space to $O(\min(m, n))$:

$$
S(m, n) = O(m \cdot n)
$$

The table stores $(m + 1)(n + 1)$ integer LCS lengths in memory, and keeping only two active rows reduces the working buffer to the shorter string's length plus one.

## Variants and Follow-Ups

- **Longest Common Subsequence ([2.3](longest-common-subsequence.md)):** The underlying dynamic programming engine wrapped by this reduction.
- **Edit Distance ([2.2](minimum-edit-distance.md)):** The three-operation generalization permitting insertions, deletions, and substitutions.
- **Formulating the problem via LCS rather than direct deletion DP:** Two strings become equal through deletions precisely by preserving a common subsequence. Maximizing the preserved subsequence is algebraically dual to minimizing the discarded characters. Expressing the solution in terms of the LCS isolates the shared structural skeleton of the two strings and reduces the problem to a canonical recurrence.
