# 2.35 Longest Palindromic Subsequence

> **Source:** [`src/main/kotlin/string/dynamic_programming/LongestPalindromicSubsequence.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/dynamic_programming/LongestPalindromicSubsequence.kt)
> **Pattern:** LPS memo / LCS with reverse · **Core page**

## The Problem

Given a string `s` of length `n`, determine the length of the **longest palindromic subsequence** in `s`. Unlike a substring, a subsequence preserves the relative order of characters without requiring them to be contiguous.

- Constraints: $1 \le n \le 1000$.

## Examples

```
Example 1
Input:  s = "bbbab"
Output: 4
Explanation:
  Deleting 'a' at index 3 leaves the subsequence "bbbb" (indices 0, 1, 2, 4),
  which reads identically forwards and backwards with length 4. The full string
  "bbbab" is not a palindrome, so 4 is the maximum length.

Example 2
Input:  s = "cbbd"
Output: 2
Explanation:
  The subsequence "bb" (indices 1, 2) is a palindrome of length 2. Neither 'c'
  nor 'd' has a matching character, so no palindromic subsequence exceeds length 2.
```

<figure>
<img src="../figures/ch02_longest_palindromic_subsequence.svg" alt="Longest Palindromic Subsequence diagram"/>
</figure>

## Intuition: Matching Endpoints or Discarding One End

Consider `s = "bbbab"` (length `n = 5`, indices `0` through `4`) from the first example. Comparing the two outer characters `s[0] = 'b'` and `s[4] = 'b'` shows an immediate match, so those two characters can form the outer shell of a palindrome and add `2` to the longest palindromic subsequence inside the inner slice `s[1..3] = "bba"`. Inside `"bba"`, the endpoints `s[1] = 'b'` and `s[3] = 'a'` disagree, meaning both cannot appear together as the outer pair; comparing the result of dropping the left endpoint (`"ba"`, best length `1`) against dropping the right endpoint (`"bb"`, best length `2`) keeps `2`, and wrapping `"bb"` with the outer `'b'` pair produces `"bbbb"` of length `2 + 2 = 4`.

An exhaustive baseline enumerates all $2^n$ subsequences of `s` and checks each for symmetry in $O(n)$ time, resulting in $O(n \cdot 2^n)$ total time. For $n = 1000$, exponential enumeration is infeasible. Local greedy heuristics also fail whenever the two outer characters disagree (`s[i] != s[j]`): deciding which endpoint to discard based on the nearest repeating character can miss a much longer interior palindrome. For example, in `s = "abacdefgfed"`, `s[0] = 'a'` repeats at distance 2 (forming `"aba"` of length 3), whereas `s[10] = 'd'` repeats at distance 6; greedily preserving `'a'` and discarding `'d'` misses the optimal palindrome `"defgfed"` of length 7.

Optimal substructure emerges over contiguous index intervals `[start, end]`, where `start` is the inclusive left index and `end` is the inclusive right index ($0 \le \text{start} \le \text{end} < n$). Let `lps(start, end)` denote the length of the longest palindromic subsequence within the slice `s[start..end]`. If the slice has length 0 or 1, it is already palindromic with length equal to its size. Otherwise, comparing the two endpoints yields two mutually exclusive cases:

- If `s[start] == s[end]`, an exchange argument proves that pairing both endpoints is optimal: any palindrome inside `s[start..end]` that omits one or both endpoints can be weakly improved by wrapping the interior subsequence with `s[start]` and `s[end]`, contributing `2 + lps(start + 1, end - 1)`.
- If `s[start] != s[end]`, the two endpoints cannot both belong to the same palindrome, so at least one must be excluded, yielding `max(lps(start + 1, end), lps(start, end - 1))`.

Because every recursive transition strictly reduces the interval length (`length - 2` on a match, `length - 1` on a mismatch), the subproblem dependency graph is acyclic. In bottom-up tabulation, let `dp[i][j]` denote the length of the longest palindromic subsequence inside `s[i..j]` for left index `i` and right index `j` ($0 \le i \le j < n$). Filling `dp[i][j]` in ascending order of interval length `len = j - i + 1` (`len = 1` through `n`) guarantees that the three prerequisite cells `dp[i + 1][j - 1]` (south-west), `dp[i + 1][j]` (south), and `dp[i][j - 1]` (west) are finalized before `dp[i][j]` is computed. On `s = "bbbab"`, the upper-triangular `dp[i][j]` table evolves diagonal by diagonal to reach `dp[0][4] = 4`:

| `i \ j` | `0 ('b')` | `1 ('b')` | `2 ('b')` | `3 ('a')` | `4 ('b')` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`0 ('b')`** | 1 | 2 | 3 | 3 | **4** |
| **`1 ('b')`** | 0 | 1 | 2 | 2 | 3 |
| **`2 ('b')`** | 0 | 0 | 1 | 1 | 3 |
| **`3 ('a')`** | 0 | 0 | 0 | 1 | 1 |
| **`4 ('b')`** | 0 | 0 | 0 | 0 | 1 |

<div class="callout keyidea">
<span class="label">Key idea</span>

The boundary pair <code>(i, j)</code> is the minimal sufficient state because matching endpoints always contribute <code>2</code> to the inner interval <code>(i + 1, j - 1)</code>, while mismatched endpoints force dropping either <code>i</code> or <code>j</code>. Algebraically, this recurrence is identical to computing $\text{LCS}(s, \text{reverse}(s))$.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

When <code>length == 2</code> and <code>s[i] == s[j]</code>, the inner interval <code>(i + 1, j - 1)</code> is empty (<code>i + 1 &gt; j - 1</code>). In bottom-up tabulation, initializing the entire $n \times n$ matrix to <code>0</code> ensures <code>dp[i + 1][j - 1] = 0</code>, yielding <code>2 + 0 = 2</code> without special-casing length 2. In addition, iterating <code>i</code> upward in the outer loop breaks dependencies because <code>dp[i + 1][j]</code> has not yet been computed; bottom-up loops must either iterate over increasing interval <code>length</code> or sweep <code>i</code> downward from <code>n - 1</code> to <code>0</code>.

</div>

The repository encodes this recurrence in top-down memoized form parameterized by `(start, length)`:

```kotlin
fun lps(start: Int, length: Int): Int {
    if (length <= 1) return length
    val end = start + length - 1

    return when {
        dp[start][end] != 0 -> dp[start][end]
        s[start] == s[end] -> 2 + lps(start + 1, length - 2)
        else -> maxOf(lps(start + 1, length - 1), lps(start, length - 1))
    }.also { dp[start][end] = it }
}
```

This interval recurrence shares the same algebraic structure as the Longest Common Subsequence formulation in [2.3](longest-common-subsequence.md). Formally, writing $\text{LPS}(s)$ for the longest palindromic subsequence length of $s$ and $\text{LCS}(s, \text{reverse}(s))$ for the longest common subsequence length between $s$ and its character-by-character reversal gives $\text{LPS}(s) = \text{LCS}(s, \text{reverse}(s))$: any common subsequence of $s$ and its reversal reads identically forward and backward, and conversely every palindromic subsequence of $s$ appears in both $s$ and $\text{reverse}(s)$. Whereas [9.5](../ch09-strings/longest-palindromic-substring.md) enforces contiguity and admits center expansion, relaxing contiguity turns the problem into interval dynamic programming over $(i, j)$ pairs.

## Approach 1: Memoized Interval DP (Repository Implementation, Optimal)

The top-down implementation caches every `(start, end)` subproblem in an $n \times n$ table, avoiding recomputation of overlapping intervals.

## Approach 2: Bottom-Up Interval Table and LCS Equivalence

Iterating over increasing interval lengths from `1` to `n` computes the same recurrence iteratively without recursion overhead, and is algebraically equivalent to filling the $\text{LCS}(s, \text{reverse}(s))$ table:

```kotlin
class LongestPalindromicSubsequence {
    /**
     * @param s input string
     * @return  longest palindromic subsequence length
     */
    fun longestPalindromeSubseq(s: String): Int {
        val dp = Array(s.length) { IntArray(s.length) }

        fun lps(start: Int, length: Int): Int {
            if (length <= 1) return length
            val end = start + length - 1

            return when {
                dp[start][end] != 0 -> dp[start][end]
                s[start] == s[end] -> 2 + lps(start + 1, length - 2)
                else -> maxOf(lps(start + 1, length - 1), lps(start, length - 1))
            }.also { dp[start][end] = it }
        }

        return lps(0, s.length)
    }
}
```

```java
public class LongestPalindromicSubsequence {
    private int[][] memo;

    private int lps(String s, int i, int j) {
        if (i > j) return 0;
        if (i == j) return 1;
        if (memo[i][j] != 0) return memo[i][j];

        if (s.charAt(i) == s.charAt(j)) return memo[i][j] = 2 + lps(s, i + 1, j - 1);
        return memo[i][j] = Math.max(lps(s, i + 1, j), lps(s, i, j - 1));
    }

    /**
     * @param s input string
     * @return  longest palindromic subsequence length
     */
    public int longestPalindromeSubseq(String s) {
        memo = new int[s.length()][s.length()];
        return lps(s, 0, s.length() - 1);
    }
}
```

```cpp
#include <string>
#include <vector>
#include <algorithm>

class LongestPalindromicSubsequence {
public:
    /**
     * @param s input string
     * @return  longest palindromic subsequence length
     */
    int longestPalindromeSubseq(std::string s) {
        int n = s.size();
        std::vector<std::vector<int>> dp(n, std::vector<int>(n, 0));

        for (int len = 1; len <= n; len++) {
            for (int i = 0; i + len - 1 < n; i++) {
                int j = i + len - 1;
                if (len == 1) dp[i][j] = 1;
                else if (s[i] == s[j]) dp[i][j] = 2 + dp[i + 1][j - 1];
                else dp[i][j] = std::max(dp[i + 1][j], dp[i][j - 1]);
            }
        }

        return dp[0][n - 1];
    }
};
```

```python
def longest_palindrome_subseq(s: str) -> int:
    """
    @param s: input string
    @return:  longest palindromic subsequence length
    """
    n = len(s)
    dp = [[0] * n for _ in range(n)]

    for length in range(1, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            if length == 1:
                dp[i][j] = 1
            elif s[i] == s[j]:
                dp[i][j] = 2 + dp[i + 1][j - 1]
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j - 1])

    return dp[0][n - 1]
