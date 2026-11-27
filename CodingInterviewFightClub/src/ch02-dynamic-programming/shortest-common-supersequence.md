# 2.28 Shortest Common Supersequence

> **Source**: [`src/main/kotlin/string/dynamic_programming/ShortestCommonSupersequence.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/dynamic_programming/ShortestCommonSupersequence.kt)
> **Pattern**: LCS table + backtrace · **Core page**

## The Problem

Given two strings `X` and `Y` of lengths $m$ and $n$, construct and return the shortest string $S$ that contains both `X` and `Y` as subsequences. If multiple shortest common supersequences exist, any valid one may be returned.

- Constraints: $1 \le m, n \le 1000$, consisting of lowercase English letters.

## Examples

```
Example 1
Input:  X = "abac", Y = "cab"
Output: "cabac"
Explanation:
  "abac" appears as a subsequence at indices 1..4 (c[abac]) and "cab" appears
  at indices 0..2 ([cab]ac). Because LCS("abac", "cab") = "ab" (length 2),
  the minimum supersequence length is 4 + 3 - 2 = 5.

Example 2
Input:  X = "aaaaaaaa", Y = "aaaaaaaa"
Output: "aaaaaaaa"
Explanation:
  Both strings are identical (LCS length 8), so the shortest common
  supersequence has length 8 + 8 - 8 = 8, which is the string itself.
```

<figure>
<img src="../figures/ch02_shortest_common_supersequence.svg" alt="Shortest Common Supersequence diagram"/>
</figure>

## Intuition: Merging Around the Longest Common Subsequence

Consider the example `X = "abac"` (length $m = 4$) and `Y = "cab"` (length $n = 3$). Concatenating the two strings produces `"abaccab"` (length $7$), which contains both inputs as subsequences but wastes two characters by emitting the shared subsequence `"ab"` twice. Aligning `"ab"` so it appears once weaves `Y`'s leading `'c'`, the shared `"ab"`, and `X`'s trailing `"ac"` into `"cabac"`, which has length $4 + 3 - 2 = 5$. Every character shared in order between `X` and `Y` saves one character in the merged output.

An exhaustive search that branches on emitting the next character from `X` or `Y` whenever they differ explores $O(2^{m + n})$ merge sequences, which grows exponentially for $m, n \le 1000$. A greedy heuristic that merges characters as soon as the front of `X` appears anywhere ahead in `Y` also fails. Consider `X = "xab"` and `Y = "abx"`: greedily matching `X[0] = 'x'` with `Y[2] = 'x'` forces emitting `"ab"` from `Y`, then `'x'`, then `"ab"` from `X`, producing `"abxab"` (length 5), whereas merging the shared subsequence `"ab"` produces `"xabx"` (length 4).

Any common supersequence $S$ of `X` and `Y` must include every character of `X` in order and every character of `Y` in order. A character in $S$ can simultaneously serve both strings if and only if it belongs to a common subsequence of `X` and `Y`. Consequently, minimizing $|S|$ is equivalent to maximizing the number of shared characters, which is precisely the length of the [Longest Common Subsequence](longest-common-subsequence.md). Letting $|X| = m$ and $|Y| = n$ denote the input lengths, $|\text{LCS}(X, Y)|$ their longest common subsequence length, and $|\text{SCS}(X, Y)|$ the length of their shortest common supersequence:

$$
|\text{SCS}(X, Y)| = |X| + |Y| - |\text{LCS}(X, Y)|
$$

In the algorithm, backtracking from `(m, n)` to `(0, 0)` through the LCS table advances both pointers diagonally on every matched LCS character and emits that character once instead of twice, subtracting $1$ from the concatenation length $m + n$ on each diagonal step.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every character in the longest common subsequence is emitted once instead of twice during the merge. Computing the $(m + 1) \times (n + 1)$ LCS table determines the optimal alignment length, and backtracking from <code>(m, n)</code> to <code>(0, 0)</code> emits each shared LCS character once on a diagonal step and each unshared character on an upward or leftward step.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Unlike scalar LCS length computation, constructing the supersequence string requires retaining the full $\Theta(mn)$ table so backtracking can inspect <code>dp[i - 1][j]</code> and <code>dp[i][j - 1]</code>; rolling-row compression discards the path information. In addition, once the main backtracking loop terminates (<code>i == 0</code> or <code>j == 0</code>), two draining loops must append all remaining prefix characters of whichever string is not yet exhausted, and the accumulated buffer must be reversed because backtracking walks from suffix to prefix.

</div>

### Backtracking State Progression

For `X = "abac"` ($m = 4$) and `Y = "cab"` ($n = 3$), the LCS table yields `dp[4][3] = 2` (LCS `"ab"`), and the pointer pair `(i, j)` walks backward from `(4, 3)` to `(0, 0)` as follows:

| Step | State `(i, j)` | Characters `X[i-1]`, `Y[j-1]` | Neighbor Comparison | Emitted Char | Next State | Buffer (reversed at end) |
|---|---|---|---|---|---|---|
| 1 | `(4, 3)` | `'c'`, `'b'` | `dp[3][3]=2 > dp[4][2]=1` (move up) | `'c'` | `(3, 3)` | `"c"` |
| 2 | `(3, 3)` | `'a'`, `'b'` | `dp[2][3]=2 > dp[3][2]=1` (move up) | `'a'` | `(2, 3)` | `"ca"` |
| 3 | `(2, 3)` | `'b'`, `'b'` | Equal (diagonal LCS match) | `'b'` | `(1, 2)` | `"cab"` |
| 4 | `(1, 2)` | `'a'`, `'a'` | Equal (diagonal LCS match) | `'a'` | `(0, 1)` | `"caba"` |
| 5 | `(0, 1)` | `i == 0`, drain `Y[0]='c'` | Prefix drain (`j > 0`) | `'c'` | `(0, 0)` | `"cabac"` |

First, compute the standard $(m + 1) \times (n + 1)$ LCS dynamic programming table $\text{dp}[i][j] = |\text{LCS}(X[0..i-1], Y[0..j-1])|$, where $i \in \{0, 1, \dots, m\}$ is the prefix length of `X` and $j \in \{0, 1, \dots, n\}$ is the prefix length of `Y`. Then reconstruct a concrete witness by backtracking from $(m, n)$ to $(0, 0)$:

```kotlin
val dp = Array(m + 1) { IntArray(n + 1) }
for (i in 1..m) for (j in 1..n) {
    dp[i][j] = if (X[i - 1] == Y[j - 1]) dp[i - 1][j - 1] + 1 else maxOf(dp[i - 1][j], dp[i][j - 1])
}

val scs = StringBuilder()
var (i, j) = m to n
while (i > 0 && j > 0) {
    when {
        X[i - 1] == Y[j - 1] -> { scs.append(X[i - 1]); i--; j-- }
        dp[i - 1][j] > dp[i][j - 1] -> { scs.append(X[i - 1]); i-- }
        else -> { scs.append(Y[j - 1]); j-- }
    }
}
while (i > 0) { scs.append(X[i - 1]); i-- }
while (j > 0) { scs.append(Y[j - 1]); j-- }
return scs.reverse().toString()
```

**Correctness of the Backtracking Rules.** At state $(i, j)$ with $i > 0$ and $j > 0$, three mutually exclusive transitions preserve the optimal LCS alignment:
1. When `X[i - 1] == Y[j - 1]`, the shared character belongs to an optimal LCS; emit it once and step diagonally to $(i - 1, j - 1)$.
2. When the characters differ and `dp[i - 1][j] > dp[i][j - 1]`, the optimal LCS for $(i, j)$ does not use `X[i - 1]`; emit `X[i - 1]` and step up to $(i - 1, j)$.
3. Otherwise, emit `Y[j - 1]` and step left to $(i, j - 1)$.

Once either index reaches $0$, append the remaining prefix characters of the other string. Because characters are emitted from the ends of `X` and `Y` backward toward index $0$, reversing the accumulated buffer yields a valid shortest common supersequence. This extends the LCS table machinery of [Delete Operation for Two Strings](delete-operations-for-two-strings.md) from scalar distance computation to constructive string synthesis.

## Approach 1: LCS Table Construction and Backtracking (Optimal)

```kotlin
class ShortestCommonSupersequence {
    /**
     * @param X first string
     * @param Y second string
     * @return  shortest common supersequence
     */
    fun shortestCommonSupersequence(X: String, Y: String): String? {
        val (m, n) = X.length to Y.length
        val dp = Array(m + 1) { IntArray(n + 1) }

        for (i in 1..m) for (j in 1..n) {
            dp[i][j] = if (X[i - 1] == Y[j - 1]) dp[i - 1][j - 1] + 1 else maxOf(dp[i - 1][j], dp[i][j - 1])
        }

        val scs = StringBuilder()
        var (i, j) = m to n

        while (i > 0 && j > 0) {
            when {
                X[i - 1] == Y[j - 1] -> { scs.append(X[i - 1]); i--; j-- }
                dp[i - 1][j] > dp[i][j - 1] -> { scs.append(X[i - 1]); i-- }
                else -> { scs.append(Y[j - 1]); j-- }
            }
        }
        while (i > 0) { scs.append(X[i - 1]); i-- }
        while (j > 0) { scs.append(Y[j - 1]); j-- }

        return scs.reverse().toString()
    }
}
```

```java
public class ShortestCommonSupersequence {
    /**
     * @param X first string
     * @param Y second string
     * @return  shortest common supersequence
     */
    public String shortestCommonSupersequence(String X, String Y) {
        int m = X.length(), n = Y.length();
        int[][] dp = new int[m + 1][n + 1];

        for (int i = 1; i <= m; i++)
            for (int j = 1; j <= n; j++)
                dp[i][j] = X.charAt(i - 1) == Y.charAt(j - 1)
                    ? dp[i - 1][j - 1] + 1 : Math.max(dp[i - 1][j], dp[i][j - 1]);

        StringBuilder scs = new StringBuilder();
        int i = m, j = n;

        while (i > 0 && j > 0) {
            if (X.charAt(i - 1) == Y.charAt(j - 1)) { scs.append(X.charAt(i - 1)); i--; j--; }
            else if (dp[i - 1][j] > dp[i][j - 1]) { scs.append(X.charAt(i - 1)); i--; }
            else { scs.append(Y.charAt(j - 1)); j--; }
        }

        while (i > 0) scs.append(X.charAt(--i));
        while (j > 0) scs.append(Y.charAt(--j));

        return scs.reverse().toString();
    }
}
```

```cpp
#include <string>
#include <vector>
#include <algorithm>

class ShortestCommonSupersequence {
public:
    /**
     * @param X first string
     * @param Y second string
     * @return  shortest common supersequence
     */
    std::string shortestCommonSupersequence(std::string X, std::string Y) {
        int m = X.size(), n = Y.size();
        std::vector<std::vector<int>> dp(m + 1, std::vector<int>(n + 1));

        for (int i = 1; i <= m; i++)
            for (int j = 1; j <= n; j++)
                dp[i][j] = X[i - 1] == Y[j - 1]
                    ? dp[i - 1][j - 1] + 1 : std::max(dp[i - 1][j], dp[i][j - 1]);

        std::string scs;
        int i = m, j = n;

        while (i > 0 && j > 0) {
            if (X[i - 1] == Y[j - 1]) { scs += X[i - 1]; i--; j--; }
            else if (dp[i - 1][j] > dp[i][j - 1]) { scs += X[i - 1]; i--; }
            else { scs += Y[j - 1]; j--; }
        }

        while (i > 0) scs += X[--i];
        while (j > 0) scs += Y[--j];

        std::reverse(scs.begin(), scs.end());
        return scs;
    }
};
```

```python
def shortest_common_supersequence(X: str, Y: str) -> str:
    """
    @param X: first string
    @param Y: second string
    @return:  shortest common supersequence
    """
    m, n = len(X), len(Y)
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            dp[i][j] = dp[i - 1][j - 1] + 1 if X[i - 1] == Y[j - 1] else max(dp[i - 1][j], dp[i][j - 1])

    scs = []
    i, j = m, n

    while i > 0 and j > 0:
        if X[i - 1] == Y[j - 1]:
            scs.append(X[i - 1]); i -= 1; j -= 1
        elif dp[i - 1][j] > dp[i][j - 1]:
            scs.append(X[i - 1]); i -= 1
        else:
            scs.append(Y[j - 1]); j -= 1

    scs.extend(X[:i])
    scs.extend(Y[:j])
    return "".join(reversed(scs))
```

```rust
impl Solution {
    /// @param X first string
    /// @param Y second string
    /// @return  shortest common supersequence
    pub fn shortest_common_supersequence(X: String, Y: String) -> String {
        let (xb, yb) = (X.as_bytes(), Y.as_bytes());
        let (m, n) = (xb.len(), yb.len());
        let mut dp = vec![vec![0; n + 1]; m + 1];

        for i in 1..=m {
            for j in 1..=n {
                dp[i][j] = if xb[i - 1] == yb[j - 1] { dp[i - 1][j - 1] + 1 }
                           else { dp[i - 1][j].max(dp[i][j - 1]) };
            }
        }

        let mut scs: Vec<u8> = Vec::new();
        let (mut i, mut j) = (m, n);

        while i > 0 && j > 0 {
            if xb[i - 1] == yb[j - 1] { scs.push(xb[i - 1]); i -= 1; j -= 1; }
            else if dp[i - 1][j] > dp[i][j - 1] { scs.push(xb[i - 1]); i -= 1; }
            else { scs.push(yb[j - 1]); j -= 1; }
        }

        while i > 0 { scs.push(xb[i - 1]); i -= 1; }
        while j > 0 { scs.push(yb[j - 1]); j -= 1; }

        scs.reverse();
        String::from_utf8(scs).unwrap()
    }
}
```

## Dry Run

**Input:** `X = "abac"` ($m = 4$), `Y = "cab"` ($n = 3$).

```
LCS table dp[i][j] (rows: "" a b a c, cols: "" c a b):
      ""  c  a  b
  ""   0  0  0  0
  a    0  0  1  1
  b    0  0  1  2
  a    0  0  1  2
  c    0  1  1  2

Backtrace from (4, 3):
  (4, 3): X[3]='c' != Y[2]='b'; dp[3][3]=2 > dp[4][2]=1 -> append 'c', move to (3, 3)
  (3, 3): X[2]='a' != Y[2]='b'; dp[2][3]=2 > dp[3][2]=1 -> append 'a', move to (2, 3)
  (2, 3): X[1]='b' == Y[2]='b'                          -> append 'b', move to (1, 2)
  (1, 2): X[0]='a' == Y[1]='a'                          -> append 'a', move to (0, 1)
  i == 0, j == 1: drain Y[0]='c'                        -> append 'c', move to (0, 0)

Accumulated buffer: "cabac" (reversed: "cabac")
Verification: "abac" is a subsequence of "cabac" (indices 1, 2, 3, 4);
              "cab"  is a subsequence of "cabac" (indices 0, 1, 2).
Length: 4 + 3 - 2 = 5.
```

Each diagonal step consumes one character from both `X` and `Y` simultaneously, reducing the total emitted length by $1$ relative to concatenation. Because the LCS `"ab"` has length $2$, exactly two diagonal steps occur, guaranteeing an output length of $m + n - 2 = 5$.

## Complexity

Let $m = |X|$ and $n = |Y|$ denote the lengths of the two input strings.

**Time.** Filling the $(m + 1) \times (n + 1)$ LCS table takes $O(m \cdot n)$ time, and backtracking visits at most $m + n$ cells:

$$
T(m, n) = O(m \cdot n)
$$

Each cell of `dp` is computed in $O(1)$ time, and every step of the backtracking loop decrements `i`, `j`, or both by $1$ until reaching `(0, 0)`.

**Space.** Retaining the full table for backtracking requires $O(m \cdot n)$ auxiliary space:

$$
S(m, n) = O(m \cdot n)
$$

The algorithm stores all $(m + 1)(n + 1)$ integer LCS lengths in memory so that backtracking can compare `dp[i - 1][j]` against `dp[i][j - 1]` at each step, plus $O(m + n)$ space for the output buffer.

## Variants and Follow-Ups

- **Longest Common Subsequence ([2.3](longest-common-subsequence.md)):** Computes the underlying table length without string reconstruction, permitting $O(\min(m, n))$ space compression.
- **Delete Operation for Two Strings ([2.24](delete-operations-for-two-strings.md)):** Uses the same LCS identity to compute the minimum edit distance under deletions only, equal to $m + n - 2 \cdot |\text{LCS}(X, Y)|$.
- **Proof of the Length Identity $|\text{SCS}| = m + n - |\text{LCS}|$:** Any common supersequence of length $L$ partitions its $L$ positions into characters matched to `X` only, characters matched to `Y` only, and $k$ characters matched to both `X` and `Y`. Those $k$ shared positions form a common subsequence of `X` and `Y`, so $k \le |\text{LCS}|$ and $L = m + n - k \ge m + n - |\text{LCS}|$. Backtracking along an optimal LCS achieves equality, establishing both lower and upper bounds.
