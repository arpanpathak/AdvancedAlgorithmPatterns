# 2.33 Palindrome Partitioning II

> **Source**: [`src/main/kotlin/string/dynamic_programming/PalindromePartitioning_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/dynamic_programming/PalindromePartitioning_II.kt)
> **Pattern**: palindrome-table + min-cut DP · **Core page**

## The Problem

Given a string `s` of length $n$, partition `s` into one or more non-empty contiguous substrings such that every substring in the partition is a palindrome (reads identically forwards and backwards). Return the **minimum number of cuts** required; if `s` is already a palindrome, return `0`.

- Constraints: $1 \le n \le 2000$; `s` consists of lowercase English letters.

## Examples

```
Example 1
Input:  s = "aab"
Output: 1
Explanation:
  Cutting between indices 1 and 2 produces "aa" | "b", where both substrings
  are palindromes. Because "aab" is not a palindrome, 0 cuts is impossible,
  so 1 cut is minimal.

Example 2
Input:  s = "a"
Output: 0
Explanation:
  A single-character string is already a palindrome and requires 0 cuts.
```

<figure>
<img src="../figures/ch02_palindrome_partitioning_ii.svg" alt="Palindrome Partitioning II diagram"/>
</figure>

## Intuition: Interleaved Palindrome Table and Minimum-Cut DP

Consider the example `s = "aab"`: placing one cut after `"aa"` yields `"aa" | "b"`, where both pieces are palindromes, so the minimum cut count is `1` (compared to `2` cuts for `"a" | "a" | "b"`). Taking the longest palindromic prefix greedily fails on slightly richer inputs such as `s = "aaaba"`: stripping `"aaa"` leaves `"ba"` and forces `2` cuts (`"aaa" | "b" | "a"`), whereas cutting earlier after `"aa"` exposes the palindrome `"aba"` and requires only `1` cut (`"aa" | "aba"`). More generally, a string `s` of length $n$ has $n - 1$ interior positions where a cut may be placed, yielding $2^{n - 1}$ possible partitions; exhaustively testing all $2^{n - 1}$ partitions and verifying palindromic segments requires $O(n \cdot 2^n)$ time, which is intractable for $n = 2000$.

Optimal substructure arises when the partition is anchored at the rightmost prefix boundary. Let `end` (with $0 \le \text{end} < n$) denote the inclusive right endpoint of the prefix `s[0..end]`, let `start` (with $0 \le \text{start} \le \text{end}$) denote the inclusive left endpoint of its final palindromic segment `s[start..end]`, let `minCuts[end]` denote the minimum number of cuts needed to partition `s[0..end]` into palindromes, and let `isPalindrome[start][end]` denote a boolean flag that is true if and only if `s[start..end]` is a palindrome. In any optimal partition of `s[0..end]`, the final segment is a palindromic suffix `s[start..end]`, and the preceding prefix `s[0..start - 1]` must itself be partitioned optimally. This yields the recurrence:

$$
\text{minCuts}[\text{end}] = \min_{\substack{0 \le \text{start} \le \text{end} \\\\ \text{isPalindrome}[\text{start}][\text{end}]}}
\begin{cases}
0 & \text{if } \text{start} = 0 \\\\
\text{minCuts}[\text{start} - 1] + 1 & \text{if } \text{start} > 0
\end{cases}
$$

For each right endpoint `end`, the inner loop scans every candidate boundary `start` whose suffix `s[start..end]` is a palindrome, either setting the cut count to `0` when the entire prefix is a palindrome (`start = 0`) or reusing the cached prefix optimum `minCuts[start - 1]` plus `1` new cut.

Testing whether `s[start..end]` is a palindrome directly inside the inner loop would cost $O(n)$ per pair, inflating total time to $O(n^3)$. Maintaining a coupled boolean table `isPalindrome[start][end]` (analogous to [9.5](../ch09-strings/longest-palindromic-substring.md)) reduces every palindrome query to $O(1)$: `s[start..end]` is a palindrome if and only if `s[start] == s[end]` and either `end - start <= 2` or `isPalindrome[start + 1][end - 1]` is true. As `end` sweeps from `0` to `n - 1`, every required interior entry `isPalindrome[start + 1][end - 1]` belongs to column `end - 1` (already finalized), and every required cut count `minCuts[start - 1]` belongs to a shorter prefix (also finalized).

The table below traces the evolution of `isPalindrome` and `minCuts` on the greedy counterexample `s = "aaaba"`:

| `end` | `s[end]` | Palindromic Suffixes `s[start..end]` | Candidate Cut Counts | `minCuts[end]` | Optimal Partition of `s[0..end]` |
| :---: | :---: | :--- | :--- | :---: | :--- |
| 0 | `'a'` | `[0..0]` `"a"` | `start=0 -> 0` | 0 | `"a"` |
| 1 | `'a'` | `[0..1]` `"aa"`, `[1..1]` `"a"` | `0`, `minCuts[0]+1 = 1` | 0 | `"aa"` |
| 2 | `'a'` | `[0..2]` `"aaa"`, `[1..2]` `"aa"`, `[2..2]` `"a"` | `0`, `1`, `1` | 0 | `"aaa"` |
| 3 | `'b'` | `[3..3]` `"b"` | `minCuts[2]+1 = 1` | 1 | `"aaa" \| "b"` |
| 4 | `'a'` | `[2..4]` `"aba"`, `[4..4]` `"a"` | `minCuts[1]+1 = 1`, `minCuts[3]+1 = 2` | **1** | `"aa" \| "aba"` |

<div class="callout keyidea">
<span class="label">Key idea</span>

Interleaving the two-dimensional palindrome recurrence with the one-dimensional prefix minimum-cut recurrence eliminates redundant substring checks and computes both tables in a single $O(n^2)$ sweep. Every state at column <code>end</code> depends strictly on column <code>end - 1</code> and earlier prefix entries <code>minCuts[0..end - 1]</code>.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Three boundary invariants prevent subtle errors. First, initializing <code>currentMinCuts = end</code> establishes the worst-case upper bound of cutting between every adjacent character pair. Second, the guard <code>end - start &lt;= 2</code> handles lengths 1, 2, and 3 directly without querying <code>isPalindrome[start + 1][end - 1]</code>. Third, when <code>start == 0</code>, the entire prefix <code>s[0..end]</code> is a single palindrome requiring <code>0</code> cuts, avoiding an invalid lookup at <code>minCuts[-1]</code>.

</div>

```kotlin
val isPalindrome = Array(length) { BooleanArray(length) }
val minCuts = IntArray(length) { 0 }

for (end in 0 until length) {
    var currentMinCuts = end        // worst case: cut after every char

    for (start in 0..end) {
        if (s[start] == s[end] && (end - start <= 2 || isPalindrome[start + 1][end - 1])) {
            isPalindrome[start][end] = true

            currentMinCuts = if (start == 0) 0        // the whole prefix is a palindrome
                             else minOf(currentMinCuts, minCuts[start - 1] + 1)
        }
    }
    minCuts[end] = currentMinCuts
}
return minCuts[length - 1]
```

**Why interleave the two tables?** Determining whether `s[start..end]` is a palindrome depends only on `isPalindrome[start + 1][end - 1]`, which has a strictly smaller right endpoint `end - 1` and is already computed. Interleaving allows `minCuts[end]` to update immediately whenever a palindromic suffix `s[start..end]` is identified.

## Approach 1: Interleaved Palindrome and Cut DP (Optimal)

```kotlin
class PalindromePartitioning_II {
    /**
     * @param s input string
     * @return  minimum palindrome cuts
     */
    fun minCut(s: String): Int {
        val length = s.length
        val isPalindrome = Array(length) { BooleanArray(length) { false } }
        val minCuts = IntArray(length) { 0 }

        for (end in 0 until length) {
            var currentMinCuts = end

            for (start in 0..end) {
                if (s[start] == s[end] && (end - start <= 2 || isPalindrome[start + 1][end - 1])) {
                    isPalindrome[start][end] = true

                    currentMinCuts = if (start == 0) 0
                                     else minOf(currentMinCuts, minCuts[start - 1] + 1)
                }
            }
            minCuts[end] = currentMinCuts
        }
        return minCuts[length - 1]
    }
}
```

```java
public class PalindromePartitioningII {
    /**
     * @param s input string
     * @return  minimum palindrome cuts
     */
    public int minCut(String s) {
        int n = s.length();
        boolean[][] pal = new boolean[n][n];
        int[] cuts = new int[n];

        for (int end = 0; end < n; end++) {
            int best = end;

            for (int start = 0; start <= end; start++) {
                if (s.charAt(start) == s.charAt(end)
                        && (end - start <= 2 || pal[start + 1][end - 1])) {
                    pal[start][end] = true;
                    best = start == 0 ? 0 : Math.min(best, cuts[start - 1] + 1);
                }
            }
            cuts[end] = best;
        }

        return cuts[n - 1];
    }
}
```

```cpp
#include <string>
#include <vector>
#include <algorithm>

class PalindromePartitioningII {
public:
    /**
     * @param s input string
     * @return  minimum palindrome cuts
     */
    int minCut(std::string s) {
        int n = s.size();
        std::vector<std::vector<bool>> pal(n, std::vector<bool>(n, false));
        std::vector<int> cuts(n, 0);

        for (int end = 0; end < n; end++) {
            int best = end;

            for (int start = 0; start <= end; start++) {
                if (s[start] == s[end] && (end - start <= 2 || pal[start + 1][end - 1])) {
                    pal[start][end] = true;
                    best = start == 0 ? 0 : std::min(best, cuts[start - 1] + 1);
                }
            }
            cuts[end] = best;
        }

        return cuts[n - 1];
    }
};
```

```python
def min_cut(s: str) -> int:
    """
    @param s: input string
    @return:  minimum palindrome cuts
    """
    n = len(s)
    is_pal = [[False] * n for _ in range(n)]
    cuts = [0] * n

    for end in range(n):
        best = end

        for start in range(end + 1):
            if s[start] == s[end] and (end - start <= 2 or is_pal[start + 1][end - 1]):
                is_pal[start][end] = True
                best = 0 if start == 0 else min(best, cuts[start - 1] + 1)

        cuts[end] = best

    return cuts[-1]
```

```rust
impl Solution {
    /// @param s input string
    /// @return  minimum palindrome cuts
    pub fn min_cut(s: String) -> i32 {
        let bytes = s.as_bytes();
        let n = bytes.len();
        let mut is_pal = vec![vec![false; n]; n];
        let mut cuts = vec![0; n];

        for end in 0..n {
            let mut best = end;

            for start in 0..=end {
                if bytes[start] == bytes[end]
                    && (end - start <= 2 || is_pal[start + 1][end - 1])
                {
                    is_pal[start][end] = true;
                    best = if start == 0 { 0 } else { best.min(cuts[start - 1] + 1) };
                }
            }
            cuts[end] = best;
        }
        cuts[n - 1] as i32
    }
}
```

## Dry Run

**Input:** `s = "aab"`.

```
end=0 'a': start 0: 'a'=='a' -> pal[0][0]=true.  start==0 -> best=0.  cuts[0]=0.
end=1 'a': start 0: 'a'=='a' && 1-0<=2 -> pal[0][1]=true.  best=0.  start 1: pal[1][1].  cuts[1]=0.
end=2 'b': start 0: 'a'!='b' no.  start 1: 'a'!='b' no.  start 2: pal[2][2] -> best = cuts[1]+1 = 1.
  cuts[2]=1.
Output: 1
```

## Complexity

Let $n$ denote the length of the input string `s`.

**Time.** The nested loops evaluate $O(n^2)$ substring pairs:

$$
T(n) = O(n^2)
$$

The outer loop advances `end` from `0` to `n - 1`, and the inner loop tests each `start` in `0..end` in $O(1)$ time by reading `isPalindrome[start + 1][end - 1]` and `minCuts[start - 1]`.

**Space.** The two-dimensional palindrome table dominates the space complexity:

$$
S(n) = O(n^2)
$$

The algorithm allocates an $n \times n$ boolean matrix `isPalindrome` alongside the $n$-element integer array `minCuts`.

## Variants and Follow-Ups

- **Palindrome Partitioning** ([12.5](../ch12-backtracking/palindrome-partitioning.md)): enumerates all valid palindromic partitions, whereas this problem minimizes the cut count.
- **Follow-up question:** Why is `end - start <= 2` used in the palindrome condition? Substrings of length 1, 2, or 3 with matching endpoints require no interior table lookup because their interior contains at most one character, providing the base case for the recurrence `isPalindrome[start][end] = (s[start] == s[end]) && isPalindrome[start + 1][end - 1]`.