```

```rust
impl Solution {
    /// @param s input string
    /// @return  longest palindromic subsequence length
    pub fn longest_palindrome_subseq(s: String) -> i32 {
        let bytes: Vec<char> = s.chars().collect();
        let n = bytes.len();
        let mut dp = vec![vec![0; n]; n];

        for length in 1..=n {
            for i in 0..=(n - length) {
                let j = i + length - 1;
                dp[i][j] = if length == 1 { 1 }
                    else if bytes[i] == bytes[j] { 2 + dp[i + 1][j - 1] }
                    else { dp[i + 1][j].max(dp[i][j - 1]) };
            }
        }
        dp[0][n - 1]
    }
}
```

## Dry Run

**Input:** `s = "bbbab"` ($n = 5$, indices $0 \dots 4$).

```
len = 1: dp[0][0]=1, dp[1][1]=1, dp[2][2]=1, dp[3][3]=1, dp[4][4]=1
len = 2: dp[0][1] ("bb") = 2, dp[1][2] ("bb") = 2, dp[2][3] ("ba") = 1, dp[3][4] ("ab") = 1
len = 3: dp[0][2] ("bbb"): s[0]==s[2] -> 2 + dp[1][1] = 3
         dp[1][3] ("bba"): s[1]!=s[3] -> max(dp[2][3]=1, dp[1][2]=2) = 2
         dp[2][4] ("bab"): s[2]==s[4] -> 2 + dp[3][3] = 3
