# 2.3 Longest Common Subsequence

> **Source:** [`src/main/kotlin/google/GoogleCheatSheet_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/google/GoogleCheatSheet_II.kt) (the LCS block) · [`src/main/kotlin/string/dynamic_programming/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/string/dynamic_programming/)
> **Pattern:** 2D dynamic programming on string prefixes · **Core page**

## The Problem

Given two strings `s` (length $m$) and `t` (length $n$), return the length of their **longest common subsequence**: the longest sequence of characters that appears in *both* strings in the same relative order, **not necessarily contiguously**.

- Constraints: $1 \le m, n \le 10^3$.

## Examples

```
Example 1
Input:  s = "abcde", t = "ace"
Output: 3
Explanation:
  Characters at indices 0, 2, 4 of "abcde" form "ace", matching all 3
  characters of t in relative order. No longer common subsequence is possible.

Example 2
Input:  s = "AGGTAB", t = "GXTXAYB"
Output: 4
Explanation:
  The characters 'G', 'T', 'A', 'B' appear in both strings in order
  (A[G]G[T][A][B] and [G]X[T]X[A]Y[B]), giving length 4.

Example 3
Input:  s = "abc", t = "def"
Output: 0
Explanation:
  The two strings share no characters, so only the empty subsequence
  (length 0) is common to both.
```

<figure>
<img src="../figures/ch02_longest_common_subsequence.svg" alt="Longest Common Subsequence diagram"/>
</figure>

## Intuition: Match or Skip on Prefixes

Consider aligning `s = "abcde"` and `t = "ace"` from their trailing characters. Because both strings end in `'e'`, matching that shared character locks in `1` element of the subsequence and reduces the remaining problem to `"abcd"` and `"ac"`. Next, `'d'` and `'c'` disagree, so they cannot both sit at the end of a common subsequence: at least one must be skipped, comparing the better alignment of `"abc"` against `"ac"` (which matches `'c'` and then `'a'` for length `2`) versus `"abcd"` against `"a"` (length `1`). Combining the locked-in `'e'` with `"ac"` yields `"ace"` of length `3`.

Enumerating all $2^m$ subsequences of `s` (of length $m$) and testing each against `t` (of length $n$) in $O(n)$ time takes $O(n \cdot 2^m)$ time, which is infeasible for $m \le 10^3$. A greedy left-to-right heuristic that matches each character of `s` to its earliest available occurrence in `t` also fails. Consider `s = "xab"` and `t = "abx"`: greedily matching `s[0] = 'x'` to `t[2] = 'x'` exhausts `t` and yields length 1 (`"x"`), whereas skipping `'x'` yields `"ab"` of length 2. Because skipping a character can unlock longer downstream alignments, all prefix pairs must be evaluated systematically.

Let $i \in \{0, \dots, m\}$ denote the length of the prefix $s[0..i)$ (the first $i$ characters of `s`), let $j \in \{0, \dots, n\}$ denote the length of the prefix $t[0..j)$ (the first $j$ characters of `t`), and define the dynamic programming state $dp[i][j]$ over pairs of prefixes:

$$
dp[i][j] = \text{length of the LCS of } s[0..i) \text{ and } t[0..j)
$$

Each table cell `(i, j)` caches the best alignment achievable using the first `i` characters of `s` and the first `j` characters of `t`, so larger prefix pairs build directly on previously solved smaller prefixes.

<div class="callout keyidea">
<span class="label">Key idea</span>

The prefix LCS state satisfies optimal substructure with two mutually exclusive transitions: matching equal endpoints always extends the diagonal subproblem <code>(i - 1, j - 1)</code> by 1, while unequal endpoints cannot both appear at the end of a common subsequence and therefore reduce to the maximum of skipping one trailing character from either string.

</div>

For any positive prefix lengths $i \ge 1$ and $j \ge 1$, the recurrence partitions cleanly on whether the final characters `s[i - 1]` and `t[j - 1]` of the two prefixes match:

- **When `s[i - 1] == t[j - 1]`:** The shared character can be appended to any longest common subsequence of $s[0..i-1)$ and $t[0..j-1)$. By an exchange argument, matching equal endpoints is never inferior to skipping either character:

$$
dp[i][j] = dp[i-1][j-1] + 1
$$

In the table, the algorithm reads the diagonal predecessor cell `(i - 1, j - 1)` and adds `1`, advancing both string prefixes past the matched character.

- **When `s[i - 1] != t[j - 1]`:** The two endpoints cannot both belong to the same common subsequence, so the optimal subsequence must omit at least one of them:

$$
dp[i][j] = \max(dp[i-1][j], \; dp[i][j-1])
$$

In the table, the algorithm copies the larger value from the cell directly above `(i - 1, j)` (skipping `s[i - 1]`) or the cell directly to the left `(i, j - 1)` (skipping `t[j - 1]`), carrying the best length forward without resetting.

