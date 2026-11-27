# 1.19 Sqrt(x)

> **Source:** [`src/main/kotlin/math/Sqrt.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/Sqrt.kt)
> **Pattern:** binary search on the answer · **Core page**

## The Problem

Implement `mySqrt(x)` to compute the integer square root of a non-negative integer `x`: the largest integer `r` such that $r^2 \le x$, without using built-in exponentiation or floating-point operations.

- Constraints: $0 \le x \le 2^{31} - 1$.

## Examples

```
Example 1
Input:  x = 4
Output: 2
Explanation: 2^2 = 4 <= 4 < 9 = 3^2, so the largest integer r with r^2 <= 4 is 2.

Example 2
Input:  x = 8
Output: 2
Explanation: The exact square root is sqrt(8) = 2.828..., and because 2^2 = 4 <= 8 < 9 = 3^2, truncating to the largest integer r satisfying r^2 <= 8 yields 2.

Example 3
Input:  x = 0
Output: 0
Explanation: 0^2 = 0 <= 0 < 1 = 1^2, so the integer square root of 0 is 0.
```

<figure>
<img src="../figures/ch01_sqrt_x.svg" alt="Sqrt(x) diagram"/>
</figure>

## Intuition: Binary Search Over `[1, x]`

Consider computing `mySqrt(8)` over the candidate root interval `[1, 8]`. Probing the midpoint `mid = 4` computes `4 * 4 = 16 > 8`, proving that `4` and every larger integer overshoot `8` and shrinking the interval to `[1, 3]` (`right = 3`). Probing the new midpoint `mid = 2` computes `2 * 2 = 4 < 8`, proving `1` and `2` are strictly below the root and narrowing to `[3, 3]` (`left = 3`). Probing `mid = 3` computes `3 * 3 = 9 > 8`, moving `right = 2` so `left > right` ends the loop and `right = 2` holds the exact integer square root.

Testing consecutive candidates $r = 1, 2, 3, \dots$ until $(r + 1)^2 > x$ takes $O(\sqrt{x})$ time. For $x = 2^{31} - 1$, that linear scan executes up to $46{,}341$ multiplications, even though the squaring function $f(r) = r^2$ is strictly increasing on non-negative integers.

For any candidate integer root $r \ge 0$, because $f(r) = r^2$ is strictly increasing, the feasibility predicate $P(r) \equiv (r^2 \le x)$ is **anti-monotone**: it holds for every $r \in [0, \lfloor \sqrt{x} \rfloor]$ and fails for every $r > \lfloor \sqrt{x} \rfloor$. In the loop, whenever `mid * mid < x`, every smaller integer is also too small so `left` advances to `mid + 1`; whenever `mid * mid > x`, `mid` and every larger integer are too large so `right` contracts to `mid - 1`. Rather than scanning sequentially, binary search over the closed interval $[1, x]$ (for $x \ge 2$) locates the exact transition boundary in $O(\log x)$ comparisons (at most 31 iterations for any 32-bit signed integer):

<div class="callout keyidea">
<span class="label">Key idea</span>

The closed-interval search maintains two invariants simultaneously: every integer strictly below <code>left</code> satisfies <code>r^2 &lt; x</code>, and every integer strictly above <code>right</code> satisfies <code>r^2 &gt; x</code>. If an exact square root exists, <code>square == x</code> returns it immediately; otherwise, the loop exits with <code>left == right + 1</code>, leaving <code>right</code> as the largest integer satisfying <code>r^2 &lt;= x</code>.

</div>

```kotlin
var (left, right) = 1 to x
while (left <= right) {
    val mid = left + (right - left) / 2
    val square = mid.toLong() * mid        // Long: mid² can overflow Int

    when {
        square < x -> left = mid + 1
        square > x -> right = mid - 1
        else -> return mid
    }
}
return right                               // largest r with r² <= x
```

The state progression table below traces the closed-interval contraction for `x = 8`:

| Step | `left` | `right` | `mid` | `mid * mid` | Comparison vs. `8` | Update | Next `[left, right]` |
|---|---|---|---|---|---|---|---|
| 1 | `1` | `8` | `4` | `16` | `16 > 8` | `right = 3` | `[1, 3]` |
| 2 | `1` | `3` | `2` | `4` | `4 < 8` | `left = 3` | `[3, 3]` |
| 3 | `3` | `3` | `3` | `9` | `9 > 8` | `right = 2` | `[3, 2]` -> exit, return `right = 2` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Two arithmetic hazards must be prevented. First, when <code>x = 2^31 - 1</code>, the initial midpoint is roughly <code>1.07 * 10^9</code>, whose square overflows 32-bit signed integers (overflow begins at <code>46341^2 = 2,147,488,281 &gt; 2^31 - 1</code>); widening <code>mid</code> to 64-bit before squaring (or comparing <code>mid &lt;= x / mid</code>) eliminates overflow. Second, handle <code>x &lt; 2</code> before the loop so that <code>x = 0</code> and <code>x = 1</code> return immediately without dividing by zero or setting an invalid interval.

</div>

## Approach 1: Linear Scan ($O(\sqrt{x})$)

Testing consecutive integers $r = 1, 2, \dots$ until $(r + 1)^2 > x$ finds the exact floor in $O(\sqrt{x})$ time, which is asymptotically slower than binary search.

## Approach 2: Binary Search on the Answer (Optimal)

```kotlin
class Sqrt {
    /**
     * @param x non-negative integer
     * @return  integer square root (floor)
     */
    fun mySqrt(x: Int): Int {
        if (x < 2) return x

        var (left, right) = 1 to x
        while (left <= right) {
            val mid = left + (right - left) / 2
            val square = mid.toLong() * mid

            when {
                square < x -> left = mid + 1
                square > x -> right = mid - 1
                else -> return mid
            }
        }
        return right
    }
}
```

```java
public class Sqrt {
    /**
     * @param x non-negative integer
     * @return  integer square root (floor)
     */
    public int mySqrt(int x) {
        if (x < 2) return x;

        int left = 1, right = x;

        while (left <= right) {
            int mid = left + (right - left) / 2;
            long square = (long) mid * mid;      // Long: mid² can overflow

            if (square < x) left = mid + 1;
            else if (square > x) right = mid - 1;
            else return mid;
        }

        return right;
    }
}
```

```cpp
class Sqrt {
public:
    /**
     * @param x non-negative integer
     * @return  integer square root (floor)
     */
    int mySqrt(int x) {
        if (x < 2) return x;

        int left = 1, right = x;

        while (left <= right) {
            int mid = left + (right - left) / 2;
            long long square = (long long) mid * mid;   // Long: mid² can overflow

            if (square < x) left = mid + 1;
            else if (square > x) right = mid - 1;
            else return mid;
        }

        return right;
    }
};
```

```python
def my_sqrt(x: int) -> int:
    """
    @param x: non-negative integer
    @return:  integer square root (floor)
    """
    if x < 2:
        return x

    left, right = 1, x

    while left <= right:
        mid = left + (right - left) // 2
        square = mid * mid

        if square < x:
            left = mid + 1
        elif square > x:
            right = mid - 1
        else:
            return mid

    return right
```

```rust
use std::cmp::Ordering;

impl Solution {
    /// @param x non-negative integer
    /// @return  integer square root (floor)
    pub fn my_sqrt(x: i32) -> i32 {
        if x < 2 {
            return x;
        }

        let target = x as i64;
        let (mut left, mut right) = (1i64, target);

        while left <= right {
            let mid = left + (right - left) / 2;
            match (mid * mid).cmp(&target) {
                Ordering::Less => left = mid + 1,
                Ordering::Greater => right = mid - 1,
                Ordering::Equal => return mid as i32,
            }
        }
        right as i32
    }
}
```

## Dry Run

**Input:** `x = 8`.

```
left=1, right=8
mid=4: 16 > 8 -> right=3
mid=2: 4 < 8 -> left=3
mid=3: 9 > 8 -> right=2
left=3 > right=2 -> exit.  return right = 2 ✓
```

The loop maintains the invariant that every value strictly below `left` has a square less than `x`, and every value strictly above `right` has a square greater than `x`. Upon exit, `right` is the largest integer whose square does not exceed `x`. For `x = 9`, the trace evaluates `mid = 5` ($25 > 9 \implies \text{right} = 4$), `mid = 2` ($4 < 9 \implies \text{left} = 3$), and `mid = 3` ($9 = 9$), returning `3`.

## Complexity

**Time.** Halving the search interval on every iteration:

$$
T(x) = O(\log x)
$$

**Space.** Constant scalar state:

$$
S(x) = O(1)
$$

## Variants and Follow-Ups

- **Find Peak Element** ([1.6](find-peak-element.md)): another application of binary search over a structured comparison predicate.
- **Split Array Largest Sum** ([1.20](split-array-largest-sum.md)): binary search on a monotone answer space with a greedy feasibility check.
- **Follow-up question:** "Why compute `mid.toLong() * mid` instead of `mid * mid`?" Because $46341^2 = 2{,}147{,}488{,}281$ exceeds `Int.MAX_VALUE`, causing 32-bit signed multiplication to wrap around. Casting to 64-bit before multiplying prevents overflow prior to the arithmetic operation.
