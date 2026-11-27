# 11.23 Count Collisions On A Road

> **Source**: [`src/main/kotlin/simulation/CountCollisionsOnARoad.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/simulation/CountCollisionsOnARoad.kt) (canonical greedy formulation)
> **Pattern**: directional sweep · **Core page**

## The Problem

There are `n` cars placed from left to right (indices `0` to `n - 1`) on an infinitely long one-lane road. All moving cars travel at the same constant speed. Each car is described by a character in `directions`: `'L'` (moving left), `'R'` (moving right), or `'S'` (stationary). When two moving cars collide head-on, both stop and remain stationary at that point (adding `2` to the collision count); when a moving car hits a stationary car, it stops and remains stationary (adding `1` to the collision count). Return the **total number of collisions** that occur on the road.

- Constraints: $1 \le n \le 10^5$; `directions[i]` is `'L'`, `'R'`, or `'S'`.

## Examples

```
Example 1:
Input:  directions = "RLRSLL"
Output: 5
Explanation:
  - Cars 0 ('R') and 1 ('L') collide head-on -> +2 collisions (both become stationary).
  - Car 2 ('R') hits stationary car 3 ('S') -> +1 collision (car 2 stops).
  - Car 4 ('L') hits the stationary car 3 -> +1 collision (car 4 stops).
  - Car 5 ('L') hits the stationary car 4 -> +1 collision (car 5 stops).
  Total collisions = 2 + 1 + 1 + 1 = 5.

Example 2:
Input:  directions = "LLRR"
Output: 0
Explanation:
  Cars 0 and 1 move left with no vehicles ahead of them, and cars 2 and 3 move right with
  no vehicles ahead of them. No cars ever meet, so total collisions = 0.

Example 3:
Input:  directions = "SSR"
Output: 0
Explanation:
  Cars 0 and 1 are stationary, and car 2 moves right away from them into open road.
  No collisions occur, so the output is 0.
```

<figure>
<img src="../figures/ch11_count_collisions_on_a_road.svg" alt="Count Collisions On A Road diagram"/>
</figure>

## Intuition: exclude escaping boundaries, then count moving cars in the interior

Consider `directions = "RLRSLL"`. The leftmost `'R'` and its neighbor `'L'` collide head-on (adding `2` collisions and forming a stationary wreck), the next `'R'` hits the `'S'` at index `3` (adding `1`), and the final two `'L'` cars drive into that stationary pile (adding `1` each), yielding `5` collisions in total. Every moving car (`'R'` or `'L'`) contributed `1` while the stationary `'S'` contributed `0`. By contrast, in `"LLRR"`, the two leading `'L'` cars drive off to the left forever and the two trailing `'R'` cars drive off to the right forever, producing `0` collisions.

Simulating individual collisions over time or using a stack to track cascading right-moving chains performs unnecessary bookkeeping on collision order and intermediate timestamps. The final collision total depends *only* on which of the $n$ cars can escape to infinity without meeting another vehicle.

Let `left` denote the index of the first car other than a leading `'L'`, and let `right` denote the index of the last car other than a trailing `'R'`. Leading `'L'` cars before `left` face an unobstructed left half-line and drive away forever, and trailing `'R'` cars after `right` face an unobstructed right half-line and drive away forever. After trimming both escaping boundaries, the remaining interior `[left, right]` begins with `'R'` or `'S'` and ends with `'L'` or `'S'`. Every `'R'` car inside `[left, right]` must eventually encounter either an `'S'` car or an `'L'` car ahead of it; symmetrically, every `'L'` car inside `[left, right]` must encounter either an `'S'` car or an `'R'` car behind it. Whenever two moving cars collide head-on, both stop and add 2 (1 per moving car); whenever a moving car strikes a stationary car, it stops and adds 1. Consequently, every moving car at index $i$ inside `[left, right]` contributes exact weight 1 to the total, while stationary `'S'` cars contribute 0:

$$
\text{collisions} = \bigl|\{\, i \in [\text{left}, \text{right}] \mid \text{directions}[i] \ne \text{'S'} \,\}\bigr|
$$

In the algorithm, two inward pointer scans advance `left` past leading `'L'` cars and retreat `right` past trailing `'R'` cars, after which a single pass over `[left, right]` increments `collisions` for every character other than `'S'`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Strip all leading `'L'` characters (`left` pointer) and all trailing `'R'` characters (`right` pointer). Every moving car (`'L'` or `'R'`) remaining in the interior `[left, right]` is guaranteed to collide and stop, contributing exactly 1 to the answer; stationary `'S'` cars contribute 0.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Check the empty-interior boundary condition after stripping: if `left >= right`, then either all vehicles escaped (for example, `"LLRR"` yields `left = 2, right = 1`) or at most one car remains (a single `'S'` cannot collide with itself), so the answer is `0`.

</div>

Tracing `directions = "LLRLRSLLRR"` (length 10) illustrates boundary elimination followed by interior counting:

| Phase / Index | Character(s) | Pointer / Range | Classification | Collision Contribution | Running Total |
| --- | --- | --- | --- | --- | --- |
| Left trim (0..1) | `'L'`, `'L'` | `left` advances `0 -> 2` | Escaping left | 0 | 0 |
| Right trim (8..9) | `'R'`, `'R'` | `right` retreats `9 -> 7` | Escaping right | 0 | 0 |
| Interior index 2 | `'R'` | `i = 2` in `[2, 7]` | Moving interior car | +1 | 1 |
| Interior index 3 | `'L'` | `i = 3` in `[2, 7]` | Moving interior car | +1 | 2 |
| Interior index 4 | `'R'` | `i = 4` in `[2, 7]` | Moving interior car | +1 | 3 |
| Interior index 5 | `'S'` | `i = 5` in `[2, 7]` | Stationary obstacle | 0 | 3 |
| Interior index 6 | `'L'` | `i = 6` in `[2, 7]` | Moving interior car | +1 | 4 |
| Interior index 7 | `'L'` | `i = 7` in `[2, 7]` | Moving interior car | +1 | 5 |

Leading `'L'` cars drive off to the left without ever encountering another vehicle, and trailing `'R'` cars drive off to the right without encountering any obstacle. Every moving car (`'L'` or `'R'`) inside the remaining interior segment `[left, right]` must eventually collide with an opposing or stationary vehicle:

```kotlin
// Skip leading 'L's and trailing 'R's; every moving car between them collides.
var left = 0
while (left < n && directions[left] == 'L') left++
var right = n - 1
while (right >= 0 && directions[right] == 'R') right--

if (left >= right) return 0
return (left..right).count { directions[it] != 'S' }
```

**Why do leading `'L'` and trailing `'R'` cars escape while all interior moving cars collide?** A leading `'L'` has no car to its left, and a trailing `'R'` has no car to its right, so neither can collide. After stripping both boundaries, `directions[left]` is either `'R'` or `'S'`, and `directions[right]` is either `'L'` or `'S'`. Consequently, every `'R'` in `[left, right]` faces either a `'S'` or an `'L'` ahead of it, and every `'L'` in `[left, right]` faces either a `'S'` or an `'R'` behind it. Once any collision creates a stationary obstacle, every moving car directed toward it piles into the stopped segment, contributing exactly 1 collision per moving car (`'R'` or `'L'`). Stationary `'S'` cars never initiate motion and contribute 0. This is the [11.0](pattern-primer.md) boundary-scan greedy pattern.

## Approach 1: Boundary exclusion (canonical, optimal)

```kotlin
class CountCollisionsOnARoad {
    /**
     * @param directions car directions (R, L, S)
     * @return           number of colliding cars
     */
    fun countCollisions(directions: String): Int {
        val n = directions.length

        var left = 0
        while (left < n && directions[left] == 'L') left++    // leading Ls escape

        var right = n - 1
        while (right >= 0 && directions[right] == 'R') right--  // trailing Rs escape

        if (left >= right) return 0

        var collisions = 0
        for (i in left..right) {
            if (directions[i] != 'S') collisions++
        }
        return collisions
    }
}
```

```java
public class CountCollisionsOnARoad {
    /**
     * @param directions car directions (R, L, S)
     * @return           number of colliding cars
     */
    public int countCollisions(String directions) {
        int n = directions.length();

        int left = 0;

        while (left < n && directions.charAt(left) == 'L') left++;

        int right = n - 1;

        while (right >= 0 && directions.charAt(right) == 'R') right--;

        if (left > right) return 0;

        int collisions = 0;

        for (int i = left; i <= right; i++) {
            if (directions.charAt(i) != 'S') collisions++;
        }

        return collisions;
    }
}
```

```cpp
#include <string>

class CountCollisionsOnARoad {
public:
    /**
     * @param directions car directions (R, L, S)
     * @return           number of colliding cars
     */
    int countCollisions(std::string directions) {
        int n = directions.size();

        int left = 0;

        while (left < n && directions[left] == 'L') left++;

        int right = n - 1;

        while (right >= 0 && directions[right] == 'R') right--;

        if (left > right) return 0;

        int collisions = 0;

        for (int i = left; i <= right; i++) {
            if (directions[i] != 'S') collisions++;
        }

        return collisions;
    }
};
```

```python
def count_collisions(directions: str) -> int:
    """
    @param directions: car directions (R, L, S)
    @return:           number of colliding cars
    """
    n = len(directions)

    left = 0

    while left < n and directions[left] == "L":
        left += 1

    right = n - 1

    while right >= 0 and directions[right] == "R":
        right -= 1

    if left > right:
        return 0

    return sum(1 for i in range(left, right + 1) if directions[i] != "S")
```

```rust
impl Solution {
    /// @param directions car directions (R, L, S)
    /// @return           number of colliding cars
    pub fn count_collisions(directions: String) -> i32 {
        directions
            .trim_start_matches('L')
            .trim_end_matches('R')
            .bytes()
            .filter(|&b| b != b'S')
            .count() as i32
    }
}
```

## Dry run

**Input:** `directions = "RLRSLL"`.

```
left: first char is 'R' -> left = 0.
right: last char is 'L' -> right = 5.
interior [0, 5]: non-'S' cars are R, L, R, L, L -> count = 5.
Output: 5  (index 0 'R' hits index 1 'L' for 2; index 2 'R' hits index 3 'S' for 1;
            index 4 'L' and index 5 'L' hit the stationary pile for 2; total = 5)

Input: "LLRR": left skips 2 'L's -> left = 2. right skips 2 'R's -> right = 1. left > right -> 0
```

## Complexity

**Time.** Two boundary scans and one interior scan over the $n$ characters of `directions`:

$$
T(n) = O(n)
$$

**Space.** Constant auxiliary variables:

$$
S(n) = O(1)
$$

## Variants & follow-ups

- **Asteroid Collision** ([8.13](../ch08-stacks/asteroid-collision.md)): the stack-based directional collision problem where relative magnitudes determine survival.
- **Interview follow-up:** "Why does each moving car in `[left, right]` contribute exactly 1 to the total?" A head-on `'R'`-`'L'` impact adds 2 collisions (1 per moving car), and a moving car hitting a stationary car adds 1 collision (for the moving car alone). In both cases, every moving car that stops contributes exactly 1, whereas `'S'` cars are already stationary and contribute 0.