**Answer and base cases.** The final result is $dp[m][n]$. The base cases are $dp[0][\ast] = dp[\ast][0] = 0$, since an empty prefix shares only the empty subsequence with any string.

**Optimality of matching on equality.** Suppose an optimal common subsequence of $s[0..i)$ and $t[0..j)$ does not use `s[i - 1]`. Then it is a common subsequence of $s[0..i-1)$ and $t[0..j)$, whose length is at most $dp[i-1][j-1] + 1$ (since deleting `t[j - 1]` reduces the length by at most 1). Appending the matched character to an optimal common subsequence of $s[0..i-1)$ and $t[0..j-1)$ achieves length $dp[i-1][j-1] + 1$, which is at least as large. Matching on equality is therefore always optimal.

<div class="callout warn">
<span class="label">Boundary Condition</span>

Table indices <code>i</code> and <code>j</code> represent prefix lengths in <code>0..m</code> and <code>0..n</code>, whereas string characters are 0-indexed at <code>s[i - 1]</code> and <code>t[j - 1]</code>. Off-by-one indexing errors arise when reading <code>s[i]</code> instead of <code>s[i - 1]</code>. Furthermore, unlike Longest Common Substring, mismatches propagate <code>max(dp[i - 1][j], dp[i][j - 1])</code> rather than resetting to <code>0</code>, so <code>dp[i][j]</code> is monotonically non-decreasing across every row and column.

</div>

### State Progression Table

For `s = "abcde"` and `t = "ace"`, the table evolves row by row as follows:

| Row `i` (`s[i-1]`) | `""` (`j=0`) | `a` (`j=1`) | `c` (`j=2`) | `e` (`j=3`) | Key Row Event |
|---|---|---|---|---|---|
| `0` (`""`) | 0 | 0 | 0 | 0 | Empty prefix base case |
| `1` (`a`) | 0 | **1** | 1 | 1 | Match `'a'` at `(1,1)`; value 1 propagates right |
| `2` (`b`) | 0 | 1 | 1 | 1 | No matches; row copies prior best values |
| `3` (`c`) | 0 | 1 | **2** | 2 | Match `'c'` at `(3,2)` extends `dp[2][1]=1` to `2` |
| `4` (`d`) | 0 | 1 | 2 | 2 | No matches; row retains best values |
| `5` (`e`) | 0 | 1 | 2 | **3** | Match `'e'` at `(5,3)` extends `dp[4][2]=2` to `3` |

## Approach 1: Exhaustive Subsequence Enumeration

Enumerating all $2^m$ subsequences of `s` and testing each for containment in `t` requires exponential time, making dynamic programming necessary for inputs up to $m, n \le 10^3$.

## Approach 2: Bottom-Up Dynamic Programming (Optimal)

```kotlin
/**
 * @param s the first string
 * @param t the second string
 * @return  the length of the longest common subsequence of s and t
 */
fun longestCommonSubsequence(s: String, t: String): Int {
    val dp = Array(s.length + 1) { IntArray(t.length + 1) }

    for (i in 1..s.length) {
        for (j in 1..t.length) {
            dp[i][j] = when {
                s[i - 1] == t[j - 1] -> dp[i - 1][j - 1] + 1          // extend the diagonal
                else                 -> maxOf(dp[i - 1][j], dp[i][j - 1]) // best of skipping one side
            }
        }
    }
    return dp[s.length][t.length]
}
```

```java
public class LongestCommonSubsequence {
    /**
     * @param s the first string
     * @param t the second string
     * @return  the length of the longest common subsequence of s and t
     */
    public int longestCommonSubsequence(String s, String t) {
        int m = s.length(), n = t.length();
        int[][] dp = new int[m + 1][n + 1];

        for (int i = 1; i <= m; i++) {
            for (int j = 1; j <= n; j++) {
                if (s.charAt(i - 1) == t.charAt(j - 1)) {
                    dp[i][j] = dp[i - 1][j - 1] + 1;
                } else {
                    dp[i][j] = Math.max(dp[i - 1][j], dp[i][j - 1]);
                }
            }
        }

        return dp[m][n];
    }
}
```

```cpp
#include <string>
#include <vector>
#include <algorithm>

class LongestCommonSubsequence {
public:
    /**
     * @param s the first string
     * @param t the second string
     * @return  the length of the longest common subsequence of s and t
     */
    int longestCommonSubsequence(const std::string& s, const std::string& t) {
        int m = (int)s.size(), n = (int)t.size();
        std::vector<std::vector<int>> dp(m + 1, std::vector<int>(n + 1, 0));

        for (int i = 1; i <= m; i++) {
            for (int j = 1; j <= n; j++) {
                if (s[i - 1] == t[j - 1]) dp[i][j] = dp[i - 1][j - 1] + 1;
                else dp[i][j] = std::max(dp[i - 1][j], dp[i][j - 1]);
            }
        }

        return dp[m][n];
    }
};
```

