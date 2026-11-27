# 2.26 Racecar

> **Source:** [`src/main/kotlin/simulation/Racecar.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/simulation/Racecar.kt)
> **Pattern:** (position, speed) BFS/DP · **Core page**

## The Problem

A car begins at coordinate $0$ with initial velocity $+1$ along an infinite number line. At each step, the car executes one of two instructions:

- `A` (accelerate): updates `position += speed` and then `speed *= 2`.
- `R` (reverse): leaves `position` unchanged and resets `speed` to $-1$ if `speed > 0`, or to $+1$ if `speed < 0`.

Given a positive integer `target`, determine the minimum length of an instruction sequence required to reach `target`.

- Constraints: $1 \le \text{target} \le 10^4$.

## Examples

```
Example 1
Input:  target = 3
Output: 2
Explanation:
  Starting from (pos = 0, speed = 1), executing "AA" transitions
  (0, 1) -> (1, 2) -> (3, 4), reaching target 3 in 2 instructions.

Example 2
Input:  target = 6
Output: 5
Explanation:
  Executing "AAARA" transitions
  (0, 1) -> (1, 2) -> (3, 4) -> (7, 8) -> (7, -1) -> (6, -2),
  overshooting to 7, reversing once, and stepping back 1 unit to 6 in 5 instructions.
```

<figure>
<img src="../figures/ch02_racecar.svg" alt="Racecar diagram"/>
</figure>

## Intuition: Shortest Path over the `(position, speed)` State Space

Starting at coordinate `0` with speed `+1`, consecutive `A` instructions advance the car through positions `0 -> 1 -> 3 -> 7 -> 15` (distance $2^k - 1$ after $k$ accelerations). For `target = 3`, two accelerations (`A A`) land directly on `3` in `2` steps. For `target = 6`, stopping short at `3` requires reversing to reset speed and reversing again to move forward, whereas accelerating once more to `7` (overshooting `6` by `1`), reversing to set speed to `-1`, and accelerating one step back to `6` (`A A A R A`) reaches `6` in `5` steps. Because the next position depends on both the current coordinate `pos` and the current velocity `speed`, the ordered pair `(pos, speed)` captures the complete state needed to choose between `A` and `R`.

Every configuration of the vehicle is uniquely determined by the ordered pair `(pos, speed)`. The two commands `A` and `R` define unit-weight directed transitions out of `(pos, speed)` into `(pos + speed, speed * 2)` and `(pos, reverseSpeed)`, respectively, where `reverseSpeed` is `-1` when `speed > 0` and `+1` when `speed < 0`. Finding the shortest sequence of instructions therefore corresponds to finding a shortest path in this implicit state graph.

A memoized depth-first search bounds the explored coordinates to a symmetric window around the origin:

```kotlin
fun dfs(pos: Int, speed: Int): Int {
    if (pos == target) return 0
    if (pos < -10000 || pos > 10000) return Int.MAX_VALUE

    val reverseSpeed = if (speed > 0) -1 else 1
    return 1 + minOf(
        dfs(pos + speed, speed * 2),   // A
        dfs(pos, reverseSpeed)         // R
    )
}
```

**Validity of the Coordinate Window.** Let $k$ denote the count of consecutive `A` commands issued from unit speed $+1$, which advances the car by $2^k - 1$ units. The first overshoot beyond `target` occurs at $2^k - 1 < 2 \cdot \text{target}$. Any trajectory that travels farther than $2 \cdot \text{target}$ (or below $0$) can be strictly shortened by reversing earlier. Pruning any branch that leaves this finite coordinate window guarantees a finite state graph because the velocity magnitude is always a power of two bounded by the window width.

**Effect of the Reverse Transition.** Unlike `A`, the `R` instruction produces zero displacement and alters only the velocity component to $\pm 1$ with the opposite sign. Framing the problem as an implicit state graph parallels [Word Ladder](../ch06-graphs/word-ladder.md), where nodes represent states and edges correspond to valid single-step operations.

## Approach 1: Breadth-First Search over `(position, speed)`

Because every transition has uniform cost $1$, breadth-first search (BFS) with a visited set over `(pos, speed)` discovers the shortest sequence in level order and avoids cycles such as repeated `R` instructions. Pruning states outside $[0, 2 \cdot \text{target}]$ keeps the BFS frontier compact and yields an $O(\text{target} \cdot \log(\text{target}))$ time bound. A one-dimensional dynamic programming formulation over remaining distance $d$ also achieves $O(\text{target} \cdot \log(\text{target}))$ time: letting $k$ be the smallest integer with $2^k - 1 \ge d$, each subproblem either overshoots $d$ with $k$ accelerations followed by a reverse, or stops short with $k - 1$ accelerations, reverses for $m$ steps ($0 \le m < k - 1$), and reverses again toward $d$.

## Approach 2: Bounded Memoized Search

```kotlin
class Racecar {
    private val dp = mutableMapOf<Pair<Int, Int>, Int>()
    private var target = 0

    /**
     * @param target target position
     * @return       min instructions (A/R) to reach it
     */
    fun racecar(target: Int): Int {
        this.target = target
        dp.clear()
        return dfs(0, 1)
    }

    private fun dfs(pos: Int, speed: Int): Int {
        val key = Pair(pos, speed)
        return when {
            pos == target -> 0
            pos < -10000 || pos > 10000 -> Int.MAX_VALUE
            key in dp -> dp[key]!!
            else -> {
                val reverseSpeed = if (speed > 0) -1 else 1
                1 + minOf(dfs(pos + speed, speed * 2), dfs(pos, reverseSpeed))
            }
        }.also { dp[key] = it }
    }
}
```

```java
import java.util.*;

public class Racecar {
    private Map<String, Integer> memo = new HashMap<>();
    private int target;

    private int dfs(int pos, int speed) {
        if (pos == target) return 0;
        if (pos < -10000 || pos > 10000) return Integer.MAX_VALUE;

        String key = pos + " " + speed;
        if (memo.containsKey(key)) return memo.get(key);

        int reverseSpeed = speed > 0 ? -1 : 1;
        int result = 1 + Math.min(dfs(pos + speed, speed * 2), dfs(pos, reverseSpeed));
        memo.put(key, result);
        return result;
    }

    /**
     * @param target target position
     * @return       min instructions (A/R) to reach it
     */
    public int racecar(int target) {
        this.target = target;
        return dfs(0, 1);
    }
}
```

```cpp
#include <unordered_map>
#include <string>
#include <algorithm>
#include <climits>

class Racecar {
    std::unordered_map<std::string, int> memo;
    int target;

    int dfs(int pos, int speed) {
        if (pos == target) return 0;
        if (pos < -10000 || pos > 10000) return INT_MAX;

        std::string key = std::to_string(pos) + " " + std::to_string(speed);
        if (memo.count(key)) return memo[key];

        int rs = speed > 0 ? -1 : 1;
        return memo[key] = 1 + std::min(dfs(pos + speed, speed * 2), dfs(pos, rs));
    }

public:
    /**
     * @param target target position
     * @return       min instructions (A/R) to reach it
     */
    int racecar(int target) {
        this->target = target;
        return dfs(0, 1);
    }
};
```

```python
from functools import lru_cache

def racecar(target: int) -> int:
    """
    @param target: target position
    @return:       min instructions (A/R) to reach it
    """
    @lru_cache(None)
    def dfs(pos: int, speed: int) -> int:
        if pos == target:
            return 0
        if pos < -10000 or pos > 10000:
            return float("inf")

        reverse_speed = -1 if speed > 0 else 1
        return 1 + min(dfs(pos + speed, speed * 2), dfs(pos, reverse_speed))

    return dfs(0, 1)
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param target target position
    /// @return       min instructions (A/R) to reach it
    pub fn racecar(target: i32) -> i32 {
        fn dfs(pos: i32, speed: i32, target: i32,
               memo: &mut HashMap<(i32, i32), i32>) -> i32 {
            if pos == target { return 0; }
            if pos < -10000 || pos > 10000 { return i32::MAX; }
            if let Some(&v) = memo.get(&(pos, speed)) { return v; }

            let rs = if speed > 0 { -1 } else { 1 };
            let result = 1 + dfs(pos + speed, speed * 2, target, memo)
                .min(dfs(pos, rs, target, memo));
            memo.insert((pos, speed), result);
            result
        }

        dfs(0, 1, target, &mut HashMap::new())
    }
}
```

## Dry Run

**Input:** `target = 3` and `target = 6`.

```
Case 1: target = 3
  dfs(0, 1):
    A -> dfs(1, 2):
      A -> dfs(3, 4) = 0  (target reached)
      dfs(1, 2) = 1 + 0 = 1
    dfs(0, 1) = 1 + 1 = 2  (sequence: A A)

