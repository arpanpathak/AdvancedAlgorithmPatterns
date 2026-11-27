# 2.23 Regular Expression Matching

> **Source:** [`src/main/kotlin/string/dynamic_programming/RegularExpressionMatching.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/dynamic_programming/RegularExpressionMatching.kt)
> **Pattern:** (i, j) memo with `*` backtracking · **Core page**

## The Problem

Given an input string `s` and a pattern `p`, determine whether `p` matches the entire string `s` (full-string matching rather than substring matching). The pattern supports two metacharacters:

- `.` matches any single character.
- `*` matches zero or more occurrences of the immediately preceding element.

- Constraints: $1 \le |s| \le 20$ and $1 \le |p| \le 20$. Every `*` in `p` is guaranteed to follow a valid preceding character.

## Examples

```
Example 1
Input:  s = "aa", p = "a"
Output: false
Explanation:
  Pattern "a" matches a single 'a', leaving the second 'a' of "aa" unmatched
  under full-string matching.

Example 2
Input:  s = "aa", p = "a*"
Output: true
Explanation:
  The token "a*" matches zero or more 'a' characters; repeating 'a' twice
  matches the entire string "aa".

Example 3
Input:  s = "aab", p = "c*a*b"
Output: true
Explanation:
  Matching "c*" to zero 'c's, "a*" to "aa", and "b" to 'b' matches the entire
  string "aab".
```

<figure>
<img src="../figures/ch02_regular_expression_matching.svg" alt="Regular Expression Matching diagram"/>
</figure>

## Intuition: Two-Choice Branching on the Kleene Star

Consider matching `s = "aab"` against `p = "c*a*b"` from the fourth example. Scanning from the start, the leading pattern token is the quantified pair `c*`. Because `s[0] = 'a'` does not match `'c'`, `c*` must match zero characters, advancing the pattern index past both `'c'` and `'*'` to `a*b` while leaving the string index at `0`. Next, `a*` faces `'a'`, creating a two-way branch: either skip `a*` (matching zero `'a'` characters) or consume one `'a'` from `s` while keeping the pattern index parked on `a*` so it can consume further `'a'` characters. Consuming both `'a'` characters leaves `"b"` against `"b"`, which matches literally and reaches the end of both strings.

A greedy single-pass matcher that consumes as many matching characters as possible for each quantified token `X*` (where `X` is a literal character or `.`) fails because it cannot foresee later literal requirements in the pattern. On `s = "aaa"` and `p = "a*a"`, greedily consuming all three `'a'` characters with `a*` leaves no character for the trailing literal `'a'`, falsely returning `false` even though matching two `'a'` characters with `a*` and one with `'a'` succeeds. Conversely, exhaustive recursive backtracking explores every zero-versus-consume split, causing exponential blowup on repeated quantifiers: letting $m = |s|$ and $n = |p|$, for $s = \text{"a"}^m$ and $p = \text{"a*"}^k\text{"b"}$ (with $k$ repeated `a*` blocks), the number of ways to distribute $m$ characters across $k$ quantifiers grows as $\binom{m + k}{k}$, reaching $\Omega(2^{\min(m, n)})$ recursive calls.

Memoization collapses this exponential tree into a polynomial directed acyclic graph because the match predicate satisfies optimal substructure over suffix pairs `(i, j)`, where `i` ($0 \le i \le |s|$) is the current index in `s` and `j` ($0 \le j \le |p|$) is the current index in `p`. Let `dfs(i, j)` denote whether the suffix `s[i..]` matches the pattern suffix `p[j..]`. At state `(i, j)`, define the boolean predicate `match = (i < s.length) && (s[i] == p[j] || p[j] == '.')`, which indicates whether the current characters align. The recurrence branches according to whether the pattern character immediately following `p[j]` is `*`:

- If `j + 1 < p.length` and `p[j + 1] == '*'`, the quantified token `X*` offers two transitions: match zero occurrences by skipping both pattern characters via `dfs(i, j + 2)`, or (provided `match` holds) consume one character of `s` while remaining on the same quantified token via `dfs(i + 1, j)`.
- Otherwise, `p[j]` must match `s[i]` directly, advancing both indices via `dfs(i + 1, j + 1)` when `match` is true, and returning `false` otherwise.

In pointer terms, the zero-occurrence branch jumps `j` forward by `2` while holding `i` fixed, the literal branch advances both `i` and `j` by `1`, and the consume branch `dfs(i + 1, j)` advances `i` while keeping `j` stationary so repeated invocations model matching one, two, or arbitrarily many copies of `X` without an explicit inner loop. The table below traces the reachable `(i, j)` states and memoized decisions on `s = "aab"`, `p = "c*a*b"`:

| State `(i, j)` | Remaining `s[i..]` | Active Token `p[j..]` | `match` | Branches Evaluated | Memoized Value |
| :---: | :---: | :---: | :---: | :--- | :---: |
| `(0, 0)` | `"aab"` | `c*` (`c*a*b`) | `false` | skip -> `dfs(0, 2)` | **`true`** |
| `(0, 2)` | `"aab"` | `a*` (`a*b`) | `true` | skip `dfs(0, 4)` (`false`) \|\| consume `dfs(1, 2)` (`true`) | `true` |
| `(0, 4)` | `"aab"` | `b` (`b`) | `false` | literal mismatch | `false` |
| `(1, 2)` | `"ab"` | `a*` (`a*b`) | `true` | skip `dfs(1, 4)` (`false`) \|\| consume `dfs(2, 2)` (`true`) | `true` |
| `(1, 4)` | `"ab"` | `b` (`b`) | `false` | literal mismatch | `false` |
| `(2, 2)` | `"b"` | `a*` (`a*b`) | `false` | skip -> `dfs(2, 4)` | `true` |
| `(2, 4)` | `"b"` | `b` (`b`) | `true` | literal match -> `dfs(3, 5)` | `true` |
| `(3, 5)` | `""` | `""` | n/a | both exhausted | `true` |

<div class="callout keyidea">
<span class="label">Key idea</span>

Keeping <code>j</code> stationary on the consume transition <code>dfs(i + 1, j)</code> encodes arbitrary repetition counts using only $O(1)$ branching per state. Because future matching depends exclusively on the unconsumed suffixes <code>(i, j)</code>, caching at most $(|s| + 1)(|p| + 1)$ boolean states collapses exponential backtracking into $O(|s| \cdot |p|)$ time.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Termination is asymmetric between <code>s</code> and <code>p</code>. When <code>j &gt;= p.length</code> and <code>i &lt; s.length</code>, no pattern remains to match the leftover text, so the call must return <code>false</code>. By contrast, when <code>i &gt;= s.length</code> and <code>j &lt; p.length</code>, the call must <em>not</em> return <code>false</code> immediately: remaining quantified pairs such as <code>a*b*</code> can still match the empty string via <code>dfs(i, j + 2)</code>. Guarding <code>i &lt; s.length</code> inside <code>match</code> prevents out-of-bounds indexing in this empty-suffix regime.

</div>

```kotlin
fun dfs(s: String, p: String, i: Int, j: Int): Boolean {
    val match = (i < s.length) && (s[i] == p[j] || p[j] == '.')
    return when {
        i >= s.length && j >= p.length -> true
        j >= p.length -> false
        j + 1 < p.length && p[j + 1] == '*' ->
            dfs(s, p, i, j + 2) || (match && dfs(s, p, i + 1, j))
        match -> dfs(s, p, i + 1, j + 1)
        else -> false
    }
}
```

**Disjunctive Transition Semantics.** Under `p[j + 1] == '*'`, the entire match succeeds if and only if either the zero-occurrence branch `dfs(i, j + 2)` or the consume-one branch `match && dfs(i + 1, j)` succeeds. This logical disjunction over choices follows the decision-DP structure introduced in [2.0](pattern-primer.md).

**Overlapping Subproblems on `(i, j)`.** Once indices `i` and `j` are fixed, whether `s[i..]` matches `p[j..]` depends exclusively on the remaining suffixes and is independent of how earlier characters were matched. Patterns with adjacent quantifiers such as `a*a*a*` reach identical `(i, j)` pairs along exponentially many consumption splits. Caching each `(i, j)` result collapses the search DAG to at most $(|s| + 1)(|p| + 1)$ distinct states, mirroring the two-index suffix state space of [Interleaving String](interleaving-string.md).

## Approach 1: Unmemoized Backtracking (Exponential)

Exploring all zero-versus-consume splits without memoization evaluates overlapping `(i, j)` suffixes repeatedly. On adversarial inputs such as $s = \text{"aaa...a"}$ and $p = \text{"a\ast a\ast ...b"}$, the recursion tree grows exponentially in $|s| + |p|$.

## Approach 2: Memoized Top-Down Dynamic Programming (Optimal)

```kotlin
class RegularExpressionMatching {
    private val dp = mutableMapOf<String, Boolean>()

    /**
     * @param s input string
     * @param p pattern with . and *
     * @return  true iff s fully matches p
     */
    fun isMatch(s: String, p: String): Boolean {
        return dfs(s, p, 0, 0)
    }

    private fun dfs(s: String, p: String, i: Int, j: Int): Boolean {
        val state = "$i.$j"
        return when {
            dp.contains(state) -> dp[state]!!
            i >= s.length && j >= p.length -> true
            j >= p.length -> false
            else -> {
                val match = (i < s.length) && (s[i] == p[j] || p[j] == '.')

                when {
                    j + 1 < p.length && p[j + 1] == '*'
                        -> dfs(s, p, i, j + 2) || (match && dfs(s, p, i + 1, j))
                    match -> dfs(s, p, i + 1, j + 1)
                    else -> false
                }
            }
        }.also { dp[state] = it }
    }
}
```

```java
import java.util.*;

public class RegularExpressionMatching {
    private Map<String, Boolean> memo = new HashMap<>();

    /**
     * @param s input string
     * @param p pattern with . and *
     * @return  true iff s fully matches p
     */
    public boolean isMatch(String s, String p) {
        return dfs(s, p, 0, 0);
    }

    private boolean dfs(String s, String p, int i, int j) {
        String key = i + "." + j;
        if (memo.containsKey(key)) return memo.get(key);
        if (i >= s.length() && j >= p.length()) return true;
        if (j >= p.length()) return false;

        boolean match = i < s.length() && (s.charAt(i) == p.charAt(j) || p.charAt(j) == '.');

        boolean result;
        if (j + 1 < p.length() && p.charAt(j + 1) == '*') {
            result = dfs(s, p, i, j + 2) || (match && dfs(s, p, i + 1, j));
        } else if (match) {
            result = dfs(s, p, i + 1, j + 1);
        } else {
            result = false;
        }
        memo.put(key, result);
        return result;
    }
}
```

```cpp
#include <string>
#include <unordered_map>

class RegularExpressionMatching {
    std::unordered_map<std::string, bool> memo;

    bool dfs(const std::string& s, const std::string& p, int i, int j) {
        std::string key = std::to_string(i) + "." + std::to_string(j);
        if (memo.count(key)) return memo[key];
        if (i >= (int)s.size() && j >= (int)p.size()) return true;
        if (j >= (int)p.size()) return false;

        bool match = i < (int)s.size() && (s[i] == p[j] || p[j] == '.');

        bool result;
        if (j + 1 < (int)p.size() && p[j + 1] == '*') {
            result = dfs(s, p, i, j + 2) || (match && dfs(s, p, i + 1, j));
        } else if (match) {
            result = dfs(s, p, i + 1, j + 1);
        } else {
            result = false;
        }
        memo[key] = result;
        return result;
    }

public:
    /**
     * @param s input string
     * @param p pattern with . and *
     * @return  true iff s fully matches p
     */
    bool isMatch(std::string s, std::string p) {
        return dfs(s, p, 0, 0);
    }
};
```

```python
def is_match(s: str, p: str) -> bool:
    """
    @param s: input string
    @param p: pattern with . and *
    @return:  true iff s fully matches p
    """
    from functools import lru_cache

    @lru_cache(None)
    def dfs(i: int, j: int) -> bool:
        if i >= len(s) and j >= len(p):
            return True
        if j >= len(p):
            return False

        match = i < len(s) and (s[i] == p[j] or p[j] == ".")

        if j + 1 < len(p) and p[j + 1] == "*":
            return dfs(i, j + 2) or (match and dfs(i + 1, j))
        if match:
            return dfs(i + 1, j + 1)

        return False

    return dfs(0, 0)
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param s input string
    /// @param p pattern with . and *
    /// @return  true iff s fully matches p
    pub fn is_match(s: String, p: String) -> bool {
        let (b, q) = (s.as_bytes(), p.as_bytes());
        let mut memo: HashMap<(usize, usize), bool> = HashMap::new();

        fn dfs(b: &[u8], q: &[u8], i: usize, j: usize,
               memo: &mut HashMap<(usize, usize), bool>) -> bool {
            if let Some(&v) = memo.get(&(i, j)) { return v; }
            if i >= b.len() && j >= q.len() { return true; }
            if j >= q.len() { return false; }

            let matched = i < b.len() && (b[i] == q[j] || q[j] == b'.');

            let result = if j + 1 < q.len() && q[j + 1] == b'*' {
                dfs(b, q, i, j + 2, memo) || (matched && dfs(b, q, i + 1, j, memo))
            } else if matched {
                dfs(b, q, i + 1, j + 1, memo)
            } else {
                false
            };
            memo.insert((i, j), result);
            result
        }

        dfs(b, q, 0, 0, &mut memo)
    }
}
```

## Dry Run

**Input:** `s = "aab"`, `p = "c*a*b"`.

```
dfs(0, 0): p[0..1] = "c*", match('a', 'c') = false
  skip -> dfs(0, 2): p[2..3] = "a*", match('a', 'a') = true
    skip -> dfs(0, 4): p[4] = 'b', match('a', 'b') = false -> false
    consume -> dfs(1, 2): p[2..3] = "a*", match('a', 'a') = true
      skip -> dfs(1, 4): p[4] = 'b', match('a', 'b') = false -> false
      consume -> dfs(2, 2): p[2..3] = "a*", match('b', 'a') = false
        skip -> dfs(2, 4): p[4] = 'b', match('b', 'b') = true
          -> dfs(3, 5): i >= 3 and j >= 5 -> true
        dfs(2, 2) = true
      dfs(1, 2) = true
    dfs(0, 2) = true
  dfs(0, 0) = true

