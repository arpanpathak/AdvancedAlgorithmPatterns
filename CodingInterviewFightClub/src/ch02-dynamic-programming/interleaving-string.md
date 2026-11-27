# 2.22 Interleaving String

> **Source:** [`src/main/kotlin/string/dynamic_programming/InterleavingString.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/dynamic_programming/InterleavingString.kt)
> **Pattern:** $(i, j)$ prefix-matching dynamic programming · **Core page**

## The Problem

Given three strings `s1`, `s2`, and `s3`, determine whether `s3` can be formed by **interleaving** `s1` and `s2` such that the relative character order of both `s1` and `s2` is preserved.

- Constraints: lengths of `s1` and `s2` are at most $100$; length of `s3` is at most $200$.

## Examples

```
Example 1
Input:  s1 = "aabcc", s2 = "dbbca", s3 = "aadbbcbcac"
Output: true
Explanation:
  Splitting s1 into "aa" + "bc" + "c" and s2 into "dbbc" + "a" allows the
  interleaving "aa" (s1) + "dbbc" (s2) + "bc" (s1) + "a" (s2) + "c" (s1)
  = "aadbbcbcac", preserving the relative order of both strings.

Example 2
Input:  s1 = "aabcc", s2 = "dbbca", s3 = "aadbbbaccc"
Output: false
Explanation:
  Matching the prefix "aadbbb" consumes "aab" from s1 and "dbb" from s2,
  leaving suffixes "cc" and "ca". The next required character in s3 is 'a',
  which matches neither remaining prefix, so no valid interleaving exists.
```

<figure>
<img src="../figures/ch02_interleaving_string.svg" alt="Interleaving String diagram"/>
</figure>

## Intuition: Two-Source Merge State

Consider the first example `s1 = "aabcc"`, `s2 = "dbbca"`, and `s3 = "aadbbcbcac"`. Building `s3` left to right acts like merging two queues without reordering either one: the prefix `"aa"` is drawn from `s1`, followed by `"dbbc"` from `s2`, and the remaining `"bcac"` alternates between `s1` and `s2`. When both queues offer the same next character, however, a greedy tie-breaking rule that always consumes from `s1` first can fail. On `s1 = "ab"`, `s2 = "ac"`, and `s3 = "acab"`, both `s1[0]` and `s2[0]` match `'a'` at target index `k = 0`. Consuming `s1[0]` leaves `"b"` and `"ac"` to form `"cab"`, which immediately fails at `'c'`, whereas consuming `s2[0]` followed by `s2[1]` (`'c'`) and then `s1` (`"ab"`) succeeds. Conversely, an exhaustive recursive search that branches on every tie without caching explores up to $O(2^{m + n})$ paths in the worst case, where $m = |s_1|$ and $n = |s_2|$ denote the lengths of `s1` and `s2` (for instance, when all three strings consist of repeated identical characters).

Let $i \in [0, m]$ denote the number of characters already consumed from `s1` (equivalently, the next unread index in `s1`), let $j \in [0, n]$ denote the number of characters already consumed from `s2` (the next unread index in `s2`), and let $k = i + j$ denote the index of the next character to match in `s3`. At state `(i, j)`, the target character `s3[i + j]` must match either `s1[i]` or `s2[j]`:

```
dfs(i, j):   i+j == len(s3) -> true (all consumed)
             match s1[i] == s3[i+j] -> try dfs(i+1, j)
             match s2[j] == s3[i+j] -> try dfs(i, j+1)
             memoize on (i, j)
```

<div class="callout keyidea">
<span class="label">Key idea</span>

The target index $k = i + j$ is functionally determined by the counts of characters already consumed from <code>s1</code> and <code>s2</code>. Therefore, the boolean reachability state <code>(i, j)</code> is minimal and sufficient, collapsing the exponential decision tree into at most $(m + 1)(n + 1)$ grid states where every valid interleaving corresponds to a monotone down-and-right path from <code>(0, 0)</code> to <code>(m, n)</code>.

</div>

**Why `(i, j)` suffices without a third index.** The position in `s3` is fully determined by the relation `k = i + j`. Two indices into the source strings completely specify the subproblem, placing this problem in the two-sequence dynamic programming family alongside [Section 2.2](minimum-edit-distance.md) and [Section 2.19](longest-increasing-subsequence.md).

**Length precondition.** If $|s_1| + |s_2| \neq |s_3|$, no valid interleaving exists. Checking this invariant upfront avoids unnecessary recursion.

**Overlapping subproblems.** Distinct merge sequences can arrive at the same `(i, j)` pair (for example, consuming a character from `s1` followed by `s2`, versus `s2` followed by `s1`, when both match the same prefix of `s3`). As discussed in [Section 2.0](pattern-primer.md), caching each state in `memo[i to j]` collapses the exponential recursion tree into $O(m \cdot n)$ distinct subproblems.

<div class="callout warn">
<span class="label">Boundary Condition</span>

Failing to verify <code>s1.length + s2.length == s3.length</code> upfront allows out-of-bounds reads on <code>s3[i + j]</code> or false positives when <code>s3</code> has trailing unmatched characters. Both <code>s1</code> and <code>s2</code> may also be empty: when both are empty and <code>s3</code> is empty, <code>(0, 0)</code> satisfies the base case immediately and returns <code>true</code>. Inside each recursive step, bounds guards <code>i &lt; s1.length</code> and <code>j &lt; s2.length</code> must precede character comparisons.

</div>

### Reachability Grid Progression

For `s1 = "ab"`, `s2 = "ac"`, and `s3 = "acab"`, each cell `(i, j)` records whether the prefix `s3[0 .. i + j)` can be formed by interleaving `s1[0..i)` and `s2[0..j)`:

| `i` (`s1` prefix) | `j = 0` (`""`) | `j = 1` (`"a"`) | `j = 2` (`"ac"`) | Transition Note |
|---|---|---|---|---|
| `0` (`""`) | **T** (`""`) | **T** (`"a"` via `s2[0]`) | **T** (`"ac"` via `s2[1]`) | Top row consumes only `s2` |
| `1` (`"a"`) | **T** (`"a"` via `s1[0]`) | **F** (`s3[1]='c'`) | **T** (`"aca"` via `s1[0]`) | `(1,0)` dead-ends; `(0,2) -> (1,2)` succeeds |
| `2` (`"ab"`) | **F** (`s3[1]='c'`) | **F** | **T** (`"acab"` via `s1[1]`) | `(1,2) -> (2,2)` completes valid interleaving |

The path `(0, 0) -> (0, 1) -> (0, 2) -> (1, 2) -> (2, 2)` confirms that `"acab"` is a valid interleaving, while the dead-end at `(1, 0)` illustrates why memoized exploration over both branches is necessary.

## Approach 1: Exhaustive Search (Exponential)

Enumerating every possible interleaving order produces the correct answer, but the branching factor yields exponential worst-case time complexity.

## Approach 2: Memoized `(i, j)` Matching (Optimal)

```kotlin
class InterleavingString {
    /**
     * @param s1 first source string
     * @param s2 second source string
     * @param s3 target interleaved string
     * @return   true iff s3 interleaves s1 and s2
     */
    fun isInterleave(s1: String, s2: String, s3: String): Boolean {
        if (s1.length + s2.length != s3.length) return false

        val memo = mutableMapOf<Pair<Int, Int>, Boolean>()

        fun dfs(i: Int, j: Int): Boolean {
            if (i == s1.length && j == s2.length) return true
            if (memo.containsKey(i to j)) return memo[i to j]!!

            val k = i + j
            var result = false

            if (i < s1.length && s1[i] == s3[k] && dfs(i + 1, j)) {
                result = true
            }
            if (j < s2.length && s2[j] == s3[k] && dfs(i, j + 1)) {
                result = true
            }

            memo[i to j] = result
            return result
        }

        return dfs(0, 0)
    }
}
```

```java
import java.util.*;

public class InterleavingString {
    /**
     * @param s1 first source string
     * @param s2 second source string
     * @param s3 target interleaved string
     * @return   true iff s3 interleaves s1 and s2
     */
    public boolean isInterleave(String s1, String s2, String s3) {
        if (s1.length() + s2.length() != s3.length()) return false;

        Map<Integer, Boolean> memo = new HashMap<>();       // key: i * (n+1) + j
        return dfs(s1, s2, s3, 0, 0, memo);
    }

    private boolean dfs(String s1, String s2, String s3, int i, int j, Map<Integer, Boolean> memo) {
        if (i == s1.length() && j == s2.length()) return true;

        int key = i * (s2.length() + 1) + j;
        if (memo.containsKey(key)) return memo.get(key);

        int k = i + j;
        boolean ok = (i < s1.length() && s1.charAt(i) == s3.charAt(k) && dfs(s1, s2, s3, i + 1, j, memo))
                  || (j < s2.length() && s2.charAt(j) == s3.charAt(k) && dfs(s1, s2, s3, i, j + 1, memo));
        memo.put(key, ok);
        return ok;
    }
}
```

```cpp
#include <functional>
#include <string>
#include <vector>

class InterleavingString {
public:
    /**
     * @param s1 first source string
     * @param s2 second source string
     * @param s3 target interleaved string
     * @return   true iff s3 interleaves s1 and s2
     */
    bool isInterleave(std::string s1, std::string s2, std::string s3) {
        int m = s1.size(), n = s2.size();
        if (m + n != (int)s3.size()) return false;

        std::vector<std::vector<int>> memo(m + 1, std::vector<int>(n + 1, -1));

        std::function<bool(int, int)> dfs = [&](int i, int j) -> bool {
            if (i == m && j == n) return true;
            if (memo[i][j] != -1) return memo[i][j];

            int k = i + j;
            bool ok = (i < m && s1[i] == s3[k] && dfs(i + 1, j))
                   || (j < n && s2[j] == s3[k] && dfs(i, j + 1));
            return memo[i][j] = ok;
        };

        return dfs(0, 0);
    }
};
```

```python
def is_interleave(s1: str, s2: str, s3: str) -> bool:
    """
    @param s1: first source string
    @param s2: second source string
    @param s3: target interleaved string
    @return:   true iff s3 interleaves s1 and s2
    """
    if len(s1) + len(s2) != len(s3):
        return False

    from functools import lru_cache

    @lru_cache(None)
    def dfs(i: int, j: int) -> bool:
        if i == len(s1) and j == len(s2):
            return True
        k = i + j
        return (i < len(s1) and s1[i] == s3[k] and dfs(i + 1, j)) or \
               (j < len(s2) and s2[j] == s3[k] and dfs(i, j + 1))

    return dfs(0, 0)
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param s1 first source string
    /// @param s2 second source string
    /// @param s3 target interleaved string
    /// @return   true iff s3 interleaves s1 and s2
    pub fn is_interleave(s1: String, s2: String, s3: String) -> bool {
        if s1.len() + s2.len() != s3.len() {
            return false;
        }

        let (b1, b2, b3) = (s1.as_bytes(), s2.as_bytes(), s3.as_bytes());
        let mut memo = HashMap::new();

        fn dfs(
            b1: &[u8],
            b2: &[u8],
            b3: &[u8],
            i: usize,
            j: usize,
            memo: &mut HashMap<(usize, usize), bool>,
        ) -> bool {
            if i == b1.len() && j == b2.len() {
                return true;
            }
            if let Some(&cached) = memo.get(&(i, j)) {
                return cached;
            }

            let k = i + j;
            let ok = (i < b1.len() && b1[i] == b3[k] && dfs(b1, b2, b3, i + 1, j, memo))
                || (j < b2.len() && b2[j] == b3[k] && dfs(b1, b2, b3, i, j + 1, memo));
            memo.insert((i, j), ok);
            ok
        }

        dfs(b1, b2, b3, 0, 0, &mut memo)
    }
}
```

## Dry Run

**Input:** `s1 = "aabcc"`, `s2 = "dbbca"`, `s3 = "aadbbcbcac"` (expected: `true`).

```
dfs(0,0): k=0.  s1[0]='a' == s3[0]='a' -> dfs(1,0)
dfs(1,0): k=1.  s1[1]='a' == s3[1]='a' -> dfs(2,0)
dfs(2,0): k=2.  s1[2]='b' vs s3[2]='d' no.  s2[0]='d' == 'd' -> dfs(2,1)
dfs(2,1): k=3.  s2[1]='b' == s3[3]='b' -> dfs(2,2)
dfs(2,2): k=4.  s2[2]='b' == s3[4]='b' -> dfs(2,3)
dfs(2,3): k=5.  s1[2]='b' == s3[5]='c'? no.  s2[3]='c' == 'c' -> dfs(2,4)
dfs(2,4): k=6.  s1[2]='b' == s3[6]='b' -> dfs(3,4)
dfs(3,4): k=7.  s1[3]='c' == s3[7]='c' -> dfs(4,4)
dfs(4,4): k=8.  s1[4]='c' == s3[8]='a'? no.  s2[4]='a' == 'a' -> dfs(4,5)
dfs(4,5): k=9.  s1[4]='c' == s3[9]='c' -> dfs(5,5) -> true

