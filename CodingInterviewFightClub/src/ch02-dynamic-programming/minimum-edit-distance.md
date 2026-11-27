# 2.2 Minimum Edit Distance

> **Source:** [`src/main/kotlin/string/dynamic_programming/EditDistance.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/dynamic_programming/EditDistance.kt)
> **Pattern:** Two-dimensional dynamic programming on string prefixes

## The Problem

Given two strings `word1` (of length $m$) and `word2` (of length $n$), compute the **minimum number of single-character edit operations** required to transform `word1` into `word2` (the Levenshtein distance). Each of the following three operations incurs unit cost:

- **Insert** a character into `word1`.
- **Delete** a character from `word1`.
- **Replace** a character in `word1` with another character.

- Constraints: $0 \le m, n \le 500$.

## Examples

```
Example 1
Input:  word1 = "horse", word2 = "ros"
Output: 3
Explanation:
  horse -> rorse (replace 'h' with 'r')
  rorse -> rose  (delete 'r')
  rose  -> ros   (delete 'e')
  Total: 3 single-character edit operations.

Example 2
Input:  word1 = "intention", word2 = "execution"
Output: 5
Explanation:
  intention -> inention  (delete 't')
  inention  -> enention  (replace 'i' with 'e')
  enention  -> exention  (replace 'n' with 'x')
  exention  -> exection  (replace 'n' with 'c')
  exection  -> execution (insert 'u')
  Total: 5 single-character edit operations.
```

<figure>
<img src="../figures/ch02_minimum_edit_distance.svg" alt="Minimum Edit Distance diagram"/>
</figure>

## Intuition: Prefix Alignment and Edit Subproblems

Consider transforming `word1 = "horse"` into `word2 = "ros"` from the first example. Inspecting the trailing characters `'e'` and `'s'` reveals a mismatch, so any valid edit script must resolve that final position in one of three ways: delete `'e'` from `"horse"` (reducing the task to converting `"hors"` into `"ros"`), insert `'s'` into `"horse"` (reducing the task to converting `"horse"` into `"ro"`), or replace `'e'` with `'s'` (reducing the task to converting `"hors"` into `"ro"`). Every choice produces a strictly smaller prefix pair of the exact same problem; deleting `'e'` aligns the trailing `'s'` of `"hors"` with the trailing `'s'` of `"ros"` at zero cost, leaving `"hor"` versus `"ro"`.

An exhaustive recursive search that branches on all three edit operations at every mismatch explores up to $O(3^{\min(m, n)})$ states, which becomes intractable even for moderate strings of length 30. A greedy left-to-right alignment also fails because local character mismatches cannot predict whether a deletion or insertion will bring subsequent characters into alignment. For example, transforming `word1 = "abc"` into `word2 = "bc"` via greedy left-to-right replacement turns `'a'` into `'b'`, `'b'` into `'c'`, and deletes `'c'` (3 operations), whereas deleting `'a'` first aligns `"bc"` with `"bc"` in a single operation.

To capture all prefix alignments without redundant recomputation, let `i` ($0 \le i \le m$) denote the length of the prefix `word1[0..i)` (the first `i` characters of `word1`) and let `j` ($0 \le j \le n$) denote the length of the prefix `word2[0..j)` (the first `j` characters of `word2`), and define the two-dimensional prefix state:

$$
dp[i][j] = \text{min cost to convert } word1[0..i) \text{ into } word2[0..j)
$$

Each table cell `(i, j)` stores the optimal edit count for one prefix pair so that larger prefixes reuse it in $O(1)$ time, with the final answer located at `dp[m][n]`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Optimal substructure holds over string prefixes: any minimum-cost edit script transforming <code>word1[0..i)</code> into <code>word2[0..j)</code> must end with one of four actions at the trailing positions (a zero-cost match, a replacement, a deletion from <code>word1</code>, or an insertion into <code>word1</code>), and the preceding edits must form an optimal script for the resulting smaller prefix pair.

</div>

Comparing the final characters `word1[i - 1]` and `word2[j - 1]` partitions the transition into two cases:

- **Character match (`word1[i - 1] == word2[j - 1]`):** The trailing characters already align at zero cost, reducing the problem directly to the shorter prefixes: $dp[i][j] = dp[i - 1][j - 1]$.
- **Character mismatch:** One unit-cost operation must resolve the trailing position, yielding three candidate subproblems:
  - **Replace:** Transform `word1[i - 1]` into `word2[j - 1]` and align the remaining prefixes, costing $dp[i - 1][j - 1] + 1$.
  - **Delete:** Remove `word1[i - 1]` from `word1` and align `word1[0..i - 1)` with `word2[0..j)`, costing $dp[i - 1][j] + 1$.
  - **Insert:** Append `word2[j - 1]` to `word1` and align `word1[0..i)` with `word2[0..j - 1)`, costing $dp[i][j - 1] + 1$.

Combining both cases yields the classical Levenshtein recurrence:

$$
dp[i][j] =
\begin{cases}
dp[i-1][j-1] & \text{match} \\\\[1mm]
1 + \min(dp[i-1][j-1],\; dp[i-1][j],\; dp[i][j-1]) & \text{mismatch}
\end{cases}
$$

In table mechanics, a matching pair copies the upper-left diagonal cell `(i - 1, j - 1)` unchanged, whereas a mismatch writes `1` plus the smallest of the upper-left (replace), upper (delete), and left (insert) neighbor cells.

The boundary conditions are $dp[0][j] = j$ (inserting $j$ characters into an empty prefix) and $dp[i][0] = i$ (deleting $i$ characters to reach an empty prefix).

<div class="callout warn">
<span class="label">Boundary Condition</span>

Both strings may be empty ($0 \le m, n \le 500$). Initializing the entire first column to <code>dp[i][0] = i</code> and the entire first row to <code>dp[0][j] = j</code> handles empty inputs cleanly and anchors every interior transition. In the single-row space optimization, updating <code>dp[j]</code> overwrites the upper-left diagonal needed by column <code>j + 1</code>; saving <code>dp[j]</code> into a temporary variable before overwriting and rotating it into <code>prevDiagonal</code> preserves the exact dependency invariant.

</div>

<figure><img src="../figures/ch02_edit_distance_trace.svg" alt="Minimum Edit Distance: DP Table and Optimal Alignment"/></figure>

### State Progression Table

For `word1 = "horse"` and `word2 = "ros"`, populating `dp[i][j]` row by row produces the following progression:

| Row `i` (`word1[i-1]`) | `""` (`j=0`) | `r` (`j=1`) | `o` (`j=2`) | `s` (`j=3`) | Dominant Row Transition |
|---|---|---|---|---|---|
| `0` (`""`) | 0 | 1 | 2 | 3 | Base case: insert $j$ chars |
| `1` (`h`) | 1 | 1 | 2 | 3 | `(1,1)`: replace `'h'->'r'` ($0+1=1$) |
| `2` (`o`) | 2 | 2 | **1** | 2 | `(2,2)`: match `'o'=='o'` (copy `dp[1][1]=1`) |
| `3` (`r`) | 3 | **2** | 2 | 2 | `(3,1)`: match `'r'=='r'` (copy `dp[2][0]=2`) |
| `4` (`s`) | 4 | 3 | 3 | **2** | `(4,3)`: match `'s'=='s'` (copy `dp[3][2]=2`) |
| `5` (`e`) | 5 | 4 | 4 | **3** | `(5,3)`: delete `'e'` (`dp[4][3]+1=3`) |

## Approach 1: Unmemoized Recursion

Directly recursing on the three edit branches at every mismatch produces a recursion tree of branching factor $3$ and depth up to $m + n$, yielding $O(3^{\min(m, n)})$ worst-case time. Memoizing or tabulating the $(m + 1)(n + 1)$ distinct prefix pairs eliminates all redundant recomputation.

## Approach 2: Memoized Recursion (Repository Reference)

```kotlin
/**
 * @param word1 the source word
 * @param word2 the target word
 * @return      the minimum number of insert/delete/replace operations to convert word1 to word2
 */
fun minDistance(word1: String, word2: String): Int {
    val memo = mutableMapOf<String, Int>()

    /**
     * @param m the length of the word1 prefix under consideration
     * @param n the length of the word2 prefix under consideration
     * @return  min cost to convert word1[0..m) into word2[0..n)
     */
    fun solve(m: Int, n: Int): Int {
        val state = "$m.$n"
        memo[state]?.let { return it }

        return when {
            m == 0 -> n                                          // insert n chars
            n == 0 -> m                                          // delete m chars
            word1[m - 1] == word2[n - 1] -> solve(m - 1, n - 1)  // match, free
            else -> {
                val insert  = solve(m, n - 1)     // word1 gains word2[n-1]
                val delete  = solve(m - 1, n)     // word1 loses word1[m-1]
                val replace = solve(m - 1, n - 1) // both last chars replaced
                1 + minOf(insert, delete, replace)
            }
        }.also { memo[state] = it }
    }
    return solve(word1.length, word2.length)
}
```

> The repository implementation `EditDistance.kt` uses this top-down memoized structure over `(m, n)` states. Using a `Map<String, Int>` avoids pre-allocating a matrix at the cost of string key allocation; a flat `Array<IntArray>` initialized with `-1` sentinels or the bottom-up tabulation below eliminates hashing overhead.

## Approach 3: Bottom-Up Tabulation (Optimal)

```kotlin
/**
 * @param word1 the source word
 * @param word2 the target word
 * @return      the minimum edit distance (insert/delete/replace, cost 1 each)
 */
fun minDistance(word1: String, word2: String): Int {
    val m = word1.length
    val n = word2.length
    val dp = Array(m + 1) { IntArray(n + 1) }

    for (i in 0..m) dp[i][0] = i     // delete i chars to reach ""
    for (j in 0..n) dp[0][j] = j     // insert j chars to reach word2 from ""

    for (i in 1..m) {
        for (j in 1..n) {
            dp[i][j] = if (word1[i - 1] == word2[j - 1]) {
                dp[i - 1][j - 1]                       // match: free
            } else {
                1 + minOf(
                    dp[i - 1][j - 1],   // replace
                    dp[i - 1][j],       // delete from word1
                    dp[i][j - 1]        // insert into word1
                )
            }
        }
    }
    return dp[m][n]
}
```

```java
public class EditDistance {
    /**
     * @param word1 the source word
     * @param word2 the target word
     * @return      the minimum edit distance (insert/delete/replace, cost 1 each)
     */
    public int minDistance(String word1, String word2) {
        int m = word1.length(), n = word2.length();
        int[][] dp = new int[m + 1][n + 1];

        for (int i = 0; i <= m; i++) dp[i][0] = i;
        for (int j = 0; j <= n; j++) dp[0][j] = j;

        for (int i = 1; i <= m; i++) {
            for (int j = 1; j <= n; j++) {
                if (word1.charAt(i - 1) == word2.charAt(j - 1)) {
                    dp[i][j] = dp[i - 1][j - 1];
                } else {
                    dp[i][j] = 1 + Math.min(dp[i - 1][j - 1],
                                    Math.min(dp[i - 1][j], dp[i][j - 1]));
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

class EditDistance {
public:
    /**
     * @param word1 the source word
     * @param word2 the target word
     * @return      the minimum edit distance (insert/delete/replace, cost 1 each)
     */
    int minDistance(const std::string& word1, const std::string& word2) {
        int m = (int)word1.size(), n = (int)word2.size();
        std::vector<std::vector<int>> dp(m + 1, std::vector<int>(n + 1, 0));

        for (int i = 0; i <= m; i++) dp[i][0] = i;
        for (int j = 0; j <= n; j++) dp[0][j] = j;

        for (int i = 1; i <= m; i++) {
            for (int j = 1; j <= n; j++) {
                if (word1[i - 1] == word2[j - 1]) {
                    dp[i][j] = dp[i - 1][j - 1];
                } else {
                    dp[i][j] = 1 + std::min({dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1]});
                }
            }
        }

        return dp[m][n];
    }
};
```

```python
def min_distance(word1: str, word2: str) -> int:
    """
    @param word1: the source word
    @param word2: the target word
    @return:      the minimum edit distance (insert/delete/replace, cost 1 each)
    """
    m, n = len(word1), len(word2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if word1[i - 1] == word2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(
                    dp[i - 1][j - 1],   # replace
                    dp[i - 1][j],       # delete from word1
                    dp[i][j - 1]        # insert into word1
                )

    return dp[m][n]
```

```rust
impl Solution {
    /// @param word1 the source word
    /// @param word2 the target word
    /// @return      the minimum edit distance (insert/delete/replace, cost 1 each)
    pub fn min_distance(word1: String, word2: String) -> i32 {
        let (b1, b2) = (word1.as_bytes(), word2.as_bytes());
        let (m, n) = (b1.len(), b2.len());
        let mut dp = vec![vec![0i32; n + 1]; m + 1];

        for i in 0..=m { dp[i][0] = i as i32; }
        for j in 0..=n { dp[0][j] = j as i32; }

        for i in 1..=m {
            for j in 1..=n {
                dp[i][j] = if b1[i - 1] == b2[j - 1] {
                    dp[i - 1][j - 1]
                } else {
                    1 + dp[i - 1][j - 1].min(dp[i - 1][j]).min(dp[i][j - 1])
                };
            }
        }
        dp[m][n]
    }
}
```

### Approach 4: Single-Row Space Optimization

Because row $i$ references only row $i - 1$, the two-dimensional table can be compressed to a single one-dimensional array of length $\min(m, n) + 1$. The only entry overwritten before its final use is the upper-left diagonal `dp[i - 1][j - 1]`, which is preserved in a scalar variable `prevDiagonal` immediately before each cell is updated:

```kotlin
fun minDistance(s1: String, s2: String): Int {
    val m = s1.length
    val n = s2.length

    // Keep the shorter string as the row width
    if (m < n) return minDistance(s2, s1)

    val dp = IntArray(n + 1)
    for (j in 0..n) dp[j] = j                 // first row: s1 empty, j insertions

    for (i in 1..m) {
        var prevDiagonal = dp[0]              // dp[i-1][j-1] from the previous row
        dp[0] = i                             // first column: s2 empty, i deletions

        for (j in 1..n) {
            val temp = dp[j]                  // save current before overwriting
            dp[j] = when {
                s1[i - 1] == s2[j - 1] -> prevDiagonal
                else -> 1 + minOf(prevDiagonal, dp[j], dp[j - 1])
            }
            prevDiagonal = temp               // becomes the diagonal for the next j
        }
    }
    return dp[n]
}
```

At the point `minOf` executes for index `j`, `dp[j]` still holds the previous row's value $dp[i - 1][j]$ (deletion), `dp[j - 1]` already holds the current row's updated value $dp[i][j - 1]$ (insertion), and `prevDiagonal` holds the saved diagonal $dp[i - 1][j - 1]$ (replacement). Swapping the strings when $m < n$ guarantees $O(\min(m, n))$ auxiliary space while maintaining $O(mn)$ time.

## Dry Run

**Input:** `word1 = "horse"`, `word2 = "ros"`. Populating the $(m + 1) \times (n + 1)$ table:

```
      ""   r   o   s
""     0   1   2   3
h      1   1   2   3
o      2   2   1   2
r      3   2   2   2
s      4   3   3   2
e      5   4   4   3
```

Representative cell transitions:

```
i=1 (h): j=1: 'h' vs 'r' mismatch -> 1 + min(dp[0][0]=0, dp[0][1]=1, dp[1][0]=1) = 1  (replace h->r)
i=2 (o): j=2: 'o'=='o' match -> dp[1][1] = 1
i=2 (o): j=3: 'o' vs 's' mismatch -> 1 + min(dp[1][2]=2, dp[1][3]=3, dp[2][2]=1) = 2
i=5 (e): j=3: 'e' vs 's' mismatch -> 1 + min(dp[4][2]=3, dp[4][3]=2, dp[5][2]=4) = 3
```

The final answer is `dp[5][3] = 3`. Backtracking from `(5, 3)` to `(0, 0)` reconstructs an optimal edit script:

```
(5,3) 'e' vs 's' -> delete 'e' (from dp[4][3] = 2)
(4,3) 's' == 's' -> match, move diagonal (from dp[3][2] = 2)
(3,2) 'r' vs 'o' -> delete 'r' (from dp[2][2] = 1)
(2,2) 'o' == 'o' -> match, move diagonal (from dp[1][1] = 1)
(1,1) 'h' vs 'r' -> replace 'h' with 'r' (from dp[0][0] = 0)
Script: replace 'h'->'r', match 'o', delete 'r', match 's', delete 'e' (3 operations)
```

## Complexity

**Time.** Every cell $(i, j)$ in the $(m + 1) \times (n + 1)$ table is computed once in $O(1)$ time, giving $O(mn)$ total time.

**Space.** The full two-dimensional table uses $\Theta(mn)$ space. Because each row depends solely on the immediately preceding row, rolling-row compression reduces auxiliary space to $O(\min(m, n))$ (using either two rows or a single row with a saved diagonal variable).

## Variants and Follow-Ups

- **Longest Common Subsequence ([2.3](longest-common-subsequence.md)):** For two strings $s_1$ and $s_2$ of lengths $m$ and $n$, restricting the operation set to insertions and deletions only (forbidding unit-cost replacements) yields the identity $\text{distance}(s_1, s_2) = m + n - 2 \cdot \text{LCS}(s_1, s_2)$, which is also the basis for *Delete Operation for Two Strings*.
- **Text differencing and spell checking:** Production diff engines (such as Myers' $O((m + n)D)$ difference algorithm used in `git diff`) and fuzzy spell-checking indices generalize this recurrence by exploiting small edit distances $D$ or automaton-based pruning.
- **Weighted edit operations:** Assigning distinct positive costs $c_{\text{ins}}, c_{\text{del}}, c_{\text{rep}}$ to the three operations preserves the exact table structure; only the additive constants in the mismatch branch change to $\min(dp[i - 1][j - 1] + c_{\text{rep}},\; dp[i - 1][j] + c_{\text{del}},\; dp[i][j - 1] + c_{\text{ins}})$.
- **Edit script reconstruction:** Retaining the full $\Theta(mn)$ table allows reconstructing an optimal sequence of operations in $O(m + n)$ time by walking backward from `(m, n)` to `(0, 0)` along the predecessor that achieved each cell's minimum value. When linear space is required alongside full script reconstruction, Hirschberg's divide-and-conquer algorithm recovers the alignment in $O(mn)$ time and $O(\min(m, n))$ space.
