# Maximum Number of Non-Overlapping Palindromic Substrings

> **Source:** [`src/main/kotlin/string/MaximumNumberOfNonOverlappingPalindromicSubstring.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/MaximumNumberOfNonOverlappingPalindromicSubstring.kt)
> **Pattern:** greedy center expansion · **Core page**

## The Problem

Given a string `s` and a positive integer `k`, select a set of **non-overlapping** substrings of `s` such that:

1. Every chosen substring has length at least `k`.
2. Every chosen substring is a palindrome.

Return the **maximum** number of substrings that can be selected under these conditions.

- Constraints: $1 \le k \le |s| \le 2000$; `s` consists of lowercase English letters.

## Examples

```
Input:  s = "abaccdbbd", k = 3
Output: 2
Explanation: Choose "aba" (indices [0, 2]) and "dbbd" (indices [5, 8]).
             No third non-overlapping palindrome of length >= 3 exists.
```

```
Input:  s = "adbcda", k = 2
Output: 0
Explanation: No palindrome of length at least 2 exists in "adbcda".
```

<figure>
<img src="../figures/ch09_maximum_non_overlapping_palindromic_substrings.svg" alt="Maximum Number of Non-Overlapping Palindromic Substrings diagram"/>
</figure>

## Intuition: Greedy Center Expansion with Minimal Right Endpoint

Trace `s = "abaccdbbd"` with `k = 3`. Start with `lastEnd = -1`, representing the right boundary of the most recently locked palindrome. At center `i = 0` (`'a'`), odd expansion covers `[0, 0]` (length 1) and stops at the left edge; even expansion `(0, 1)` sees `'a' != 'b'`. At center `i = 1` (`'b'`), odd expansion starts at `[1, 1]`, steps outward to `[0, 2]` (`"aba"`), reaches length `3 >= k`, and stops immediately at `endPos = 2`. Locking `[0, 2]` updates `count = 1` and `lastEnd = 2`. At centers `i = 2, 3, 4, 5`, any palindrome of length at least 3 either fails to match or crosses `lastEnd = 2` (for instance, `"cc"` at `[3, 4]` has length 2, and expanding to `[2, 5]` hits `l = 2 <= lastEnd`). At center `i = 6` (`'b'`), even expansion `(6, 7)` matches `"bb"` and steps outward to `[5, 8]` (`"dbbd"`), reaching length `4 >= 3` with `l = 5 > lastEnd`. Locking `[5, 8]` gives `count = 2` and `lastEnd = 8`.

### Why the Baseline Fails

Let $n = |s|$ be the string length and $k$ be the minimum palindrome length. Computing the full $n \times n$ palindrome table `isPal[l][r]` and running interval dynamic programming `dp[r]` over all starting indices `l` takes $O(n^2)$ time and $O(n^2)$ space. Even with rolling arrays or palindrome enumeration, collecting all valid intervals and sorting them by right endpoint wastes memory when only the shortest valid palindrome around each center matters.

### The Structural Invariant

Two observations collapse both the search space and the memory footprint to $O(1)$ auxiliary space:

1. **Length reduction:** Any palindrome $P$ of length $L \ge k + 2$ contains a strictly shorter concentric palindrome $P'$ of length $L - 2 \ge k$ obtained by stripping the outermost characters of $P$. Because $P'$ ends strictly earlier than $P$, replacing $P$ with $P'$ leaves strictly more suffix available for subsequent substrings without reducing the total count. Therefore, an optimal solution exists using only palindromes of length $k$ or $k + 1$.
2. **Earliest-finish greedy choice:** Let `lastEnd` denote the right index of the last selected palindrome (initialized to `-1`). Scanning centers $i = 0, 1, \dots, n - 1$ from left to right and expanding both odd `(i, i)` and even `(i, i + 1)` centers while $l > \text{lastEnd}$ finds the shortest valid palindrome of length $\ge k$ centered at $i$. For any fixed center $i$, its earliest valid ending index `endPos` equals `min(oddEnd, evenEnd)` among valid expansions. Because a palindrome of length $k$ or $k + 1$ centered at $i$ has right endpoint at most $i + \lfloor (k + 1)/2 \rfloor$, which is monotone non-decreasing in $i$, locking the first valid palindrome encountered at center $i$ is equivalent to the classical earliest-finish-time interval scheduling rule.

<div class="callout keyidea">
<span class="label">Key idea</span>

Expanding outward from each center stops the moment `r - l + 1 >= k`. Every longer palindrome sharing the same center strictly contains this minimal one and ends further right, so taking the minimal valid length never forfeits an optimal solution and limits every expansion to at most $\lceil (k + 1)/2 \rceil$ character comparisons.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

The loop guard must enforce `l > lastEnd` strictly, rather than `l >= lastEnd`. Index `lastEnd` belongs to the previously selected palindrome, so including it would create a single-character overlap. Once `l <= lastEnd`, further outward expansion only decreases `l`, making immediate termination sound.

</div>

### Intermediate State Progression (`s = "abaccdbbd"`, `k = 3`)

| Center `i` | `s[i]` | `lastEnd` before | `oddEnd` | `evenEnd` | `endPos` | `count` | `lastEnd` after |
|------------|--------|------------------|----------|-----------|----------|---------|-----------------|
| 0 | `'a'` | `-1` | `-1` | `-1` | `-1` | `0` | `-1` |
| 1 | `'b'` | `-1` | `2` (`"aba"`) | `-1` | `2` | `1` | `2` |
| 2 | `'a'` | `2` | `-1` | `-1` | `-1` | `1` | `2` |
| 3 | `'c'` | `2` | `-1` | `-1` | `-1` | `1` | `2` |
| 4 | `'c'` | `2` | `-1` | `-1` | `-1` | `1` | `2` |
| 5 | `'d'` | `2` | `-1` | `-1` | `-1` | `1` | `2` |
| 6 | `'b'` | `2` | `-1` | `8` (`"dbbd"`) | `8` | `2` | `8` |
| 7 | `'b'` | `8` | `-1` | `-1` | `-1` | `2` | `8` |
| 8 | `'d'` | `8` | `-1` | `-1` | `-1` | `2` | `8` |

## Approach 1: Dynamic Programming over Palindrome Table ($O(n^2)$ Time, $O(n^2)$ Space)

Precompute a boolean table `isPal[l][r]` in $O(n^2)$ time and space. Then let `dp[r + 1]` store the maximum number of non-overlapping palindromes of length at least `k` within `s[0..r]`. At each `r`, initialize `dp[r + 1] = dp[r]` and check only lengths $k$ and $k + 1$ ending at `r`: if `isPal[r - len + 1][r]` holds, update `dp[r + 1] = max(dp[r + 1], dp[r - len + 1] + 1)`. This runs in $O(n^2)$ time and $O(n^2)$ space due to the table.

## Approach 2: Greedy Center Expansion (Optimal)

```kotlin
class MaximumNumberOfNonOverlappingPalindromicSubstring {
    fun maxPalindromes(s: String, k: Int): Int {
        var count = 0
        val n = s.length
        var lastEnd = -1

        for (i in 0 until n) {
            // 1. Odd-length expansion: 'i' is the single character center
            val oddEnd = expandFromCenter(s, i, i, k, lastEnd)

            // 2. Even-length expansion: center is the gap between 'i' and 'i + 1'
            val evenEnd = expandFromCenter(s, i, i + 1, k, lastEnd)

            // Find the earliest valid ending position from this center
            val endPos = when {
                oddEnd != -1 && evenEnd != -1 -> minOf(oddEnd, evenEnd)
                oddEnd != -1 -> oddEnd
                else -> evenEnd
            }

            // If a valid palindrome was found, lock it in and update our boundary
            if (endPos != -1) {
                count++
                lastEnd = endPos
            }
        }
        return count
    }

    // Expands outward. Returns the earliest ending index 'r' where length >= k
    // AND the left index 'l' has completely cleared 'lastEnd'.
    private fun expandFromCenter(s: String, left: Int, right: Int, k: Int, lastEnd: Int): Int {
        var l = left
        var r = right
        val n = s.length

        // If the left boundary hits or goes behind lastEnd, expanding further
        // outward will only make 'l' even smaller, so we stop immediately.
        while (l >= 0 && l > lastEnd && r < n && s[l] == s[r] ) {
            val length = r - l + 1
            if (length >= k) {
                return r // Take the minimal valid length to minimize the ending boundary
            }
            l--
            r++
        }
        return -1
    }
}
```

```java
public class MaximumNumberOfNonOverlappingPalindromicSubstring {
    public int maxPalindromes(String s, int k) {
        int count = 0;
        int n = s.length();
        int lastEnd = -1;

        for (int i = 0; i < n; i++) {
            int oddEnd = expandFromCenter(s, i, i, k, lastEnd);
            int evenEnd = expandFromCenter(s, i, i + 1, k, lastEnd);

            int endPos;
            if (oddEnd != -1 && evenEnd != -1) {
                endPos = Math.min(oddEnd, evenEnd);
            } else if (oddEnd != -1) {
                endPos = oddEnd;
            } else {
                endPos = evenEnd;
            }

            if (endPos != -1) {
                count++;
                lastEnd = endPos;
            }
        }

        return count;
    }

    private int expandFromCenter(String s, int left, int right, int k, int lastEnd) {
        int l = left;
        int r = right;
        int n = s.length();

        while (l >= 0 && l > lastEnd && r < n && s.charAt(l) == s.charAt(r)) {
            if (r - l + 1 >= k) {
                return r;
            }
            l--;
            r++;
        }

        return -1;
    }
}
```

```cpp
#include <algorithm>
#include <string>

class MaximumNumberOfNonOverlappingPalindromicSubstring {
public:
    int maxPalindromes(const std::string& s, int k) {
        int count = 0;
        int n = static_cast<int>(s.size());
        int lastEnd = -1;

        for (int i = 0; i < n; i++) {
            int oddEnd = expandFromCenter(s, i, i, k, lastEnd);
            int evenEnd = expandFromCenter(s, i, i + 1, k, lastEnd);

            int endPos = -1;
            if (oddEnd != -1 && evenEnd != -1) {
                endPos = std::min(oddEnd, evenEnd);
            } else if (oddEnd != -1) {
                endPos = oddEnd;
            } else {
                endPos = evenEnd;
            }

            if (endPos != -1) {
                count++;
                lastEnd = endPos;
            }
        }

        return count;
    }

private:
    int expandFromCenter(const std::string& s, int left, int right, int k, int lastEnd) {
        int l = left;
        int r = right;
        int n = static_cast<int>(s.size());

        while (l >= 0 && l > lastEnd && r < n && s[l] == s[r]) {
            if (r - l + 1 >= k) {
                return r;
            }
            l--;
            r++;
        }

        return -1;
    }
};
```

```python
class MaximumNumberOfNonOverlappingPalindromicSubstring:
    def max_palindromes(self, s: str, k: int) -> int:
        count = 0
        n = len(s)
        last_end = -1

        for i in range(n):
            odd_end = self._expand_from_center(s, i, i, k, last_end)
            even_end = self._expand_from_center(s, i, i + 1, k, last_end)

            if odd_end != -1 and even_end != -1:
                end_pos = min(odd_end, even_end)
            elif odd_end != -1:
                end_pos = odd_end
            else:
                end_pos = even_end

            if end_pos != -1:
                count += 1
                last_end = end_pos

        return count

    def _expand_from_center(
        self, s: str, left: int, right: int, k: int, last_end: int
    ) -> int:
        l, r = left, right
        n = len(s)

        while l >= 0 and l > last_end and r < n and s[l] == s[r]:
            if r - l + 1 >= k:
                return r
            l -= 1
            r += 1

        return -1
```

```rust
impl Solution {
    pub fn max_palindromes(s: String, k: i32) -> i32 {
        let bytes = s.as_bytes();
        let n = bytes.len();
        let k = k as usize;
        let mut count = 0;
        let mut min_left: usize = 0;

        for i in 0..n {
            let odd_end = Self::expand_from_center(bytes, i, i, k, min_left);
            let even_end = Self::expand_from_center(bytes, i, i + 1, k, min_left);

            let end_pos = match (odd_end, even_end) {
                (Some(a), Some(b)) => Some(a.min(b)),
                (Some(a), None) => Some(a),
                (None, Some(b)) => Some(b),
                (None, None) => None,
            };

            if let Some(end) = end_pos {
                count += 1;
                min_left = end + 1;
            }
        }

        count
    }

    fn expand_from_center(
        bytes: &[u8],
        mut l: usize,
        mut r: usize,
        k: usize,
        min_left: usize,
    ) -> Option<usize> {
        let n = bytes.len();

        while l >= min_left && r < n && bytes[l] == bytes[r] {
            if r - l + 1 >= k {
                return Some(r);
            }
            if l == 0 {
                break;
            }
            l -= 1;
            r += 1;
        }

        None
    }
}
```

## Dry Run

**Input:** `s = "abaccdbbd"`, `k = 3`.

```
i=0 ('a'): odd (0,0)->len 1, stop; even (0,1) 'a'!='b'          -> endPos=-1
i=1 ('b'): odd (1,1)->(0,2) "aba" len 3 >= 3 -> oddEnd=2        -> count=1, lastEnd=2
i=2 ('a'): l=2 <= lastEnd=2 -> skip
i=3 ('c'): odd (3,3) l->2<=2; even (3,4) "cc" len 2, l->2<=2    -> endPos=-1
i=4 ('c'): odd (4,4)->(3,5) 'c'!='d'; even (4,5) 'c'!='d'       -> endPos=-1
i=5 ('d'): odd (5,5)->(4,6) 'c'!='b'; even (5,6) 'd'!='b'       -> endPos=-1
i=6 ('b'): odd (6,6)->(5,7) 'd'!='b'; even (6,7)->(5,8) "dbbd"  -> count=2, lastEnd=8
i=7 ('b'): l=7 <= lastEnd=8 -> skip
i=8 ('d'): l=8 <= lastEnd=8 -> skip

Output: 2
```

Notice that at `i = 6`, the even expansion immediately returns `r = 8` on reaching length `4 >= 3` without attempting further expansion.

## Complexity

Let $n = |s|$ be the length of the input string and $k$ be the minimum allowed palindrome length.

**Time.** Each of the $n$ centers launches one odd and one even expansion, and each expansion halts once the window length reaches $k$ or $k + 1$, performing at most $\lceil (k + 1) / 2 \rceil$ character comparisons:

$$
T(n, k) = O(n \cdot k)
$$

Because $k \le n$, the worst-case bound is $O(n^2)$, and for small fixed $k$ the runtime scales linearly with $n$.

**Space.** All state consists of scalar loop indices and counters:

$$
S(n, k) = O(1)
$$

## Variants and Follow-Ups

- **Longest Palindromic Substring** ([longest-palindromic-substring.md](longest-palindromic-substring.md)): uses the same odd and even center-expansion template, maximizing length instead of stopping early at `k`.
- **Linear-time solution with Manacher's algorithm:** Precomputing palindrome radii $R[i]$ in $O(n)$ time reduces the length-$k$ / $(k + 1)$ check at every center to $O(1)$, improving overall runtime from $O(nk)$ to $O(n)$ at the cost of $O(n)$ space.
- **Weighted non-overlapping palindromes:** When each palindrome carries a length-dependent reward rather than unit weight, greedy selection no longer suffices and interval dynamic programming is required.