Case 2: target = 6
  0 --A--> (1, 2) --A--> (3, 4) --A--> (7, 8) --R--> (7, -1) --A--> (6, -2)
  Total instructions: 5  (sequence: A A A R A)
```

For `target = 6`, accelerating three times reaches coordinate $7 = 2^3 - 1$ (overshooting by $1$), after which a single `R` sets velocity to $-1$ and one final `A` steps directly onto coordinate $6$. Any sequence that reverses at coordinate $3$ instead requires at least two reversals to resume positive velocity and still needs additional accelerations, resulting in a longer instruction string.

## Complexity

**Time.** Let $W$ denote the coordinate window size and $V = O(\log W)$ the number of distinct power-of-two velocities reachable within the window. Each state performs $O(1)$ work:

$$
T = O(W \cdot \log W)
$$

Each reachable `(pos, speed)` state is expanded at most once in the memoization table (or BFS visited set), evaluating its two outgoing transitions (`A` and `R`) in constant time. For the tight window $W = 2 \cdot \text{target}$, this specializes to $O(\text{target} \cdot \log(\text{target}))$.

**Space.** Storing the memoization table (or BFS visited set) requires space proportional to the number of reachable `(pos, speed)` pairs:

$$
S = O(W \cdot \log W)
$$

Each visited `(pos, speed)` pair occupies one entry in the memoization map (or BFS queue and visited set).

## Variants and Follow-Ups

- **Word Ladder ([6.1](../ch06-graphs/word-ladder.md)):** Applies the same implicit-graph shortest-path formulation over discrete state transitions.
- **Minimum Number of Refueling Stops ([11.7](../ch11-greedy/minimum-number-of-refueling-stops.md)):** Explores a related stateful-vehicle optimization problem solved with a priority queue or dynamic programming.
- **Justification of the Overshoot Bound:** Suppose an optimal path ever exceeds $2 \cdot \text{target}$. Let $k$ be the smallest integer such that $2^k - 1 \ge \text{target}$; then $2^k - 1 < 2 \cdot \text{target}$. Reaching any position beyond $2^k - 1$ requires at least $k + 1$ accelerations before reversing, which places the car farther from `target` than stopping at $2^k - 1$ with fewer instructions. Hence an optimal trajectory need never leave the interval $[0, 2 \cdot \text{target}]$.
