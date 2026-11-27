# 14.6 Russian Doll Envelopes

> **Source:** [`src/main/kotlin/sorting/RussianDollEnvelope.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sorting/RussianDollEnvelope.kt)
> **Pattern:** sort + LIS · **Core page**

## The Problem

Given a list of `n` envelopes represented as `[w, h]` (width and height) pairs, one envelope fits inside another if and only if **both** its width and its height are strictly smaller than those of the outer envelope ($w_1 < w_2$ and $h_1 < h_2$). Envelopes cannot be rotated, and any single envelope forms a valid nesting chain of length `1`. Return the maximum number of envelopes that can be nested sequentially.

- Constraints: $1 \le n \le 10^5$; dimensions fit in 32-bit signed integers (`Int`).

## Examples

```
Input:  envelopes = [[5, 4], [6, 4], [6, 7], [2, 3]]
Output: 3
Explanation: The longest valid nesting chain has length 3: [2, 3] fits inside [5, 4]
             (2 < 5 and 3 < 4), which fits inside [6, 7] (5 < 6 and 4 < 7).
             The remaining envelope [6, 4] cannot be inserted because its height 4 is not
             strictly greater than [5, 4]'s height 4, and its width 6 is not strictly
             smaller than [6, 7]'s width 6.
```

```
Input:  envelopes = [[1, 1], [1, 1], [1, 1]]
Output: 1
Explanation: Strict inequality is required in both width and height (w1 < w2 and h1 < h2).
             Because all three envelopes have identical dimensions [1, 1], none can fit
             inside another, so the maximum nesting depth is 1.
```

<figure>
<img src="../figures/ch14_russian_doll_envelopes.svg" alt="Russian Doll Envelopes diagram"/>
</figure>

## Intuition: Reducing 2-D Nesting to 1-D Longest Increasing Subsequence

Consider `envelopes = [[5, 4], [6, 4], [6, 7], [2, 3]]`. Lining them up from narrowest to widest gives `[2, 3]`, `[5, 4]`, and the two width-`6` envelopes `[6, 4]` and `[6, 7]`. If `[6, 4]` appeared before `[6, 7]`, scanning heights alone (`3, 4, 4, 7`) would allow a height-only algorithm to pick `[6, 4]` and `[6, 7]` together even though equal widths (`6 == 6`) cannot nest. Placing `[6, 7]` *before* `[6, 4]` flips their heights to `7, 4` (decreasing), making it impossible for any strictly increasing sequence of heights to pick more than one width-`6` envelope.

Formally, let $n$ be the number of envelopes, with each envelope $i$ represented as $(w_i, h_i)$. Envelope nesting defines a strict partial order $\prec$ on ordered pairs: $(w_1, h_1) \prec (w_2, h_2)$ if and only if $w_1 < w_2$ and $h_1 < h_2$. Evaluating all pairwise transitions via two-dimensional dynamic programming (`dp[i] = 1 + max dp[j]` over all $j < i$ with $w_j < w_i$ and $h_j < h_i$) requires $O(n^2)$ time, which times out at $n = 10^5$.

Two structural invariants reduce the problem from $O(n^2)$ in two dimensions to $O(n \log n)$ in one dimension:
1. **Primary sort + inverted tie-breaker:** Sort envelopes by **width ascending**, and break equal-width ties by **height descending**. Ascending width guarantees that any valid nesting chain moves strictly left to right. Descending height on equal widths ensures that two envelopes with identical width appear in non-increasing height order, making it impossible for both to be selected by a *strictly increasing* height subsequence.
2. **Patience-sorting tails invariant:** Maintain an ordered array (or balanced tree) `tails`, where `tails[k]` stores the **minimum possible ending height** of any strictly increasing subsequence of length $k + 1$. For each incoming height `h`, binary search (or `TreeSet.ceiling`) locates the smallest existing tail $\ge h$: replacing that tail with `h` lowers the ending height of that chain length so more future envelopes can fit over it, whereas appending `h` when no tail is $\ge h$ extends the maximum nesting depth by $1$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Sorting by `(width asc, height desc)` encodes the strict-width constraint directly into the sequence order, reducing 2-D strict nesting to 1-D strictly increasing subsequence (LIS) over heights. Binary search over the monotonic `tails` array then computes the LIS length in $O(n \log n)$ time.

</div>

<figure>
<img src="../figures/ch14_russian_doll_envelopes_trace.svg" alt="Russian Doll Envelopes Tie-Breaker Invariant and Patience Sorting"/>
</figure>

For `envelopes = [[5, 4], [6, 4], [6, 7], [2, 3]]`, sorting by `(width asc, height desc)` yields `[[2, 3], [5, 4], [6, 7], [6, 4]]` (heights `[3, 4, 7, 4]`):

| Step | Envelope `[w, h]` | Height `h` | Ceiling Tail `>= h` | Action | `tails` After Step |
|------|-------------------|------------|---------------------|--------|--------------------|
| `1` | `[2, 3]` | `3` | none | Append `3` | `[3]` |
| `2` | `[5, 4]` | `4` | none | Append `4` | `[3, 4]` |
| `3` | `[6, 7]` | `7` | none | Append `7` | `[3, 4, 7]` |
| `4` | `[6, 4]` | `4` | `4` | Replace `4` with `4` | `[3, 4, 7]` (length `3`) |

<div class="callout warn">
<span class="label">Tie-breaker and binary-search traps</span>

Sorting equal widths by height *ascending* places `[6, 4]` before `[6, 7]`, allowing the height LIS to illegally nest two envelopes of width `6`. Equally important, patience sorting must search for the first tail **greater than or equal to** `h` (`lower_bound` / `bisect_left` / `ceiling`), not strictly greater (`upper_bound`), because equal heights cannot nest strictly.

</div>

## Approach 1: Sort with Quadratic Dynamic Programming LIS ($O(n^2)$)

Sorting the envelopes and evaluating `dp[i] = 1 + max(dp[j] for j < i with h[j] < h[i])` is correct, but its $O(n^2)$ running time is prohibitive when $n = 10^5$.

## Approach 2: Sort with Patience-Sorting LIS (Repository Version, Optimal)

```kotlin
import java.util.*

class RussianDollEnvelope {
    /**
     * @param envelopes [width, height] pairs
     * @return         max number of nestable envelopes
     */
    fun maxEnvelopes(envelopes: Array<IntArray>): Int {
        // Sort by width ascending, height descending on ties
        envelopes.sortWith { a, b ->
            when {
                a[0] != b[0] -> a[0] - b[0]    // width ascending
                else -> b[1] - a[1]            // height descending (prevents equal-width nesting)
            }
        }

        // TreeSet keeps the "tails" of increasing height subsequences; size = LIS length
        val treeSet = TreeSet<Int>()

        for ((_, height) in envelopes) {
            // Find the smallest element >= height, replace it (patience sorting)
            val ceilingHeight = treeSet.ceiling(height)
            if (ceilingHeight != null) {
                treeSet.remove(ceilingHeight)
            }
            treeSet.add(height)
        }
        return treeSet.size
    }
}
```

```java
import java.util.*;

public class RussianDollEnvelopes {
    /**
     * @param envelopes [width, height] pairs
     * @return         max number of nestable envelopes
     */
    public int maxEnvelopes(int[][] envelopes) {
        Arrays.sort(envelopes, (a, b) -> a[0] != b[0]
                ? a[0] - b[0]                 // width ascending
                : b[1] - a[1]);               // height descending (prevents equal-width nesting)

        TreeSet<Integer> tails = new TreeSet<>();

        for (int[] e : envelopes) {
            Integer ceil = tails.ceiling(e[1]);      // patience sorting: replace smallest tail >= h
            if (ceil != null) tails.remove(ceil);
            tails.add(e[1]);
        }

        return tails.size();
    }
}
```

```cpp
#include <algorithm>
#include <set>
#include <vector>

class RussianDollEnvelopes {
public:
    /**
     * @param envelopes [width, height] pairs
     * @return         max number of nestable envelopes
     */
    int maxEnvelopes(std::vector<std::vector<int>>& envelopes) {
        std::sort(envelopes.begin(), envelopes.end(),
                  [](const auto& a, const auto& b) {
                      return a[0] != b[0] ? a[0] < b[0]      // width ascending
                                          : a[1] > b[1];     // height descending
                  });

        std::vector<int> tails;                              // patience-sorting tails

        for (auto& e : envelopes) {
            auto it = std::lower_bound(tails.begin(), tails.end(), e[1]);
            if (it == tails.end()) tails.push_back(e[1]);    // extends the longest sequence
            else *it = e[1];                                 // replaces a tail
        }

        return tails.size();
    }
};
```

```python
import bisect

def max_envelopes(envelopes: list[list[int]]) -> int:
    """
    @param envelopes: [width, height] pairs
    @return:          max number of nestable envelopes
    """
    envelopes.sort(key=lambda e: (e[0], -e[1]))    # width asc, height desc on ties

    tails = []

    for _, h in envelopes:
        i = bisect.bisect_left(tails, h)           # patience sorting
        if i == len(tails):
            tails.append(h)                        # extends the longest sequence
        else:
            tails[i] = h                           # replaces a tail

    return len(tails)
```

```rust
impl Solution {
    /// @param envelopes [width, height] pairs
    /// @return         max number of nestable envelopes
    pub fn max_envelopes(mut envelopes: Vec<Vec<i32>>) -> i32 {
        envelopes.sort_by(|a, b| a[0].cmp(&b[0]).then(b[1].cmp(&a[1])));  // width asc, height desc

        let mut tails: Vec<i32> = Vec::new();

        for e in &envelopes {
            match tails.binary_search(&e[1]) {     // patience sorting
                Ok(i) => tails[i] = e[1],
                Err(i) => {
                    if i == tails.len() { tails.push(e[1]); }   // extends the longest sequence
                    else { tails[i] = e[1]; }                  // replaces a tail
                }
            }
        }
        tails.len() as i32
    }
}
```

## Dry Run

**Input:** `envelopes = [[5,4],[6,4],[6,7],[2,3]]`.

```
sort (width asc, height desc on ties): [[2,3],[5,4],[6,7],[6,4]]
heights in order: 3, 4, 7, 4

patience-sorting tails:
  h=3: no tail >= 3 -> append.  tails=[3]
  h=4: no tail >= 4 -> append.  tails=[3,4]
  h=7: append.                  tails=[3,4,7]
  h=4: smallest tail >= 4 is 4 -> replace.  tails=[3,4,7]

LIS length = 3 ✓   (the sequence 3,4,7 = [2,3]->[5,4]->[6,7])
```

The tie-breaker enforces strictness between `[6, 7]` and `[6, 4]`: their heights arrive as `7` followed by `4`. If equal-width pairs were sorted by height ascending (`4` before `7`), the LIS algorithm would erroneously select both despite their equal width of $6$. Because descending order renders equal-width pairs non-increasing, at most one envelope per width can participate in any strictly increasing height subsequence.

## Complexity

**Time.** Sorting requires $O(n \log n)$, followed by $O(\log n)$ work per envelope in the patience-sorting pass:

$$
T(n) = O(n \log n)
$$

**Space.** The tails array or balanced tree stores at most $n$ heights:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Longest Increasing Subsequence:** The underlying one-dimensional problem solved by the patience-sorting tails invariant; the repository's `dynamic_programming/` directory contains the standard DP formulation.
- **One-dimensional nesting (width only):** Reduces to sorting and a single linear scan, illustrating why adding a second strictly increasing dimension requires LIS machinery.
- **Follow-up question:** *Why does the descending-height tie-breaker make equal-width envelopes mutually exclusive?* The LIS procedure selects *strictly increasing* heights. When equal-width envelopes are ordered in descending height, any two envelopes sharing a width appear in non-increasing height order, so no strictly increasing subsequence can contain more than one of them. The comparator encodes the strict-width requirement directly into the input ordering.