```python
def longest_common_subsequence(s: str, t: str) -> int:
    """
    @param s: the first string
    @param t: the second string
    @return:  the length of the longest common subsequence of s and t
    """
    m, n = len(s), len(t)
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if s[i - 1] == t[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])

    return dp[m][n]
```

```rust
impl Solution {
    /// @param s the first string
    /// @param t the second string
    /// @return  the length of the longest common subsequence of s and t
    pub fn longest_common_subsequence(s: String, t: String) -> i32 {
        let (bs, bt) = (s.as_bytes(), t.as_bytes());
        let (m, n) = (bs.len(), bt.len());
        let mut dp = vec![vec![0i32; n + 1]; m + 1];

        for i in 1..=m {
            for j in 1..=n {
                dp[i][j] = if bs[i - 1] == bt[j - 1] {
                    dp[i - 1][j - 1] + 1
                } else {
                    dp[i - 1][j].max(dp[i][j - 1])
                };
            }
        }
        dp[m][n]
    }
}
```

## Dry Run

**Input:** `s = "AGGTAB"`, `t = "GXTXAYB"`. Filling the dynamic programming table row by row gives:

```
      ""  G   X   T   X   A   Y   B
""     0   0   0   0   0   0   0   0
A      0   0   0   0   0   1   1   1
G      0   1   1   1   1   1   1   1
G      0   1   1   1   1   1   1   1
T      0   1   1   2   2   2   2   2
A      0   1   1   2   2   3   3   3
B      0   1   1   2   2   3   3   4
```

Key cell transitions:

```
i=1 (A):  j=5: 'A'=='A' -> dp[0][4]+1 = 1          (new match; extends from row 0)
i=4 (T):  j=3: 'T'=='T' -> dp[3][2]+1 = 1+1 = 2    ("GT")
          j=4: 'T' vs 'X' -> max(dp[3][4], dp[4][3]) = max(1, 2) = 2  (skip propagates the 2)
i=5 (A):  j=5: 'A'=='A' -> dp[4][4]+1 = 2+1 = 3    ("GTA")
i=6 (B):  j=7: 'B'=='B' -> dp[5][6]+1 = 3+1 = 4    ("GTAB")
```

The final answer is `dp[6][7] = 4`. To reconstruct the subsequence itself, backtrack from `(6, 7)` by stepping diagonally up-left on matching characters and moving to the larger neighbor otherwise: `B` at `(6, 7)`, `A` at `(5, 5)`, `T` at `(4, 3)`, and `G` at `(2, 1)`. Reversing these collected characters produces `"GTAB"`.

## Complexity

**Time.** Let $m = |s|$ and $n = |t|$ be the lengths of the two input strings. Each of the $m \cdot n$ table entries is computed in constant time:

$$
T(m, n) = O(mn)
$$

The nested loops visit every non-base cell `(i, j)` once, executing one character comparison and at most two table lookups per cell.

**Space.** The full table requires $\Theta(mn)$ space. Because each row depends only on the immediately preceding row (`dp[i - 1][j - 1]`, `dp[i - 1][j]`, and `dp[i][j - 1]`), maintaining two rolling rows reduces auxiliary space to $O(\min(m, n))$ when only the length is needed.

## Variants and Follow-Ups

- **Longest Common Substring** ([Section 2.1](longest-common-substring.md)): The contiguous counterpart, which sharpens the state definition from "best prefix pair" to "longest common substring ending at `(i - 1, j - 1)`".
- **Minimum Edit Distance** ([Section 2.2](minimum-edit-distance.md)): Uses the same two-dimensional prefix table, replacing the skip branch with three explicit unit-cost edit operations.
- **Delete Operation for Two Strings** ([`src/main/kotlin/string/dynamic_programming/DeleteOperationsForTwoStrings.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/dynamic_programming/DeleteOperationsForTwoStrings.kt)): Requires `m + n - 2 * LCS` deletions, where the longest common subsequence identifies the characters retained in both strings.
- **Interview follow-up:** "Reconstruct and return the subsequence itself rather than only its length." Backtrack from `dp[m][n]`: on a character match, record the character and move diagonally to `(i - 1, j - 1)`; on a mismatch, move to the neighbor with the larger table value. Reconstruction runs in $O(m + n)$ time once the table is filled.
- **Interview follow-up:** "Does a faster algorithm exist for sparse matches?" The Hunt–Szymanski algorithm computes the longest common subsequence in $O((r + n) \log n)$ time, where $r$ is the total number of matching character pairs between `s` and `t`. When $r \ll mn$, this improves substantially over $O(mn)$.
