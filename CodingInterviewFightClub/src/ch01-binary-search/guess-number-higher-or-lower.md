# 1.9 Guess Number Higher Or Lower

> **Source:** [`src/main/kotlin/binarysearch/GuessNumberHigherOrLower.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/GuessNumberHigherOrLower.kt)
> **Pattern:** exact-match ternary-response search · **Core page**

## The Problem

A hidden target integer is chosen from the closed interval `[1, n]`. An oracle API `guess(num)` reports the relative order of a candidate value `num` against the target:

```
guess(num):
  -1  ->  num is HIGHER than the secret (guess is too large)
   1  ->  num is LOWER  than the secret (guess is too small)
   0  ->  num == secret
```

The objective is to determine the hidden integer using the minimum number of oracle calls.

- Constraints: $1 \le n \le 2^{31} - 1$.

## Examples
```
Example 1
Input:  n = 10, pick = 6
Output: 6
Explanation: The search space is [1, 10]. Probing mid = 5 yields guess(5) = 1 (5 < 6, search [6, 10]); probing mid = 8 yields guess(8) = -1 (8 > 6, search [6, 7]); probing mid = 6 yields guess(6) = 0, identifying the secret integer 6.

Example 2
Input:  n = 1, pick = 1
Output: 1
Explanation: The closed interval [1, 1] contains only 1, so the first probe mid = 1 returns guess(1) = 0 and immediately yields 1.
```

<figure>
<img src="../figures/ch01_guess_number_higher_or_lower.svg" alt="Guess Number Higher Or Lower diagram"/>
</figure>

## Intuition

Suppose the hidden number lies in `[1, 10]` and equals `6`. Guessing the midpoint `5` returns `+1` (too small), which immediately eliminates `1, 2, 3, 4, 5` and leaves `[6, 10]`. Guessing the new midpoint `8` returns `-1` (too large), eliminating `8, 9, 10` and leaving `[6, 7]`. Guessing `6` returns `0` and finishes in three queries.

Testing integers sequentially from `1` to `n` requires up to $n$ oracle invocations. When $n = 2^{31} - 1$, a linear search exceeds two billion queries because it treats the oracle as an equality test and discards the ordering sign returned on every miss.

Let $t$ denote the hidden target integer within the active closed interval $[\text{start}, \text{end}]$. The oracle `guess(mid)` provides a **three-way order relation** comparing `mid` against $t$, partitioning the remaining candidate space into three disjoint cases that map directly to the loop branches:

- `guess(mid) < 0` implies $t < \text{mid}$, eliminating the entire upper half $[\text{mid}, \text{end}]$ and setting `end = mid - 1`.
- `guess(mid) > 0` implies $t > \text{mid}$, eliminating the entire lower half $[\text{start}, \text{mid}]$ and setting `start = mid + 1`.
- `guess(mid) == 0` implies $t = \text{mid}$, identifying the target immediately and returning `mid`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Each non-matching oracle response excludes <code>mid</code> and at least half of the remaining closed interval <code>[start, end]</code>. Because the domain size shrinks from <code>k</code> to at most <code>floor(k / 2)</code> per query, the hidden integer is guaranteed to be found within <code>ceil(log2(n))</code> calls.

</div>

This structure is **Template B** from [1.0](pattern-primer.md): exact match over inclusive bounds `[start, end]` with three-way branching, where the array comparison is replaced by an external oracle. Unlike [1.8](first-bad-version.md), where a boolean oracle requires converging to a monotone transition boundary, the ternary response permits early termination as soon as `guess(mid) == 0`.

The table below traces the closed interval contraction for `n = 10` and secret target `6`:

| Call | `start` | `end` | `mid` | `guess(mid)` | Interpretation | Next interval |
|---|---|---|---|---|---|---|
| 1 | `1` | `10` | `5` | `1` | `5 < secret` | `[6, 10]` |
| 2 | `6` | `10` | `8` | `-1` | `8 > secret` | `[6, 7]` |
| 3 | `6` | `7` | `6` | `0` | Exact match | return `6` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Two sign and arithmetic pitfalls recur in implementations of this problem. First, check the API sign convention carefully: <code>guess(mid) == -1</code> means the guess is <em>higher</em> than the secret (requiring <code>end = mid - 1</code>), which is the opposite of standard <code>mid.compareTo(secret)</code>. Second, because <code>n</code> reaches <code>2^31 - 1</code>, compute <code>start + (end - start) / 2</code> (or widen to 64-bit integers) to prevent signed 32-bit overflow.

</div>

## Approach 1: Linear Guessing

Query `1, 2, 3, ...` sequentially until `guess(i) == 0`. In the worst case this requires $n$ calls (up to $2^{31} - 1$), ignoring the directional ordering provided by the oracle.

## Approach 2: Binary Search with the Oracle (Optimal)

```kotlin
/**
 * @param n the upper bound of the secret range [1, n]
 * @return  the secret number
 */
override fun guessNumber(n: Int): Int {
    var start = 1
    var end = n

    while (start <= end) {
        val mid = start + (end - start) / 2   // overflow-safe midpoint
        val distance = guess(mid)             // -1 too big, 1 too small, 0 hit

        when {
            distance == 0 -> return mid
            distance < 0  -> end = mid - 1    // secret is smaller
            else          -> start = mid + 1  // secret is larger
        }
    }
    return -1   // unreachable for a valid game
}
```

```java
public class GuessNumberHigherOrLower {
    /* Stub of the LeetCode API: returns -1/0/1 as documented. */
    private int guess(int num) { return Integer.compare(6, num); } // secret = 6

    /**
     * @param n the upper bound of the secret range [1, n]
     * @return  the secret number
     */
    public int guessNumber(int n) {
        int start = 1, end = n;

        while (start <= end) {
            int mid = start + (end - start) / 2;
            int distance = guess(mid);
            if (distance == 0) return mid;
            if (distance < 0) end = mid - 1;     // guessed too big
            else start = mid + 1;                // guessed too small
        }

        return -1;
    }
}
```

```cpp
class GuessNumberHigherOrLower {
    /* Stub of the LeetCode API. */
    int guess(int num) { return (6 < num) - (6 > num); }  // secret = 6

public:
    /**
     * @param n the upper bound of the secret range [1, n]
     * @return  the secret number
     */
    int guessNumber(int n) {
        int start = 1, end = n;

        while (start <= end) {
            int mid = start + (end - start) / 2;
            int distance = guess(mid);
            if (distance == 0) return mid;
            if (distance < 0) end = mid - 1;
            else start = mid + 1;
        }

        return -1;
    }
};
```

```python
def guess_number(n: int, guess: callable) -> int:
    """
    @param n:     the upper bound of the secret range [1, n]
    @param guess: the oracle; guess(num) -> -1 (too big), 1 (too small), 0 (hit)
    @return:      the secret number
    """
    start, end = 1, n

    while start <= end:
        mid = start + (end - start) // 2
        distance = guess(mid)
        if distance == 0:
            return mid
        if distance < 0:
            end = mid - 1        # guessed too big
        else:
            start = mid + 1      # guessed too small

    return -1
```

```rust
use std::cmp::Ordering;

impl Solution {
    /* Stub of the LeetCode API: secret = 6. */
    fn guess(num: i32) -> i32 {
        match 6.cmp(&num) {
            Ordering::Less => -1,
            Ordering::Equal => 0,
            Ordering::Greater => 1,
        }
    }

    /// @param n the upper bound of the secret range [1, n]
    /// @return  the secret number
    pub fn guess_number(n: i32) -> i32 {
        let (mut start, mut end) = (1i64, n as i64);

        while start <= end {
            let mid = start + (end - start) / 2;
            match Self::guess(mid as i32).cmp(&0) {
                Ordering::Equal => return mid as i32,
                Ordering::Less => end = mid - 1,
                Ordering::Greater => start = mid + 1,
            }
        }
        -1
    }
}
```

## Dry Run

**Input:** `n = 10`, secret = 6.

```
start=1  end=10  mid=5  guess(5)=1  (too small) -> start=6
start=6  end=10  mid=8  guess(8)=-1 (too big)   -> end=7
start=6  end=7   mid=6  guess(6)=0  (hit)       -> return 6 ✓
```

Three oracle calls locate the secret among 10 candidates. For $n = 10^9$, the worst-case bound is $\lceil \log_2 10^9 \rceil = 30$ calls, reducing a billion-step linear scan to thirty queries.

## Complexity

**Time.** Each non-matching call halves the candidate interval:

$$
T(n) = O(\log n) \text{ oracle calls}
$$

**Space.** $O(1)$.

## Variants and Follow-Ups

- **First Bad Version** ([1.8](first-bad-version.md)): Uses a boolean oracle; the search converges to a transition boundary rather than terminating on an exact match.
- **Find Peak Element** ([1.6](find-peak-element.md)): Uses a local slope comparison as the oracle, returning a valid index rather than a target value.
- **Follow-up question:** *"Suppose the target is a floating-point number in $[L, R]$ and must be located within tolerance $\varepsilon$."* The same loop applies with `mid = (start + end) / 2.0` and termination condition `end - start > eps`. The iteration count becomes $O(\log((R - L) / \varepsilon))$, governed by the same interval-halving recurrence.
- **Follow-up question:** *"What is the worst-case number of calls for $n = 2^{31} - 1$?"* At most $\lceil \log_2 2^{31} \rceil = 31$ calls, following directly from $2^{31} = 2^{30} \cdot 2$ and the halving bound in [Reference §2](../reference/complexity.md).
