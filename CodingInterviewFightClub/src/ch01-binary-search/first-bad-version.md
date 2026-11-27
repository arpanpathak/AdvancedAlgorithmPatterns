# 1.8 First Bad Version

> **Source:** [`src/main/kotlin/binarysearch/FirstBadVersion.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/FirstBadVersion.kt)
> **Pattern:** lower bound via an API predicate · **Core page**

## The Problem

A software product has `n` sequential versions numbered `1` through `n`. The latest version fails a quality check, and because each version is built upon the previous one, **every version after a bad version is also bad**:

```
versions:  1  2  3  4  5  6  7
quality:   G  G  B  B  B  B  B
                  ^
             first bad = 3
```

An oracle API `isBadVersion(version)` returns `true` if and only if `version` is bad. The objective is to identify the **first bad version** while minimizing the number of calls to the API.

- Constraints: $1 \le n \le 2^{31} - 1$. A linear scan over up to two billion versions is infeasible; the API-call count must remain logarithmic.

## Examples
```
Example 1
Input:  n = 10, bad = 7
Output: 7
Explanation: Versions 1 through 6 return isBadVersion(v) = false, while versions 7 through 10 return true. The earliest version for which the predicate flips to true is 7.

Example 2
Input:  n = 1, bad = 1
Output: 1
Explanation: There is only a single version and it is bad (isBadVersion(1) = true), so the first bad version is 1.
```

<figure>
<img src="../figures/ch01_first_bad_version.svg" alt="First Bad Version diagram"/>
</figure>

## Intuition

Consider the 7-version build history `G G B B B B B`, where version `3` introduced the first defect. Probing the midpoint version `4` returns `true` (bad), which immediately proves that versions `5`, `6`, and `7` cannot be the first bad version and contracts the search to `[1, 4]`. Probing the new midpoint `2` returns `false` (good), which proves versions `1` and `2` are clean and narrows the search to `[3, 4]`. Probing `3` returns `true`, pinning down version `3` in three oracle calls instead of scanning sequentially.

For a general release history of $n$ versions, let $v \in [1, n]$ denote a candidate version number and let $b^{\star}$ denote the first bad version. A linear scan invokes `isBadVersion(v)` for $v = 1, 2, \dots, n$ until the first `true` response appears. Because $n$ can reach $2^{31} - 1 \approx 2.1 \times 10^9$, this baseline requires billions of oracle calls in the worst case and ignores the causal structure of the build history.

The defect predicate $P(v) = \text{isBadVersion}(v)$ is **monotone by definition**: because every release inherits the state of its predecessor, once a defect enters the codebase at version $b^{\star}$, every version $v \ge b^{\star}$ also fails. Consequently, the oracle partitions the integer domain $[1, n]$ into a contiguous prefix of `false` values $[1, b^{\star} - 1]$ followed by a contiguous suffix of `true` values $[b^{\star}, n]$, with a single transition boundary at $b^{\star}$. In the algorithm, a `true` response at `mid` prunes everything strictly after `mid` (`end = mid`), while a `false` response prunes `mid` and everything before it (`start = mid + 1`).

<div class="callout keyidea">
<span class="label">Key idea</span>

Evaluating the oracle at the midpoint <code>mid</code> resolves half of the version history in a single query. If <code>isBadVersion(mid)</code> is <code>true</code>, the defect appeared at or before <code>mid</code>, so the search contracts to <code>[start, mid]</code>. If it is <code>false</code>, every version in <code>[start, mid]</code> is clean, so the search advances to <code>[mid + 1, end]</code>.

</div>

By the [Binary Search Theorem](pattern-primer.md), finding the **first `true`** in $[1, n]$ maps directly to Template A from [1.0](pattern-primer.md), with the array lookup replaced by an oracle call. At the start of every iteration, the loop invariant guarantees that all versions strictly less than `start` are good (`false`), while `end` is bad (`true`). When the loop terminates with `start == end`, that single remaining version must be $b^{\star}$.

This problem is the canonical instance of binary search over an abstract predicate where no backing array exists. Problems such as Koko Eating Bananas ([1.1](koko-eating-bananas.md)), Capacity to Ship Packages ([1.2](capacity-to-ship-packages.md)), and House Robber IV ([1.10](house-robber-iv.md)) reduce to this same lower-bound structure with richer feasibility predicates.

The state progression table below traces how the candidate interval `[start, end]` contracts for `n = 7` with first bad version $b^{\star} = 3$:

| Step | `start` | `end` | `mid` | `isBadVersion(mid)` | Invariant preserved | Next interval |
|---|---|---|---|---|---|---|
| 1 | `1` | `7` | `4` | `true` | `end = 4` is bad; `[5..7]` discarded | `[1, 4]` |
| 2 | `1` | `4` | `2` | `false` | `[1..2]` are good; `start = 3` | `[3, 4]` |
| 3 | `3` | `4` | `3` | `true` | `end = 3` is bad; `[4..4]` discarded | `[3, 3]` |
| Done | `3` | `3` | `-` | `-` | `start == end == 3` | return `3` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Because <code>n</code> can equal <code>2^31 - 1</code>, evaluating <code>(start + end) / 2</code> overflows 32-bit signed integers whenever <code>start + end &gt; Int.MAX_VALUE</code>. Computing <code>start + (end - start) / 2</code> keeps every intermediate quantity within <code>[1, n]</code>. In addition, the loop condition must be strict (<code>start &lt; end</code>) because the <code>true</code> branch assigns <code>end = mid</code> rather than <code>mid - 1</code>; using <code>start &lt;= end</code> would loop indefinitely once <code>start == end</code>.

</div>

## Approach 1: Linear Scan

Invoke `isBadVersion(i)` sequentially for `i = 1..n` and return the first index that evaluates to `true`. This requires $O(n)$ API calls (up to $2^{31} - 1$ in the worst case), which fails to exploit the monotonicity of the predicate.

## Approach 2: Binary Search on the Predicate (Optimal)

```kotlin
/**
 * @param n the total number of versions, numbered 1..n
 * @return  the first version that is bad (isBadVersion returns true)
 */
override fun firstBadVersion(n: Int): Int {
    var start = 1
    var end = n

    while (start < end) {
        val mid = start + (end - start) / 2
        when {
            isBadVersion(mid) -> end = mid        // mid is bad -> first bad is at or before mid
            else              -> start = mid + 1  // mid is good -> first bad is strictly after mid
        }
    }
    return start
}
```

```java
public class FirstBadVersion {
    /* Stub of the LeetCode API. In the real problem this is provided. */
    private boolean isBadVersion(int version) { return version >= 3; }

    /**
     * @param n the total number of versions, numbered 1..n
     * @return  the first version that is bad (isBadVersion returns true)
     */
    public int firstBadVersion(int n) {
        int start = 1, end = n;

        while (start < end) {
            int mid = start + (end - start) / 2;   // overflow-safe midpoint
            if (isBadVersion(mid)) {
                end = mid;                        // mid is bad -> first bad is at or before mid
            } else {
                start = mid + 1;                  // mid is good -> first bad is strictly after mid
            }
        }

        return start;
    }
}
```

```cpp
#include <cstdint>

class FirstBadVersion {
    /* Stub of the LeetCode API. In the real problem this is provided. */
    bool isBadVersion(int version) { return version >= 3; }

public:
    /**
     * @param n the total number of versions, numbered 1..n
     * @return  the first version that is bad (isBadVersion returns true)
     */
    int firstBadVersion(int n) {
        int start = 1, end = n;

        while (start < end) {
            int mid = start + (end - start) / 2;
            if (isBadVersion(mid)) {
                end = mid;
            } else {
                start = mid + 1;
            }
        }

        return start;
    }
};
```

```python
def first_bad_version(n: int, is_bad: callable) -> int:
    """
    @param n:      the total number of versions, numbered 1..n
    @param is_bad: the oracle API; is_bad(v) is True iff v is bad
    @return:       the first version that is bad
    """
    start, end = 1, n

    while start < end:
        mid = start + (end - start) // 2
        if is_bad(mid):
            end = mid            # mid is bad -> first bad is at or before mid
        else:
            start = mid + 1      # mid is good -> first bad is strictly after mid

    return start
```

```rust
impl Solution {
    /* Stub of the LeetCode API. In the real problem this is provided. */
    fn is_bad_version(version: i32) -> bool { version >= 3 }

    /// @param n the total number of versions, numbered 1..n
    /// @return  the first version that is bad (isBadVersion returns true)
    pub fn first_bad_version(n: i32) -> i32 {
        let (mut start, mut end) = (1i64, n as i64);

        while start < end {
            let mid = start + (end - start) / 2;
            if Self::is_bad_version(mid as i32) {
                end = mid;
            } else {
                start = mid + 1;
            }
        }
        start as i32
    }
}
```

> **Overflow note:** When $n = 2^{31} - 1$, computing `(start + end) / 2` in 32-bit signed arithmetic overflows as soon as `start + end` exceeds `i32::MAX`. Computing `start + (end - start) / 2` keeps every intermediate value within $[start, end] \subseteq [1, 2^{31} - 1]$. The Rust implementation also widens bounds to `i64` for defensive safety, while the other implementations rely on the overflow-safe midpoint identity.

## Dry Run

**Input:** `n = 7`, bad versions start at 3 (`isBadVersion(v) = v >= 3`)

```
start=1  end=7  mid=4  isBadVersion(4)=true  -> end=4
start=1  end=4  mid=2  isBadVersion(2)=false -> start=3
start=3  end=4  mid=3  isBadVersion(3)=true  -> end=3
start=3  end=3  -> return 3 ✓
```

**Input:** `n = 5`, all versions good (`isBadVersion(v) = false` for all `v`)

```
start=1  end=5  mid=3  false -> start=4
start=4  end=5  mid=4  false -> start=5
start=5  end=5  -> return 5
```

When no version is bad, the loop converges to `n`, consistent with the invariant that the search collapses to the right boundary if no `true` value is observed.

## Complexity

**Time.** Each API call halves the remaining search interval:

$$
T(n) = O(\log n) \text{ API calls}
$$

**Space.** $O(1)$.

## Variants and Follow-Ups

- **Guess Number Higher Or Lower** ([1.9](guess-number-higher-or-lower.md)): Uses the same interval-halving strategy, but the oracle returns a three-way comparison (`-1`, `0`, `1`) rather than a boolean, matching exact-match Template B.
- **Kth Missing Positive Number** ([1.11](kth-missing-positive-number.md)): Applies the same lower-bound search to a derived predicate ($\text{missing}(i) \ge k$).
- **Follow-up question:** *"What if the API is noisy and occasionally returns an incorrect result?"* A single erroneous response can divert binary search into the wrong half. Mitigation requires repeated sampling at each midpoint (using a majority vote) or backtracking when contradictions arise, trading a constant-factor increase in API calls for higher confidence.
- **Follow-up question:** *"What is the worst-case number of API calls for $n = 2^{31} - 1$?"* At most $\lceil \log_2(2^{31} - 1) \rceil = 31$ calls, since $2^{30} < 2^{31} - 1 \le 2^{31}$.