s3 = "aadbbbaccc": the second 'b' at index 4 cannot be matched once s2 is exhausted at index 3
                   and the next character in s1 is 'c' -> dfs paths fail at (2,3) -> false
```

The merge decisions trace out `a a` from `s1`, then `d b b c` from `s2`, and finally `b c a c` alternating between both sources. Whenever two distinct merge paths reach the same `(i, j)` pair, the memoization cache returns the stored result immediately, pruning redundant subtrees.

## Complexity

Let $m = |s_1|$ and $n = |s_2|$ denote the lengths of the two source strings.

**Time.** Each state `(i, j)` is evaluated at most once with $O(1)$ work per state:

$$
T(m, n) = O(m \cdot n)
$$

At most $(m + 1)(n + 1)$ prefix pairs `(i, j)` are visited, and each pair checks at most two character transitions before caching its boolean outcome in `memo`.

**Space.** The memoization table and recursion stack require at most:

$$
S(m, n) = O(m \cdot n)
$$

The memoization table stores up to $(m + 1)(n + 1)$ cached booleans while the recursion stack reaches depth at most $m + n$.

## Variants and Follow-Ups

- **Minimum Edit Distance** ([Section 2.2](minimum-edit-distance.md)): A related two-sequence dynamic programming formulation with explicit insertion, deletion, and substitution costs.
- **Word Break** ([Section 13.2](../ch13-tries/word-break.md)): A single-sequence prefix-matching dynamic programming formulation.
- **Interview follow-up:** "Why is `k = i + j` derived rather than stored as a third state dimension?" Because every step consumes one character from either `s1` or `s2`, the total number of consumed characters is always `i + j`. The index in `s3` is therefore functionally determined by `(i, j)`, making a third state dimension redundant.
