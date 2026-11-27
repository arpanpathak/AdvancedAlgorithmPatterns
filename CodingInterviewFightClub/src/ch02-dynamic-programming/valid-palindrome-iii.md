# 2.34 Valid Palindrome III

> **Source**: [`src/main/kotlin/string/dynamic_programming/ValidPalindrome_III.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/dynamic_programming/ValidPalindrome_III.kt)
> **Pattern**: longest-palindromic-subsequence DP · **Core page**

## The Problem

Given a string `s` of length $n$ and a non-negative integer `k`, determine whether `s` is a **$k$-palindrome**: a string that can be transformed into a palindrome (reading identically forwards and backwards) by deleting **at most `k`** characters from any positions. Return `true` if such a deletion sequence exists, and `false` otherwise.

- Constraints: $1 \le n \le 1000$; $1 \le k \le n$; `s` consists of lowercase English letters.

## Examples

```
Example 1
Input:  s = "abcdeca", k = 2
Output: true
Explanation:
  Deleting 'b' (index 1) and 'e' (index 4) leaves "acdca", which is a
  palindrome of length 5. Because 7 - 5 = 2 <= k, the answer is true.

Example 2
Input:  s = "abbababa", k = 1
Output: true
Explanation:
  Deleting 'b' at index 1 leaves "abababa", which is a palindrome of length 7
  (8 - 7 = 1 <= k).

Example 3
Input:  s = "abcda", k = 1
Output: false
Explanation:
  The longest palindromic subsequence has length 3 (such as "aba"), so at
  least 5 - 3 = 2 deletions are required, exceeding k = 1.
```

<figure>
<img src="../figures/ch02_valid_palindrome_iii.svg" alt="Valid Palindrome III diagram"/>
</figure>

## Intuition: Deleting at Most `k` Characters Is Equivalent to $\text{LPS}(s) \ge n - k$

Consider `s = "abcdeca"` (length $n = 7$) with a deletion budget of `k = 2`. Instead of searching over which two letters to erase, invert the question and ask how many letters can be *kept* as a palindrome: deleting `'b'` and `'e'` leaves `"acdca"`, a 5-character palindromic subsequence. Because the original string has `7` characters, retaining a palindrome of length at least `7 - 2 = 5` is identical to deleting at most `2` characters. Computing the longest palindromic subsequence directly determines the minimum deletions needed without tracking a remaining deletion budget in the state.

Testing every subset of at most $k$ character deletions from a string of length $n$ requires evaluating $\sum_{d=0}^{k} \binom{n}{d}$ candidate strings (where $d$ is the number of deleted characters), which scales exponentially up to $O(n \cdot 2^n)$ when $k = \Theta(n)$. Extending the two-pointer approach of Valid Palindrome II ([9.24](../ch09-strings/valid-palindrome-ii.md)) directly also degrades without memoization: at each mismatch `s[l] != s[r]`, branching on deleting either `s[l]` or `s[r]` generates a binary recursion tree of depth $k$ with $O(2^k)$ paths. Furthermore, greedily deleting whichever mismatched character appears fewer times or farther from a match fails, as seen on `s = "abacdefgfed"` with `k = 4`, where preserving the early `'a'` pair blocks the 7-character palindrome `"defgfed"`.

A direct dual reformulation eliminates the deletion budget $k$ from the dynamic programming state altogether. For a string `s` of length $n$, the characters *retained* after performing $d \le k$ deletions must form a palindromic subsequence of length $n - d$. Because maximizing the number of retained characters simultaneously minimizes the number of deleted characters, the minimum deletions required to transform `s` into a palindrome equals $n - \text{LPS}(s)$, where $\text{LPS}(s)$ denotes the length of the **longest palindromic subsequence** ([2.35](longest-palindromic-subsequence.md)). Consequently, at most `k` deletions suffice if and only if:

$$
\text{LPS}(s) \ge n - k
$$

In the algorithm, this equivalence collapses the entire decision problem into computing one scalar, `dp[0][n - 1] = LPS(s)`, followed by a single comparison against `n - k`.

Let $i$ and $j$ denote the inclusive left and right endpoint indices of the substring `s[i..j]` ($0 \le i \le j < n$), and define `dp[i][j]` as the length of the longest palindromic subsequence contained within `s[i..j]`. Matching endpoints (`s[i] == s[j]`) contribute `2 + dp[i + 1][j - 1]`, while mismatched endpoints take `max(dp[i + 1][j], dp[i][j - 1])`:

$$
\text{dp}[i][j] = \begin{cases}
1 & \text{if } i = j, \\\\
2 + \text{dp}[i + 1][j - 1] & \text{if } i < j \text{ and } s[i] = s[j], \\\\
\max(\text{dp}[i + 1][j],\, \text{dp}[i][j - 1]) & \text{if } i < j \text{ and } s[i] \neq s[j].
\end{cases}
$$

Each table cell `dp[i][j]` reuses either the shrunk interior interval `(i + 1, j - 1)` when the outer characters match, or the longer of the two length-minus-one subintervals `(i + 1, j)` and `(i, j - 1)` when they differ. Tabulating by increasing interval length `len = j - i + 1` from `1` to `n` fills the upper triangle cleanly from the main diagonal (`dp[i][i] = 1`) toward the top-right corner `dp[0][n - 1]`. On `s = "abcdeca"` ($n = 7$, $k = 2$), the table progresses as follows:

| Interval Length `len` | Key Evaluated Intervals `(i, j)` | Endpoint Comparison | Resulting `dp[i][j]` |
| :---: | :--- | :--- | :---: |
| 1 | `(0,0) .. (6,6)` | base case | all `1` |
| 2 | `(0,1) .. (5,6)` | all adjacent pairs differ | all `1` |
| 3 | `(2,4)` `"cde"`, `(3,5)` `"dec"`, `(4,6)` `"eca"` | no matching endpoints | all `1` |
| 4 | `(2,5)` `"cdec"` | `s[2]=='c' == s[5]` -> `2 + dp[3][4]` | `3` (`"cdc"`) |
| 5 | `(1,5)` `"bcdec"`, `(2,6)` `"cdeca"` | mismatch -> `max(..., dp[2][5])` | `3` |
| 6 | `(1,6)` `"bcdeca"` | mismatch -> `max(dp[2][6], dp[1][5])` | `3` |
| 7 | `(0,6)` `"abcdeca"` | `s[0]=='a' == s[6]` -> `2 + dp[1][5]` | **5** (`"acdca"`) |

Because `dp[0][6] = 5 >= 7 - 2 = 5`, deleting two characters (`'b'` and `'e'`) yields the valid palindrome `"acdca"`, so the predicate evaluates to `true`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Eliminating the budget parameter <code>k</code> from the DP state reduces a three-dimensional state space <code>(i, j, k)</code> of size $O(n^2 k)$ to a two-dimensional interval state <code>(i, j)</code> of size $O(n^2)$. Computing the minimum required deletions $n - \text{LPS}(s)$ once answers the decision query for any threshold $k$ in $O(1)$ time.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Three edge cases warrant verification: when <code>length &lt;= 1</code>, the slice is already palindromic and returns <code>length</code>; when <code>k &gt;= n - 1</code>, deleting all but one character always produces a length-1 palindrome and satisfies $\text{LPS}(s) \ge 1 \ge n - k$; and in top-down memoization, every computed result must be written back to <code>dp[start][end]</code> before returning so overlapping intervals are evaluated once rather than recomputed exponentially.

</div>

```kotlin
val dp = Array(n) { IntArray(n) { 0 } }

fun lps(start: Int, length: Int): Int {
    val end = start + length - 1
    return when {
        length in 0..1 -> length
        dp[start][end] != 0 -> dp[start][end]
        s[start] == s[end] -> lps(start + 1, length - 2) + 2
        else -> maxOf(lps(start + 1, length - 1), lps(start, length - 1))
    }
}
return lps(0, n) >= n - k
```

**Why does this share the interval DP structure of Longest Palindromic Substring ([9.5](../ch09-strings/longest-palindromic-substring.md))?** When the two endpoints of an interval match, both characters extend the interior palindrome by $2$; otherwise, the optimal subsequence drops either the left or the right endpoint. Caching on `(start, end)` yields an $O(n^2)$ algorithm that mirrors Longest Common Subsequence ([2.3](longest-common-subsequence.md)) applied to `s` and its reverse.

## Approach 1: LPS dynamic programming (reference implementation, optimal)

```kotlin
class ValidPalindrome_III {
    /**
     * @param s input string
     * @param k max deletions
     * @return  true iff k deletions can make it a palindrome
     */
    fun isValidPalindrome(s: String, k: Int): Boolean {
        val dp = Array(s.length) { IntArray(s.length) { 0 } }

        fun lps(start: Int, length: Int): Int {
            val end = start + length - 1
            return when {
                length in 0..1 -> length
                dp[start][end] != 0 -> dp[start][end]
                s[start] == s[end] -> lps(start + 1, length - 2) + 2
                else -> maxOf(lps(start + 1, length - 1), lps(start, length - 1))
            }
        }

        return lps(0, s.length) >= s.length - k
    }
}
```

```java
public class ValidPalindromeIII {
    private int[][] memo;

    private int lps(String s, int i, int j) {
        if (i > j) return 0;
        if (i == j) return 1;
        if (memo[i][j] != 0) return memo[i][j];

        if (s.charAt(i) == s.charAt(j)) {
            return memo[i][j] = 2 + lps(s, i + 1, j - 1);
        }

        return memo[i][j] = Math.max(lps(s, i + 1, j), lps(s, i, j - 1));
    }

    /**
     * @param s input string
     * @param k max deletions
     * @return  true iff k deletions can make it a palindrome
     */
    public boolean isValidPalindrome(String s, int k) {
        memo = new int[s.length()][s.length()];
        return lps(s, 0, s.length() - 1) >= s.length() - k;
    }
}
```

```cpp
#include <string>
#include <vector>
#include <algorithm>

class ValidPalindromeIII {
public:
    /**
     * @param s input string
     * @param k max deletions
     * @return  true iff k deletions can make it a palindrome
     */
    bool isValidPalindrome(std::string s, int k) {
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

        return dp[0][n - 1] >= n - k;
    }
};
```

```python
def is_valid_palindrome(s: str, k: int) -> bool:
    """
    @param s: input string
    @param k: max deletions
    @return:  true iff k deletions can make it a palindrome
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

    return dp[0][n - 1] >= n - k
```

```rust
impl Solution {
    /// @param s input string
    /// @param k max deletions
    /// @return  true iff k deletions can make it a palindrome
    pub fn is_valid_palindrome(s: String, k: i32) -> bool {
        let chars: Vec<char> = s.chars().collect();
        let n = chars.len();
        let mut dp = vec![vec![0; n]; n];

        for length in 1..=n {
            for i in 0..=(n - length) {
                let j = i + length - 1;
                dp[i][j] = if length == 1 {
                    1
                } else if chars[i] == chars[j] {
                    2 + dp[i + 1][j - 1]
                } else {
                    dp[i + 1][j].max(dp[i][j - 1])
                };
            }
        }
        dp[0][n - 1] >= n as i32 - k
    }
}
```

## Dry run

**Input:** `s = "abcdeca", k = 2`.

```
LPS of "abcdeca": "acdca" at indices a(0), c(2), d(3), c(5), a(6) -> length 5.
n = 7.  7 - 5 = 2 <= k=2 -> true ✓  (delete b and e)
```

## Complexity

**Time.** Let $n$ be the length of `s` and $T(n)$ be the total runtime. Filling the upper-triangular $n \times n$ interval table requires quadratic time:

$$
T(n) = O(n^2)
$$

There are $\frac{n(n + 1)}{2}$ intervals `(i, j)` with $0 \le i \le j < n$, and each cell updates in $O(1)$ time from previously computed subintervals.

**Space.** Letting $S(n)$ denote auxiliary memory, the 2-D DP table occupies quadratic space (reducible to $O(n)$ with rolling rows):

$$
S(n) = O(n^2)
$$

The table stores one integer LPS length per `(i, j)` pair across the $n \times n$ grid.

## Variants and follow-ups

- **Valid Palindrome II** ([9.24](../ch09-strings/valid-palindrome-ii.md)): the $k = 1$ special case solvable in $O(n)$ time with two pointers.
- **Longest Palindromic Subsequence**: the underlying interval recurrence wrapped by this decision problem.
- **Follow-up question:** "Why does $\text{LPS}(s) \ge n - k$ decide the problem?" Retaining a palindromic subsequence of length $L$ requires deleting exactly $n - L$ characters. Because the LPS maximizes $L$, $n - \text{LPS}(s)$ is the minimum possible number of deletions needed to form a palindrome.
