# 14.5 H-Index

> **Source:** [`src/main/kotlin/sorting/HIndex.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sorting/HIndex.kt)
> **Pattern:** sort and scan · **Core page**

## The Problem

Given an integer array `citations` of length `n` where `citations[i]` denotes the citation count of the `i`-th published paper, return the researcher's **h-index**: the largest integer `h` in `[0, n]` such that **at least `h` papers each have at least `h` citations** (and the remaining `n - h` papers have at most `h` citations). If every paper has `0` citations, the h-index is `0`; if every paper has at least `n` citations, the h-index is `n`.

- Constraints: $1 \le n \le 5000$; $0 \le \text{citations}[i] \le 1000$.

## Examples

```
Input:  citations = [3, 0, 6, 1, 5]
Output: 3
Explanation: The researcher has 5 papers with citation counts [3, 0, 6, 1, 5].
             Three papers (with counts 3, 6, and 5) have at least 3 citations, so h = 3
             is valid. Only two papers (6 and 5) have at least 4 citations, so h = 4 is
             impossible. The largest valid h-index is 3.
```

```
Input:  citations = [1, 3, 1]
Output: 1
Explanation: All three papers have at least 1 citation, so h = 1 is valid.
             Only one paper (with count 3) has at least 2 citations, so h = 2 is
             impossible. The largest valid h-index is 1.
```

<figure>
<img src="../figures/ch14_h_index.svg" alt="H-Index diagram"/>
</figure>

## Intuition: Descending Sort and Boundary Scan

Consider a researcher with citation counts `citations = [3, 0, 6, 1, 5]`. Sorting the five papers from most cited to least cited yields `[6, 5, 3, 1, 0]`. Walking down this ranked list, paper #1 has `6 >= 1` citations, paper #2 has `5 >= 2`, paper #3 has `3 >= 3`, and paper #4 has only `1 < 4`. Because the 4th most-cited paper falls short of `4`, no group of four papers can each have at least four citations; the scan stops immediately and returns `3`.

Formally, let $n$ be the total number of papers and let $h \in \{0, 1, \dots, n\}$ be a candidate h-index threshold. Testing each $h$ directly by scanning the unsorted array to count how many papers satisfy `citations[j] >= h` requires $O(n^2)$ time because high-citation papers are scattered across arbitrary indices.

Sorting `citations` in **descending order** converts this global counting predicate into a single local boundary condition. Once sorted non-increasingly, 0-based index `i` holds the $(i + 1)$-th most-cited paper, and every preceding paper `0..i - 1` has at least `citations[i]` citations. Consequently:
- At least `i + 1` papers have at least `i + 1` citations **if and only if** `citations[i] >= i + 1`.
- The sequence of values `citations[i]` is non-increasing while the required threshold `i + 1` is strictly increasing, so the predicate `citations[i] >= i + 1` flips from true to false **at most once**.

In the algorithm, this single crossing point means the linear loop needs no backtracking or secondary counters: the first index `i` where `citations[i] < i + 1` terminates the scan and returns `i` directly.

<div class="callout keyidea">
<span class="label">Key idea</span>

In descending citation order, the first index `i` where `citations[i] < i + 1` marks the exact crossing point: the `i` papers at indices `0..i - 1` each have at least `i` citations, while no larger $h$ is feasible. The h-index is therefore `i` (or `n` if every paper satisfies the inequality).

</div>

For `citations = [3, 0, 6, 1, 5]`, sorting descending yields `[6, 5, 3, 1, 0]`:

| Index `i` | Paper Count `i + 1` | `citations[i]` | Predicate `citations[i] >= i + 1` | Best Valid $h$ |
|-----------|---------------------|----------------|-----------------------------------|----------------|
| `0` | `1` | `6` | `6 >= 1` (true) | `1` |
| `1` | `2` | `5` | `5 >= 2` (true) | `2` |
| `2` | `3` | `3` | `3 >= 3` (true) | `3` |
| `3` | `4` | `1` | `1 >= 4` (false) | **Stop -> return `3`** |

<div class="callout warn">
<span class="label">Boundary traps</span>

Two off-by-one errors commonly occur here: comparing `citations[i] < i` instead of `citations[i] < i + 1` (forgetting that index `i` represents the $(i + 1)$-th paper), and forgetting the post-loop fallback `return citations.size` when all papers satisfy `citations[i] >= i + 1` (for example, `[10, 10, 10]` has h-index `3`).

</div>

**Linear-time trade-off.** Because $h \le n$, clamping citation counts above $n$ to $n$ permits a counting-sort bucket pass in $O(n)$ time and $O(n)$ space, whereas descending sort-and-scan runs in $O(n \log n)$ time and $O(1)$ auxiliary space.

## Approach 1: Counting Frequencies ($O(n + \text{maxC})$ or $O(n)$)

Record `count[min(c, n)]` for each citation count `c`, then accumulate paper counts from `n` downward until the running total is at least the current threshold $h$. This achieves $O(n)$ time and $O(n)$ auxiliary space without sorting.

## Approach 2: Descending Sort and Scan

```kotlin
class HIndex {
    /**
     * @param citations citations[i] = citation count of paper i
     * @return         the h-index
     */
    fun hIndex(citations: IntArray): Int {
        // Step 1: Sort the citations in descending order
        citations.sortDescending()

        // Step 2: Find the h-index
        for (i in citations.indices) {
            // The current index represents the number of papers.
            // Check if the current citation count is >= index + 1.
            if (citations[i] < i + 1) {
                return i                              // papers 0..i-1 met the bar
            }
        }
        return citations.size                         // every paper met the bar
    }
}
```

```java
import java.util.*;

public class HIndex {
    /**
     * @param citations citations[i] = citation count of paper i
     * @return         the h-index
     */
    public int hIndex(int[] citations) {
        Integer[] sorted = Arrays.stream(citations).boxed()
                .sorted(Collections.reverseOrder()).toArray(Integer[]::new);  // descending

        for (int i = 0; i < sorted.length; i++) {
            if (sorted[i] < i + 1) return i;          // papers 0..i-1 met the bar
        }

        return sorted.length;                         // every paper met the bar
    }
}
```

```cpp
#include <algorithm>
#include <vector>

class HIndex {
public:
    /**
     * @param citations citations[i] = citation count of paper i
     * @return         the h-index
     */
    int hIndex(std::vector<int>& citations) {
        std::sort(citations.begin(), citations.end(), std::greater<int>());   // descending

        for (int i = 0; i < (int)citations.size(); i++) {
            if (citations[i] < i + 1) return i;       // papers 0..i-1 met the bar
        }

        return citations.size();                      // every paper met the bar
    }
};
```

```python
def h_index(citations: list[int]) -> int:
    """
    @param citations: citations[i] = citation count of paper i
    @return:          the h-index
    """
    citations.sort(reverse=True)             # descending

    for i, c in enumerate(citations):
        if c < i + 1:
            return i                         # papers 0..i-1 met the bar

    return len(citations)                    # every paper met the bar
```

```rust
impl Solution {
    /// @param citations citations[i] = citation count of paper i
    /// @return         the h-index
    pub fn h_index(mut citations: Vec<i32>) -> i32 {
        citations.sort_unstable_by(|a, b| b.cmp(a));

        citations
            .iter()
            .enumerate()
            .find(|&(i, &c)| c < (i + 1) as i32)
            .map_or(citations.len(), |(i, _)| i) as i32
    }
}
```

## Dry Run

**Input:** `citations = [3,0,6,1,5]`.

```
sorted descending: [6,5,3,1,0]
i=0: 6 >= 1 ok.  i=1: 5 >= 2 ok.  i=2: 3 >= 3 ok.  i=3: 1 >= 4? NO -> return 3 ✓
```

Verifying against the definition: $h = 3$ holds because three papers (`6, 5, 3`) have at least $3$ citations, whereas $h = 4$ fails because only two papers have at least $4$ citations. The first failed check (`1 < 4` at `i = 3`) pinpoints the exact transition.

## Complexity

**Time.** Sorting dominates the subsequent linear scan:

$$
T(n) = O(n \log n)
$$

**Space.** In-place sorting (for primitive arrays or `Vec`):

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Linear-Time Counting Variant:** Clamping values above `n` to `n` allows a frequency array of length `n + 1` and a reverse cumulative scan in $O(n)$ time and $O(n)$ space.
- **H-Index II (Pre-Sorted Input):** When `citations` is already sorted in ascending order, binary search locates the threshold index where `citations[mid] >= n - mid` in $O(\log n)$ time.
- **Structural Reduction:** Sorting converts a global counting predicate ("at least $h$ elements $\ge h$") into a single monotonic boundary test (`citations[i] < i + 1`).