len = 4: dp[0][3] ("bbba"): s[0]!=s[3] -> max(dp[1][3]=2, dp[0][2]=3) = 3
         dp[1][4] ("bbab"): s[1]==s[4] -> 2 + dp[2][3] = 3
len = 5: dp[0][4] ("bbbab"): s[0]==s[4] -> 2 + dp[1][3] = 2 + 2 = 4 ("bbbb")

Output: 4
```

At length 5, the outer `'b'` characters at indices 0 and 4 match, adding 2 to the optimal palindromic subsequence of the inner slice `s[1..3] = "bba"`, whose length is `dp[1][3] = 2` (`"bb"`). Combining them yields `"bbbb"` of length 4.

## Complexity

**Time.** For a string `s` of length `n`, there are $\Theta(n^2)$ distinct intervals $(i, j)$ with $0 \le i \le j < n$, and each state is evaluated in $O(1)$ time:

$$
T(n) = O(n^2)
$$

Each upper-triangular cell `dp[i][j]` is filled once by reading at most two already-computed neighbors in constant time.

**Space.** Storing the $n \times n$ memoization or dynamic programming table requires quadratic memory (reducible to $O(n)$ in the bottom-up formulation by keeping only the previous two diagonals):

$$
S(n) = O(n^2)
$$

The $n \times n$ table dominates the $O(n)$ recursion depth in the top-down implementation, and rolling two diagonals reduces the bottom-up footprint to linear space.

## Variants and Follow-Ups

- **Valid Palindrome III ([2.34](valid-palindrome-iii.md)):** Deciding whether a string can be turned into a palindrome by deleting at most $k$ characters reduces directly to checking $\text{LPS}(s) \ge n - k$.
- **Longest Palindromic Substring ([9.5](../ch09-strings/longest-palindromic-substring.md)):** Enforcing contiguity allows $O(n^2)$ time with $O(1)$ auxiliary space via center expansion (or $O(n)$ via Manacher's algorithm).
- **Equivalence of $\text{LPS}(s)$ and $\text{LCS}(s, \text{reverse}(s))$:** A sequence is a palindrome if and only if it equals its own reversal. Any common subsequence between $s$ and $\text{reverse}(s)$ pairs matching characters in symmetric positions, and maximizing its length recovers the longest palindromic subsequence of $s$.
