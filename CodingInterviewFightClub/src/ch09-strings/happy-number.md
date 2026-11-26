# 9.26 Happy Number

> **Source:** [`src/main/kotlin/math/HappyNumber.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/HappyNumber.kt)
> **Pattern:** digit-square cycle detection · **Core page**

## The Problem

Given a positive integer `n`, repeatedly replace `n` with the sum of the squares of its base-10 digits. Return `true` if this process reaches `1`, or `false` if it enters a cycle that does not contain `1`.

- Constraints: $1 \le n \le 2^{31} - 1$ (32-bit signed integer).

## Examples

```
Input:  n = 19   -> Output: true   (19→82→68→100→1)
Input:  n = 2    -> Output: false
```

<figure>
<img src="../figures/ch09_happy_number.svg" alt="Happy Number diagram"/>
</figure>

## Intuition: Bounded Digit-Square Orbits and Cycle Detection

A straightforward simulation that repeatedly replaces `n` with the sum of its squared digits until `n == 1` fails to terminate on unhappy inputs such as `n = 2`. Without state tracking, the sequence enters an infinite periodic loop rather than diverging to infinity, so no arbitrary step cap or overflow check provides a sound stopping rule.

The mathematical invariant that guarantees termination is a strict contraction bound on the digit-square transition $f(n) = \sum_{i} d_i^2$. For any integer $n$ with $k \ge 4$ decimal digits, the smallest $k$-digit integer is $10^{k-1}$, whereas its image satisfies $f(n) \le 81k < 10^{k-1} \le n$. Consequently, $f$ strictly decreases every integer with four or more digits until it falls below $1000$. For any 32-bit signed integer ($k \le 10$), the first transition already satisfies $f(n) \le 10 \times 9^2 = 810$, and every subsequent value stays within $[1, 243]$ (since $f(999) = 243$).

Because the transition $f$ defines a deterministic functional graph of out-degree $1$ on a finite attracting set of at most $243$ states, the pigeonhole principle guarantees that every orbit either reaches the fixed point `1` or revisits a prior state within at most $244$ steps, entering a cycle. Recording visited values in a hash set detects any cycle immediately.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every 32-bit integer contracts to at most $810$ after one step and into the finite set $\{1, \dots, 243\}$ after at most two steps. Because every vertex in this finite functional graph has out-degree $1$, tracking visited states in a hash set (or using Floyd's cycle-finding pointers) decides happiness in $O(\log n)$ time.

</div>

```kotlin
fun next(n: Int): Int {
    var totalSum = 0
    var num = n

    while (num > 0) {
        val digit = num % 10
        num /= 10
        totalSum += digit * digit
    }
    return totalSum
}
```

Floyd's tortoise-and-hare cycle-detection algorithm from [4.2](../ch04-linked-lists/linked-list-cycle.md) also applies because the digit-square transition defines an implicit functional graph in which every vertex has out-degree 1.

<div class="callout warn">
<span class="label">Warning</span>

Insert `num` into `seen` before advancing `num = next(num)`, and check `num != 1` before querying `seen`. If `1` were inserted and treated as a cycle trigger, the algorithm would misclassify happy numbers; conversely, failing to record the initial value `n` delays cycle detection when `n` itself lies on the unhappy cycle (such as `n = 4`).

</div>

The following table traces both a happy trajectory (`n = 19`) and the cycle entry of an unhappy trajectory (`n = 4`):

| Trajectory | Step | Current `num` | Digit-square sum | `next(num)` | `seen` status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `n = 19` | 1 | `19` | $1^2 + 9^2 = 82$ | `82` | Add `19` |
| `n = 19` | 2 | `82` | $8^2 + 2^2 = 68$ | `68` | Add `82` |
| `n = 19` | 3 | `68` | $6^2 + 8^2 = 100$ | `100` | Add `68` |
| `n = 19` | 4 | `100` | $1^2 + 0^2 + 0^2 = 1$ | `1` | Reached `1` (return `true`) |
| `n = 4` | 1 | `4` | $4^2 = 16$ | `16` | Add `4` |
| `n = 4` | 2..7 | `16 -> 37 -> 58 -> 89 -> 145 -> 42` | 6 intermediate sums | `20` | Add each state |
| `n = 4` | 8 | `20` | $2^2 + 0^2 = 4$ | `4` | `4 in seen` (return `false`) |

## Approach 1: Hash-Set Cycle Detection (Optimal)

```kotlin
class HappyNumber {
    /**
     * @param n input number
     * @return  true iff happy
     */
    fun isHappy(n: Int): Boolean {
        val seen = mutableSetOf<Int>()
        var num = n

        while (num != 1 && num !in seen) {
            seen.add(num)
            num = next(num)
        }
        return num == 1
    }

    private fun next(n: Int): Int {
        var totalSum = 0
        var num = n

        while (num > 0) {
            val digit = num % 10
            num /= 10
            totalSum += digit * digit
        }
        return totalSum
    }
}
```

```java
import java.util.*;

public class HappyNumber {
    private int next(int n) {
        int sum = 0;
        while (n > 0) {
            int d = n % 10;
            n /= 10;
            sum += d * d;
        }
        return sum;
    }

    /**
     * @param n input number
     * @return  true iff happy
     */
    public boolean isHappy(int n) {
        Set<Integer> seen = new HashSet<>();

        while (n != 1 && seen.add(n)) {
            n = next(n);
        }
        return n == 1;
    }
}
```

```cpp
#include <unordered_set>

class HappyNumber {
    int next(int n) {
        int sum = 0;
        while (n > 0) {
            int d = n % 10;
            n /= 10;
            sum += d * d;
        }
        return sum;
    }

public:
    /**
     * @param n input number
     * @return  true iff happy
     */
    bool isHappy(int n) {
        std::unordered_set<int> seen;

        while (n != 1 && !seen.count(n)) {
            seen.insert(n);
            n = next(n);
        }
        return n == 1;
    }
};
```

```python
def is_happy(n: int) -> bool:
    """
    @param n: input number
    @return:  true iff happy
    """
    def next_num(num: int) -> int:
        return sum(int(d) ** 2 for d in str(num))

    seen = set()
    while n != 1 and n not in seen:
        seen.add(n)
        n = next_num(n)

    return n == 1
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param n input number
    /// @return  true iff happy
    pub fn is_happy(n: i32) -> bool {
        fn next(mut num: i32) -> i32 {
            let mut sum = 0;
            while num > 0 {
                let d = num % 10;
                num /= 10;
                sum += d * d;
            }
            sum
        }

        let mut seen = HashSet::new();
        let mut num = n;

        while num != 1 && seen.insert(num) {
            num = next(num);
        }
        num == 1
    }
}
```

## Dry Run

**Input:** `n = 19`.

```
19 -> 82 -> 68 -> 100 -> 1 -> true ✓
Input: 2: 2 -> 4 -> 16 -> 37 -> 58 -> 89 -> 145 -> 42 -> 20 -> 4 (cycle) -> false ✓
```

## Complexity

**Time.** Extracting digits of $n$ takes $O(\log n)$ time; after the first step, all intermediate values are bounded by a small constant:

$$
T = O(\log n)
$$

**Space.** The hash set stores the distinct values visited before reaching `1` or repeating:

$$
S = O(\log n)
$$

## Variants and Follow-Ups

- **Analysis question:** *Why does Floyd's slow-and-fast pointer method also solve this problem?* The digit-square transition defines a finite functional graph in which every trajectory enters a cycle (either the fixed point `1` or the cycle containing `4`). Advancing a slow pointer by one step and a fast pointer by two steps detects the cycle in $O(1)$ auxiliary space without a hash set.
