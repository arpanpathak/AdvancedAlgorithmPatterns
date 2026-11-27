# 2.1 Longest Common Substring

> **Source:** [`src/main/kotlin/array/dp/LongestCommonSubarray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/LongestCommonSubarray.kt)
> **Pattern:** 2D dynamic programming on string prefixes · **Core page**

## The Problem

Given two strings `s1` of length $m$ and `s2` of length $n$, return the length of the longest **contiguous** substring that appears in both `s1` and `s2`. Unlike a subsequence, all characters of a common substring must occupy consecutive indices in `s1` and consecutive indices in `s2` without gaps. If the two strings share no common characters, return `0`.

- Constraints: $1 \le m, n \le 10^3$.

## Examples

```
Example 1
Input:  s1 = "abcde", s2 = "abfce"
Output: 2
Explanation:
  The contiguous substring "ab" appears at s1[0..1] and s2[0..1] with length 2.
  Although 'c' and 'e' also appear in both strings, 'd' in s1 and 'f' in s2
  break contiguity, so no common contiguous substring has length 3.

Example 2
Input:  s1 = "abc", s2 = "def"
Output: 0
Explanation:
  No character appears in both strings, so the longest common contiguous
  substring is empty with length 0.
```

<figure>
<img src="../figures/ch02_longest_common_substring.svg" alt="Longest Common Substring diagram"/>
</figure>

## Intuition: Enforcing Contiguity in the State Definition

Compare `s1 = "abcde"` and `s2 = "abfce"` character by character. At index `0`, `'a'` matches `'a'`, starting a contiguous streak of length `1`. At index `1`, `'b'` matches `'b'`, extending that same streak to length `2` for `"ab"`. At index `2`, `'c'` meets `'f'`, which breaks contiguity and resets the active streak to `0`. Although `'c'` later matches `'c'` at `s2[3]` and `'e'` matches `'e'` at `s2[4]`, neither match can attach to `"ab"` across the gap; each begins a fresh streak of length `1`. Recording the length of the active contiguous streak ending at every index pair `(i, j)` directly tracks where streaks grow and where they break.

Let $m = |s1|$ and $n = |s2|$ denote the lengths of the two input strings. An exhaustive search enumerates all $\binom{m+1}{2} = \Theta(m^2)$ substrings of `s1` and tests each against `s2` in $O(n)$ time, resulting in $O(m^2 n)$ total work. Attempting a greedy single-pass scan that locks onto the earliest matching character also fails. Consider `s1 = "ababc"` and `s2 = "babc"`: matching `s1[0] = 'a'` to `s2[1] = 'a'` extends only to `"ab"` (length 2), whereas aligning `s1[1] = 'b'` with `s2[0] = 'b'` yields `"babc"` (length 4). A correct polynomial algorithm must evaluate every alignment `(i, j)` systematically while preserving the contiguity requirement.

Contiguity is the defining constraint of this problem. Using the prefix state from Longest Common Subsequence ("longest common match within the first `i` and first `j` characters") would permit discontiguous matches. To enforce contiguity, let $i \in \{0, 1, \dots, m\}$ be a prefix length in `s1` and $j \in \{0, 1, \dots, n\}$ be a prefix length in `s2` (so `s1[i - 1]` and `s2[j - 1]` are the $i$-th and $j$-th characters when $i, j \ge 1$), and anchor the state `dp[i][j]` at those exact endpoints:

$$
dp[i][j] = \text{length of the longest common substring that ends exactly at } s1[i-1] \text{ and } s2[j-1]
$$

In the DP table, each cell `(i, j)` stores the length of the contiguous matching diagonal terminating at `s1[i - 1]` and `s2[j - 1]`, rather than the best match anywhere inside the prefixes.

<div class="callout keyidea">
<span class="label">Key idea</span>

Anchoring the state definition to substrings ending <em>exactly</em> at indices <code>i - 1</code> and <code>j - 1</code> establishes optimal substructure along diagonals: any common substring ending at <code>(i, j)</code> has positive length if and only if <code>s1[i - 1] == s2[j - 1]</code>, in which case removing the final character yields the longest common substring ending at <code>(i - 1, j - 1)</code>.

</div>

Under this anchored definition, for every $1 \le i \le m$ and $1 \le j \le n$, the recurrence is direct:

$$
dp[i][j] =
\begin{cases}
dp[i-1][j-1] + 1 & s1[i-1] = s2[j-1] \\\\[1mm]
0 & \text{otherwise}
\end{cases}
$$

When the current characters `s1[i - 1]` and `s2[j - 1]` match, the algorithm reads the upper-left diagonal neighbor `dp[i - 1][j - 1]` and writes `dp[i - 1][j - 1] + 1` into cell `(i, j)` to extend the active streak by `1`. When they differ, no common substring can end at `(i, j)`, so cell `(i, j)` resets to `0`. Because the optimal substring may end at any pair of indices $(i, j)$ with $1 \le i \le m$ and $1 \le j \le n$, the global answer is the maximum across all table cells:

$$
\text{answer} = \max_{i,j} dp[i][j]
$$

As the nested loops fill each cell `dp[i][j]`, the algorithm updates a running scalar `maxLen = max(maxLen, dp[i][j])` so the peak streak length is preserved even after later mismatches reset subsequent cells to `0`.

**Why a global maximum is required.** Unlike Longest Common Subsequence, `dp[m][n]` only measures the common suffix ending at the final characters of both strings. Tracking the maximum across every `(i, j)` pair captures the longest contiguous match regardless of where it terminates.

<div class="callout warn">
<span class="label">Boundary Condition</span>

Row <code>0</code> and column <code>0</code> represent empty prefixes and are initialized to <code>0</code> so that <code>dp[i - 1][j - 1]</code> is well-defined for all <code>1 &lt;= i &lt;= m</code> and <code>1 &lt;= j &lt;= n</code>. Returning <code>dp[m][n]</code> instead of the global maximum <code>maxLen</code> fails whenever the longest common substring does not end at the final characters of both strings. If the table is compressed into a single rolling row <code>dp[0..n]</code>, the inner loop must iterate <code>j</code> downward from <code>n</code> to <code>1</code> so that <code>dp[j - 1]</code> still holds the previous row's diagonal entry, and mismatched cells must be explicitly reset to <code>0</code> rather than left stale from the prior row.

</div>

### State Progression Trace

For `s1 = "abcde"` and `s2 = "abfce"`, the table evolves row by row as follows (each cell records `dp[i][j]`, and the rightmost column tracks the running `maxLen` after completing row `i`):

| Row `i` (`s1[i-1]`) | `""` (`j=0`) | `a` (`j=1`) | `b` (`j=2`) | `f` (`j=3`) | `c` (`j=4`) | `e` (`j=5`) | Running `maxLen` |
|---|---|---|---|---|---|---|---|
| `0` (`""`) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `1` (`a`) | 0 | **1** | 0 | 0 | 0 | 0 | 1 |
| `2` (`b`) | 0 | 0 | **2** | 0 | 0 | 0 | 2 |
| `3` (`c`) | 0 | 0 | 0 | 0 | **1** | 0 | 2 |
| `4` (`d`) | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| `5` (`e`) | 0 | 0 | 0 | 0 | 0 | **1** | 2 |

Notice how the diagonal streak `(1, 1) -> (2, 2)` climbs from `1` to `2` for `"ab"`, then resets to `0` at `(3, 3)` when `'c' != 'f'`. Subsequent matches at `(3, 4)` and `(5, 5)` start fresh streaks of length `1`, leaving `maxLen = 2`.

## Approach 1: Exhaustive Substring Search

Checking each of the $O(m^2)$ substrings of `s1` against `s2` requires $O(m^2 n)$ time. While a suffix automaton solves the problem in $O(m + n)$ time, the two-dimensional dynamic programming formulation is the standard $O(mn)$ baseline.

## Approach 2: Bottom-Up Dynamic Programming (Optimal)

```kotlin
/**
 * @param s1 the first string (or array)
 * @param s2 the second string (or array)
 * @return   the length of the longest contiguous substring common to both
 */
fun longestCommonSubstring(s1: String, s2: String): Int {
    val m = s1.length
    val n = s2.length
    val dp = Array(m + 1) { IntArray(n + 1) }   // row 0 and col 0 are the empty-string padding
    var maxLen = 0

    for (i in 1..m) {
        for (j in 1..n) {
            if (s1[i - 1] == s2[j - 1]) {
                // Extend the diagonal streak: the substring ending at (i-1, j-1) + this char.
                dp[i][j] = dp[i - 1][j - 1] + 1
                maxLen = maxOf(maxLen, dp[i][j])
            } else {
                // Characters differ -> no common substring can END here. Reset.
                dp[i][j] = 0
            }
        }
    }
    return maxLen
}
```

```java
public class LongestCommonSubstring {
    /**
     * @param s1 the first string (or array)
     * @param s2 the second string (or array)
     * @return   the length of the longest contiguous substring common to both
     */
    public int longestCommonSubstring(String s1, String s2) {
        int m = s1.length(), n = s2.length();
        int[][] dp = new int[m + 1][n + 1];
        int maxLen = 0;

        for (int i = 1; i <= m; i++) {
            for (int j = 1; j <= n; j++) {
                if (s1.charAt(i - 1) == s2.charAt(j - 1)) {
                    dp[i][j] = dp[i - 1][j - 1] + 1;
                    maxLen = Math.max(maxLen, dp[i][j]);
                } else {
                    dp[i][j] = 0;
                }
            }
        }

        return maxLen;
    }
}
```

```cpp
#include <string>
#include <vector>
#include <algorithm>

class LongestCommonSubstring {
public:
    /**
     * @param s1 the first string
     * @param s2 the second string
     * @return   the length of the longest contiguous substring common to both
     */
    int longestCommonSubstring(const std::string& s1, const std::string& s2) {
        int m = (int)s1.size(), n = (int)s2.size();
        std::vector<std::vector<int>> dp(m + 1, std::vector<int>(n + 1, 0));
        int maxLen = 0;

        for (int i = 1; i <= m; i++) {
            for (int j = 1; j <= n; j++) {
                if (s1[i - 1] == s2[j - 1]) {
                    dp[i][j] = dp[i - 1][j - 1] + 1;
                    maxLen = std::max(maxLen, dp[i][j]);
                }
            }
        }

        return maxLen;
    }
};
```

```python
def longest_common_substring(s1: str, s2: str) -> int:
    """
    @param s1: the first string
    @param s2: the second string
    @return:   the length of the longest contiguous substring common to both
    """
    m, n = len(s1), len(s2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    max_len = 0

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if s1[i - 1] == s2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
                max_len = max(max_len, dp[i][j])
            else:
                dp[i][j] = 0

    return max_len
```

```rust
impl Solution {
    /// @param s1 the first string
    /// @param s2 the second string
    /// @return   the length of the longest contiguous substring common to both
    pub fn longest_common_substring(s1: String, s2: String) -> i32 {
        let (b1, b2) = (s1.as_bytes(), s2.as_bytes());
        let (m, n) = (b1.len(), b2.len());
        let mut dp = vec![vec![0i32; n + 1]; m + 1];
        let mut max_len = 0;

        for i in 1..=m {
            for j in 1..=n {
                if b1[i - 1] == b2[j - 1] {
                    dp[i][j] = dp[i - 1][j - 1] + 1;
                    max_len = max_len.max(dp[i][j]);
                }
            }
        }

        max_len
    }
}
```

> **Note on the repository file:** `LongestCommonSubarray.kt` contains both an incomplete memoized-recursion draft (which compares `nums1[i]` with itself and recurses with `i + 1` instead of `i - 1`) and the tabular `findLength_tabular` implementation. The listings above present the verified bottom-up tabular version.

## Dry Run

**Input:** `s1 = "abcde"`, `s2 = "abfce"`. Filling the table row by row produces:

```
      ""   a   b   f   c   e
""     0   0   0   0   0   0
a      0   1   0   0   0   0
b      0   0   2   0   0   0
c      0   0   0   0   1   0
d      0   0   0   0   0   0
e      0   0   0   0   0   1
```

Key cell transitions:

```
i=1,j=1: 'a'=='a' -> dp=dp[0][0]+1=1        (streak "a")
i=2,j=2: 'b'=='b' -> dp=dp[1][1]+1=2        (streak "ab" -- extended diagonally)
i=3,j=3: 'c' vs 'f' -> 0                    (streak broken at the mismatch)
i=3,j=4: 'c'=='c' -> dp=dp[2][3]+1=0+1=1    (new streak "c")
i=5,j=5: 'e'=='e' -> dp=dp[4][4]+1=0+1=1    (new streak "e")
```

The maximum value across the table is **2** (corresponding to `"ab"`). At `(3, 4)`, the match on `'c'` evaluates to `1` rather than `3` because `dp[2][3]` is `0`; the mismatch on `'f'` terminated the diagonal streak, enforcing contiguity directly through the recurrence.

## Complexity

**Time.** Let $m = |s1|$ and $n = |s2|$ denote the string lengths. Every cell in the $(m + 1) \times (n + 1)$ table is computed once in $O(1)$ time:

$$
T(m, n) = O(mn)
$$

The nested loops visit each of the $m \cdot n$ interior cells `(i, j)` once, performing one character comparison and one constant-time lookup of the upper-left diagonal entry `dp[i - 1][j - 1]`.

**Space.** The full table uses $\Theta(mn)$ space. Because each cell reads only `dp[i - 1][j - 1]`, maintaining a rolling array of two rows (or a single row iterated right-to-left) reduces auxiliary space to $O(\min(m, n))$.

## Variants and Follow-Ups

- **Longest Common Subsequence** ([Section 2.3](longest-common-subsequence.md)): Relaxing the "ends at `(i - 1, j - 1)`" requirement produces the discontiguous subsequence recurrence over the same two-dimensional table.
- **Minimum Edit Distance** ([Section 2.2](minimum-edit-distance.md)): Uses the same prefix table layout with a three-way minimum recurrence.
- **Interview follow-up:** "Return the substring itself rather than only its length." Record the row index `endRow` whenever `maxLen` increases; the matching substring is `s1[endRow - maxLen .. endRow)`.
- **Interview follow-up:** "Can suffix automata or rolling hash with binary search improve the complexity?" For large inputs, binary search on the candidate length $L$ combined with rolling-hash substring equality achieves $O((m + n) \log \min(m, n))$ expected time, while a suffix automaton achieves $O(m + n)$ deterministic time.