Output: true
```

In this trace, `c*` matches zero characters via `dfs(0, 2)`, `a*` consumes both `'a'` characters via `dfs(1, 2)` and `dfs(2, 2)` before skipping to `dfs(2, 4)`, and the trailing `'b'` aligns with `s[2] = 'b'` to reach the base case `(3, 5)`.

## Complexity

**Time.** There are at most $(m + 1)(n + 1)$ reachable `(i, j)` states, where $m = |s|$ and $n = |p|$, and each state executes $O(1)$ work upon first evaluation:

$$
T(m, n) = O(m \cdot n)
$$

Each suffix pair `(i, j)` is resolved once via at most two constant-time transitions and then retrieved from the cache on every subsequent visit.

**Space.** The memoization table and recursion stack require at most $O(m \cdot n)$ space (or $O(n)$ auxiliary space with a bottom-up rolling-row formulation):

$$
S(m, n) = O(m \cdot n)
$$

The memoization table stores at most $(m + 1)(n + 1)$ boolean outcomes, dominating the $O(m + n)$ recursion stack depth.

## Variants and Follow-Ups

- **Wildcard Matching (`string/dynamic_programming/WildCardMatching.kt`):** Treats `*` as a standalone wildcard matching any arbitrary sequence of characters rather than repeating the preceding element, altering the state transition to `dfs(i, j + 1) || dfs(i + 1, j)`.
- **Interleaving String ([2.22](interleaving-string.md)):** Belongs to the same two-index boolean memoization family over string suffixes.
- **Branch Ordering and Empty-String Termination:** Evaluating the zero-occurrence skip branch `dfs(i, j + 2)` unconditionally is necessary even when `match` is false or `i == s.length`, because a trailing pattern such as `c*` or `a*b*` can still match an empty suffix of `s`. Placing `dfs(i, j + 2)` first also permits short-circuit evaluation whenever zero repetitions suffice.
