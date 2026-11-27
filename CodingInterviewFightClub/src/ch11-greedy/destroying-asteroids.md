# 11.13 Destroying Asteroids

> **Source:** [`src/main/kotlin/greedy/DestroyingAsteroids.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/DestroyingAsteroids.kt)
> **Pattern:** sort and accumulate · **Core page**

## The Problem

Given an initial planet mass `mass` and an array `asteroids` of positive integer masses, the planet may collide with the asteroids in any order. Whenever the planet collides with an asteroid whose mass is less than or equal to the planet's current mass, the asteroid is destroyed and its mass is added to the planet. If an asteroid's mass exceeds the current mass, the planet is destroyed. Determine whether an ordering exists that destroys all asteroids.

- Constraints: up to $10^5$ asteroids; the accumulated mass fits within a 64-bit signed integer (`Long`).

## Examples

```
Example 1:
Input:  mass = 10, asteroids = [3, 9, 19, 5, 21]
Output: true
Explanation:
  Sort asteroids in ascending order: [3, 5, 9, 19, 21].
  - Collide with 3  (3  <= 10): mass becomes 10 + 3  = 13.
  - Collide with 5  (5  <= 13): mass becomes 13 + 5  = 18.
  - Collide with 9  (9  <= 18): mass becomes 18 + 9  = 27.
  - Collide with 19 (19 <= 27): mass becomes 27 + 19 = 46.
  - Collide with 21 (21 <= 46): mass becomes 46 + 21 = 67.
  All asteroids are destroyed, so return true.

Example 2:
Input:  mass = 3, asteroids = [3, 9, 2]
Output: false
Explanation:
  Sort asteroids in ascending order: [2, 3, 9].
  - Collide with 2 (2 <= 3): mass becomes 3 + 2 = 5.
  - Collide with 3 (3 <= 5): mass becomes 5 + 3 = 8.
  - Next asteroid has mass 9 > 8, so the planet is destroyed regardless of order.
  Return false.
```

<figure>
<img src="../figures/ch11_destroying_asteroids.svg" alt="Destroying Asteroids diagram"/>
</figure>

## Intuition: Consume the Smallest Asteroid First

Consider the example with initial planet mass `10` and `asteroids = [3, 9, 19, 5, 21]`. Colliding with `19` immediately destroys the planet, whereas absorbing the lightest asteroids first (`3`, then `5`, then `9`) grows the planet's mass from `10` to `13`, `18`, and `27`, after which both `19` and `21` are absorbed (`27 -> 46 -> 67`). Because every valid collision *strictly increases* the planet's mass, absorbing a smaller asteroid earlier never reduces the planet's ability to destroy heavier ones later.

Exhaustively testing all $n!$ collision permutations over $n$ asteroids is intractable for $n = 10^5$. A standard exchange argument shows that sorting replaces permutation search. Suppose some valid ordering contains an adjacent inversion where a heavier asteroid of mass $a$ precedes a lighter asteroid of mass $b$ (so $a > b$), and let $M$ denote the planet's mass just before colliding with $a$. Because the ordering is valid, $M \ge a > b$, so the planet can safely absorb $b$ first (reaching $M + b > a$) and then absorb $a$ (reaching $M + a + b$), leaving the mass available for all subsequent asteroids unchanged. Repeating this adjacent swap transforms any valid ordering into non-decreasing sorted order without breaking feasibility. In the algorithm, this invariance means sorting `asteroids` once in ascending order and sweeping a single running total `currentMass` is exact: the moment any element satisfies `asteroidMass > currentMass`, no ordering can succeed and the loop returns `false`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Sort `asteroids` in non-decreasing order and accumulate their masses into `currentMass`. Because ascending order minimizes the threshold faced at every step while maximizing absorbed mass from all lighter asteroids, it is universally dominant: all asteroids can be destroyed if and only if ascending order succeeds without encountering `asteroidMass > currentMass`.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Widen `currentMass` to a 64-bit signed integer (`Long` / `long` / `long long` / `i64`) before the loop. With up to $10^5$ asteroids each of mass up to $10^5$, the accumulated mass can reach $10^{10}$, which overflows a 32-bit signed `Int` and causes false failures.

</div>

Tracing `mass = 10`, `asteroids = [3, 9, 19, 5, 21]` after sorting to `[3, 5, 9, 19, 21]` illustrates the monotone mass progression:

| Step | Sorted Asteroid | `currentMass` Before | Check (`asteroid <= currentMass`) | `currentMass` After |
| --- | --- | --- | --- | --- |
| 1 | 3 | 10 | $3 \le 10$ (pass) | 13 |
| 2 | 5 | 13 | $5 \le 13$ (pass) | 18 |
| 3 | 9 | 18 | $9 \le 18$ (pass) | 27 |
| 4 | 19 | 27 | $19 \le 27$ (pass) | 46 |
| 5 | 21 | 46 | $21 \le 46$ (pass) | 67 |

The greedy choice is forced. To maximize future capability, the planet should consume the **smallest** remaining asteroid at every step, because every valid collision strictly increases the planet's mass:

```kotlin
var currentMass = mass.toLong()
asteroids.sort()

for (asteroidMass in asteroids) {
    if (asteroidMass > currentMass) return false     // stuck
    currentMass += asteroidMass                       // eat it
}
return true
```

**Why sorting establishes optimality.** By the [11.0](pattern-primer.md) exchange argument, if any ordering destroys all asteroids, sorting the array in ascending order also succeeds. After $k$ collisions, the ascending order has absorbed the $k$ smallest asteroids, and at each step its remaining unabsorbed threshold is the smallest available. If an ordering contains an inversion where a heavier asteroid precedes a lighter one, swapping them cannot reduce the planet's mass before any later collision and only makes the earlier collision easier. Thus ascending order is the most permissive order; if it fails at some element, every ordering fails.

**Why widen to `Long`?** The accumulated mass can grow by up to $10^5 \times 10^5 = 10^{10}$, which overflows a 32-bit signed `Int`. Promoting `mass` to a 64-bit integer once at the start prevents overflow across all subsequent additions (following the integer-hygiene convention from [1.x](../ch01-binary-search/pattern-primer.md)).

## Approach 1: Exhaustive Permutation Search (Exponential)

Testing all $n!$ collision orders is correct but intractable for $n$ up to $10^5$.

## Approach 2: Sort and Accumulate (Optimal)

```kotlin
class DestroyingAsteroids {
    /**
     * @param mass      starting mass
     * @param asteroids asteroid masses
     * @return          true iff all can be destroyed
     */
    fun asteroidsDestroyed(mass: Int, asteroids: IntArray): Boolean {
        var currentMass = mass.toLong()
        asteroids.sort()

        for (asteroidMass in asteroids) {
            if (asteroidMass > currentMass) return false
            currentMass += asteroidMass
        }
        return true
    }
}
```

```java
import java.util.*;

public class DestroyingAsteroids {
    /**
     * @param mass      starting mass
     * @param asteroids asteroid masses
     * @return          true iff all can be destroyed
     */
    public boolean asteroidsDestroyed(int mass, int[] asteroids) {
        long current = mass;
        Arrays.sort(asteroids);

        for (int a : asteroids) {
            if (a > current) return false;
            current += a;
        }

        return true;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class DestroyingAsteroids {
public:
    /**
     * @param mass      starting mass
     * @param asteroids asteroid masses
     * @return          true iff all can be destroyed
     */
    bool asteroidsDestroyed(int mass, std::vector<int>& asteroids) {
        long long current = mass;
        std::sort(asteroids.begin(), asteroids.end());

        for (int a : asteroids) {
            if (a > current) return false;
            current += a;
        }

        return true;
    }
};
```

```python
def asteroids_destroyed(mass: int, asteroids: list[int]) -> bool:
    """
    @param mass:      starting mass
    @param asteroids: asteroid masses
    @return:          true iff all can be destroyed
    """
    current = mass

    for a in sorted(asteroids):
        if a > current:
            return False
        current += a

    return True
```

```rust
impl Solution {
    /// @param mass      starting mass
    /// @param asteroids asteroid masses
    /// @return          true iff all can be destroyed
    pub fn asteroids_destroyed(mass: i32, mut asteroids: Vec<i32>) -> bool {
        let mut current = mass as i64;
        asteroids.sort_unstable();

        for a in asteroids {
            if a as i64 > current {
                return false;
            }
            current += a as i64;
        }

        true
    }
}
```

## Reading the Code: Execution Mechanics

```kotlin
var currentMass = mass.toLong()
asteroids.sort()
for (asteroidMass in asteroids) {
    if (asteroidMass > currentMass) return false
    currentMass += asteroidMass
}
return true
```

The planet can absorb only asteroids with mass less than or equal to its current mass, and each absorption strictly increases its capacity. Sorting puts the smallest requirement first at every step.

- **`asteroids.sort()` encodes the entire greedy strategy.** Processing elements in non-decreasing order guarantees that at every step the algorithm faces the smallest remaining requirement. By the exchange argument, if any ordering succeeds, ascending order succeeds as well, making ascending order the most permissive schedule.
- **`asteroidMass > currentMass` is the termination test.** If the smallest remaining asteroid exceeds `currentMass`, every remaining asteroid also exceeds `currentMass`, and mass cannot increase without an absorption. Returning `false` immediately is exact.
- **`currentMass += asteroidMass` is the monotone growth rule.** Absorbing an asteroid adds its full mass to `currentMass`. Because mass is monotonically non-decreasing, passing an asteroid raises the threshold for all subsequent elements.
- **Widening with `toLong()` avoids 32-bit overflow.** The cumulative sum can reach $10^5 \times 10^5 = 10^{10}$, exceeding the 32-bit signed integer limit. Widening once before the loop keeps every subsequent addition exact.

For `mass = 10` and `asteroids = [3, 9, 19, 5, 21]`, the sorted sequence is `[3, 5, 9, 19, 21]`. The running mass progresses as `10 -> 13 -> 18 -> 27 -> 46 -> 67`, satisfying `asteroidMass <= currentMass` at each step and returning `true`.

## Dry Run

**Input:** `mass = 10`, `asteroids = [3, 9, 19, 5, 21]`.

```
sorted: [3, 5, 9, 19, 21],  current = 10
3:  3 <= 10 -> current = 13
5:  5 <= 13 -> current = 18
9:  9 <= 18 -> current = 27
19: 19 <= 27 -> current = 46
21: 21 <= 46 -> current = 67

Output: true

Input: mass = 3, asteroids = [3, 9, 2]: sorted [2, 3, 9],  current = 3
2: 2 <= 3 -> current = 5
3: 3 <= 5 -> current = 8
9: 9 > 8  -> return false
```

The second trace illustrates the exchange argument directly: absorbing `2` and `3` yields `8`, which is the maximum mass achievable before confronting `9`. Because no ordering can exceed `8` prior to `9`, failure in ascending order proves that no valid ordering exists.

## Complexity

**Time.** Sorting the $n$ asteroids dominates the single linear scan:

$$
T(n) = O(n \log n)
$$

**Space.** Sorting in place uses constant auxiliary space (excluding the sorting algorithm's internal stack):

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Can Place Flowers** ([11.12](can-place-flowers.md)): another problem whose optimality follows from a local exchange argument.
- **Minimum Time To Make Rope Colorful** (`array/greedy/MinimumTimeToMakeRopeColorful.kt`): an adjacent-conflict greedy problem with weighted removal costs.
- **Interview follow-up:** "Why is ascending order the only order that needs to be tested?" If any ordering succeeds, the ascending ordering succeeds as well, because at every step it faces the smallest remaining threshold while having absorbed all smaller elements. Failure in ascending order is therefore decisive, following the core sorting-as-greedy argument in [11.0](pattern-primer.md).
