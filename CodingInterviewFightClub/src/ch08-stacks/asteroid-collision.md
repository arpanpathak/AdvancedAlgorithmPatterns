# 8.13 Asteroid Collision

> **Source:** [`src/main/kotlin/stack/AestroidCollisions.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/AestroidCollisions.kt)
> **Pattern:** survivor stack · **Core page**

## The Problem

Given an array `asteroids` of integers representing asteroids in a row, the absolute value of each element represents its size and the sign represents its direction (`+` moving right, `-` moving left). All asteroids move at the same speed. When two asteroids meet, the smaller one is destroyed; if both have the same size, both are destroyed. Return the state of the asteroids after all collisions.

- Constraints: $1 \le n \le 10^4$.

## Examples

```
Input:  asteroids = [5, 10, -5]
Output: [5, 10]
Explanation: 10 (moving right) collides with -5 (moving left); since |10| > |-5|,
  -5 is destroyed and 10 survives. Both 5 and 10 move right, so they never meet.

Input:  asteroids = [8, -8]
Output: []
Explanation: 8 (moving right) collides with -8 (moving left); both have size 8,
  so both are destroyed, leaving no asteroids.

Input:  asteroids = [10, 2, -5]
Output: [10]
Explanation: 2 (right) meets -5 (left) and 2 is destroyed. Next, 10 (right) meets
  -5 (left) and -5 is destroyed, leaving [10].
```

<figure>
<img src="../figures/ch08_asteroid_collision.svg" alt="Asteroid Collision diagram"/>
</figure>

## Intuition: Only a Right-Mover Followed by Left-Movers Can Collide

Consider `asteroids = [10, 2, -5]`. Both `10` and `2` travel right at the same speed, so they never meet. When `-5` arrives traveling left, it collides with `2` first (destroying `2`, since `2 < 5`), then continues left to collide with `10` (where `-5` is destroyed, since `10 > 5`), leaving `[10]`. Simulating collisions by repeatedly scanning an array of $n$ asteroids to find and delete adjacent colliding pairs requires up to $O(n)$ passes and degrades to $O(n^2)$ time when a single large left-moving asteroid at the right end destroys $n - 1$ right-moving asteroids one pass at a time.

Because all asteroids share the same speed, collisions occur **only when a right-moving (`+`) asteroid precedes a left-moving (`-`) asteroid** (a left-mover followed by a right-mover diverges permanently). A survivor stack maintains the invariant that all surviving asteroids scanned so far are stable: any leading `-` asteroids are followed only by `+` asteroids. Each incoming `+` asteroid is stable and pushed immediately; each incoming `-` asteroid collides against `+` asteroids at the top of the stack:

```kotlin
for (speed in asteroids) {
    if (speed > 0) { stack.add(speed); continue }     // right-mover: no collision yet

    while (stack.isNotEmpty() && stack.last() > 0 && stack.last() < -speed)
        stack.removeLast()                            // the + loses

    if (stack.isEmpty() || stack.last() < 0) stack.add(speed)   // - survives
    else if (stack.last() == -speed) stack.removeLast()          // both die
}
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Every surviving prefix has the canonical form `(-)* (+)*` with zero internal collisions. Each incoming `-` asteroid pops strictly smaller `+` tops in LIFO order; because every asteroid is pushed at most once and popped at most once, total collision work is $O(n)$.

</div>

<div class="callout warn">
<span class="label">Warning</span>

After the `while` loop terminates, four distinct outcomes must be separated cleanly: (1) stack empty -> push `-`; (2) stack top is `-` -> push `-` (both travel left); (3) `stack.last() == -speed` -> pop `+` and discard `-` (mutual destruction); (4) `stack.last() > -speed` -> discard `-` without modifying the stack.

</div>

Tracing `asteroids = [10, 2, -5, -10]` illustrates multi-pop cascading and mutual destruction:

| Step | Incoming | Collision Resolution | Survivor Stack |
|---|---|---|---|
| 1 | `+10` | Right-mover: push | `[10]` |
| 2 | `+2` | Right-mover: push | `[10, 2]` |
| 3 | `-5` | Pop `2` (`2 < 5`); stop at `10 > 5` (`-5` destroyed) | `[10]` |
| 4 | `-10` | Equal size (`10 == 10`): pop `10`, discard `-10` | `[]` |

Because no popped asteroid ever returns to the stack, the single-pass survivor stack resolves all cascading collisions in $O(n)$ time.

## Approach 1: Repeated Scan-and-Remove Simulation

Repeatedly scanning a list to locate and resolve adjacent colliding pairs is correct, but requires $O(n^2)$ time in the worst case.

## Approach 2: Survivor Stack (Repository Version, Optimal)

```kotlin
class AestroidCollisions {
    /**
     * @param asteroids signed asteroid sizes
     * @return          survivors after all collisions
     */
    fun asteroidCollision(asteroids: IntArray): IntArray {
        val stack = ArrayDeque<Int>()

        for (speed in asteroids) {
            if (speed > 0) {
                stack.add(speed)
                continue
            }

            while (stack.isNotEmpty() && stack.last() > 0 && stack.last() < -speed) {
                stack.removeLast()                      // the + loses
            }

            if (stack.isEmpty() || stack.last() < 0) stack.add(speed)
            else if (stack.last() == -speed) stack.removeLast()
        }
        return stack.toIntArray()
    }
}
```

```java
import java.util.*;

public class AsteroidCollision {
    /**
     * @param asteroids signed asteroid sizes
     * @return          survivors after all collisions
     */
    public int[] asteroidCollision(int[] asteroids) {
        Deque<Integer> stack = new ArrayDeque<>();

        for (int a : asteroids) {
            if (a > 0) { stack.push(a); continue; }

            while (!stack.isEmpty() && stack.peek() > 0 && stack.peek() < -a) {
                stack.pop();                            // the + loses
            }

            if (stack.isEmpty() || stack.peek() < 0) stack.push(a);
            else if (stack.peek() == -a) stack.pop();   // both die
        }

        int[] result = new int[stack.size()];

        for (int i = result.length - 1; i >= 0; i--) result[i] = stack.pop();
        return result;
    }
}
```

```cpp
#include <vector>

class AsteroidCollision {
public:
    /**
     * @param asteroids signed asteroid sizes
     * @return          survivors after all collisions
     */
    std::vector<int> asteroidCollision(std::vector<int>& asteroids) {
        std::vector<int> stack;

        for (int a : asteroids) {
            if (a > 0) { stack.push_back(a); continue; }

            while (!stack.empty() && stack.back() > 0 && stack.back() < -a) {
                stack.pop_back();                       // the + loses
            }

            if (stack.empty() || stack.back() < 0) stack.push_back(a);
            else if (stack.back() == -a) stack.pop_back();   // both die
        }

        return stack;
    }
};
```

```python
def asteroid_collision(asteroids: list[int]) -> list[int]:
    """
    @param asteroids: signed asteroid sizes
    @return:          survivors after all collisions
    """
    stack = []

    for a in asteroids:
        if a > 0:
            stack.append(a)
            continue

        while stack and stack[-1] > 0 and stack[-1] < -a:
            stack.pop()                 # the + loses

        if not stack or stack[-1] < 0:
            stack.append(a)
        elif stack[-1] == -a:
            stack.pop()                 # both die

    return stack
```

```rust
impl Solution {
    /// @param asteroids signed asteroid sizes
    /// @return          survivors after all collisions
    pub fn asteroid_collision(asteroids: Vec<i32>) -> Vec<i32> {
        let mut stack: Vec<i32> = Vec::new();

        for a in asteroids {
            if a > 0 {
                stack.push(a);
                continue;
            }

            while stack.last().is_some_and(|&top| top > 0 && top < -a) {
                stack.pop(); // the right-mover is destroyed
            }

            match stack.last() {
                Some(&top) if top == -a => { stack.pop(); } // both are destroyed
                Some(&top) if top > 0 => {}                 // the left-mover is destroyed
                _ => stack.push(a),                         // the left-mover survives
            }
        }

        stack
    }
}
```

## Dry Run

**Input:** `asteroids = [10,2,-5]`.

```
10: + -> stack [10]
2:  + -> stack [10,2]
-5: while: top=2 > 0 && 2 < 5 -> pop 2.  top=10 > 0 && 10 < 5? no -> stop.
    stack not empty && top=10 > 0 -> not the "survive" branch.
    top == -(-5) = 5? no (10 != 5) -> nothing added.

Output: [10] ✓   (10 survives after 2 and -5 are destroyed)

Input: [8,-8]: 8 -> [8].  -8: top=8, 8 < 8? no -> stop.  top == 8 == -(-8) -> pop.
Output: [] ✓

Input: [5,10,-5]: 5,10 -> [5,10].  -5: top=10, 10<5? no.  top==5? no.  nothing.
Output: [5,10] ✓
```

The while-loop resolves chain reactions: `-5` pops `2` and then compares against `10`, where the larger asteroid terminates the sequence. Equal sizes cancel mutually (`8 == -(-8)`), and a surviving `-` asteroid is pushed only when the stack is empty or its top is negative.

## Complexity

**Time.** Each asteroid is pushed and popped at most once:

$$
T(n) = O(n)
$$

**Space.** The survivor stack holds at most $n$ elements:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Daily Temperatures** ([8.3](daily-temperatures.md)): the monotonic-stack family member for finding the next greater element.
- **Car Fleet** ([11.5](../ch11-greedy/car-fleet.md)): collision resolution formulated via sorting rather than a stack.
- **Interview follow-up:** "Why can a `-` asteroid never collide with another `-` asteroid?" Both move left at the same speed, so neither can overtake the other. Only a `+` asteroid (moving right) followed by a `-` asteroid (moving left) can meet head-on; the top of the stack always holds the most recent surviving asteroid, which is the only one an incoming `-` asteroid can immediately encounter.
