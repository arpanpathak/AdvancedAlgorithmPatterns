# 3.20 Robot Bounded In Circle

> **Source:** [`src/main/kotlin/simulation/RobotBoundedInCircle.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/simulation/RobotBoundedInCircle.kt)
> **Pattern:** direction-state simulation · **Core page**

## The Problem

A robot starts at the origin $(0, 0)$ on an infinite 2D plane facing north. Given a string `instructions` consisting of `'G'` (advance one unit in the current direction), `'L'` (turn $90^\circ$ counterclockwise), and `'R'` (turn $90^\circ$ clockwise), determine whether the robot remains confined within some circle of finite radius when the instruction sequence is repeated indefinitely.

- Constraints: $1 \le |\text{instructions}| \le 100$.

## Examples

```
Example 1
Input:  instructions = "GGLLGG"
Output: true
Explanation: The robot walks from (0, 0) north to (0, 2), turns 180 degrees to face south,
  and walks back to (0, 0). Returning to the origin after one cycle bounds the path within radius 2.

Example 2
Input:  instructions = "GG"
Output: false
Explanation: After one cycle the robot stands at (0, 2) still facing north.
  Every repetition shifts its position by (0, +2), so it diverges to infinity.

Example 3
Input:  instructions = "GL"
Output: true
Explanation: One cycle ends at (0, 1) facing west. Repeating four times traces a unit square
  (0, 0) -> (0, 1) -> (-1, 1) -> (-1, 0) -> (0, 0), returning to the origin facing north.
```

<figure>
<img src="../figures/ch03_robot_bounded_in_circle.svg" alt="Robot Bounded In Circle diagram"/>
</figure>

## Intuition: Single-Cycle Displacement and Heading Analysis

Trace a single pass of the three examples starting from $(0, 0)$ facing north. On `"GGLLGG"`, the robot advances two units north to $(0, 2)$, turns $180^\circ$ to face south, and walks two units back to $(0, 0)$; because it finishes at the origin, repeating the string forever keeps it inside the same closed loop. On `"GL"`, one pass moves the robot to $(0, 1)$ facing west ($90^\circ$ counterclockwise from north); the second pass rotates that same one-unit step westward to $(-1, 1)$ facing south, the third walks south to $(-1, 0)$ facing east, and the fourth walks east back to $(0, 0)$ facing north, closing a $1 \times 1$ square. On `"GG"`, one pass finishes at $(0, 2)$ still facing north, so every subsequent pass adds another $(0, 2)$ in the same direction and the robot drifts to infinity.

Simulating the robot over an arbitrary number of repetitions cannot prove unboundedness because no fixed iteration cutoff distinguishes a wide closed orbit from an infinite drift unless a mathematical bound on the cycle period is established. A brute-force simulation that halts after an arbitrary number of steps risks misclassifying paths, while even a four-cycle simulation performs four times as much work as necessary.

The underlying geometric structure is that executing one full pass of `instructions` applies a deterministic rigid motion to the plane: a net displacement vector $\vec{v} = (\Delta x, \Delta y)$ (where $\Delta x$ and $\Delta y$ are the final horizontal and vertical offsets from the origin) followed by a net heading rotation $\theta \in \{0^\circ, 90^\circ, 180^\circ, 270^\circ\}$ relative to north. Because the instruction sequence repeats identically, every subsequent cycle applies the same displacement $\vec{v}$ rotated by the accumulated heading. Rather than simulating multiple repetitions, the algorithm executes a single cycle and tests whether the final state satisfies `(x == 0 && y == 0) || (dir != 0)`:

```kotlin
var (x, y) = 0 to 0
var dir = 0                                   // 0=N, 1=E, 2=S, 3=W
val directions = listOf(0 to 1, 1 to 0, 0 to -1, -1 to 0)

for (c in instructions) when (c) {
    'G' -> { x += directions[dir].first; y += directions[dir].second }
    'L' -> dir = (dir + 3) % 4
    'R' -> dir = (dir + 1) % 4
}

return (x == 0 && y == 0) || (dir != 0)
```

<div class="callout keyidea">
<span class="label">Key idea</span>

An infinitely repeated trajectory is bounded if and only if, after one cycle, either the robot returns to the origin <code>(x == 0 &amp;&amp; y == 0)</code> or its heading has changed from north <code>(dir != 0)</code>. Every non-zero multiple of $90^\circ$ cancels the net displacement within at most four cycles.

</div>

**Necessity and sufficiency of the single-cycle condition.** Three exhaustive cases govern repeated execution. First, if the robot returns to $(0, 0)$ after one cycle, every subsequent cycle begins at the origin (possibly rotated), so the trajectory stays bounded within the maximum distance reached during one cycle. Second, if the robot ends facing any direction other than north (`dir != 0`), its net rotation per cycle is $\theta \in \{90^\circ, 180^\circ, 270^\circ\}$. Let $R$ denote the corresponding $2 \times 2$ rotation matrix for $\theta$. Under a $180^\circ$ rotation, $R\vec{v} = -\vec{v}$, so the cumulative displacement after two cycles is $\vec{v} + (-\vec{v}) = \vec{0}$. Under a $90^\circ$ or $270^\circ$ rotation, the four consecutive cycle displacements $\vec{v}, R\vec{v}, R^2\vec{v}, R^3\vec{v}$ form two opposing pairs ($\vec{v} + R^2\vec{v} = \vec{0}$ and $R\vec{v} + R^3\vec{v} = \vec{0}$), returning the robot to $(0, 0)$ facing north after four cycles. In both rotated cases, checking `dir != 0` after one cycle suffices to confirm a closed orbit without simulating further cycles. Third, if the robot ends facing north (`dir == 0`) at a nonzero position $(\Delta x, \Delta y) \neq (0, 0)$, then after $k$ completed cycles its position is $(k\Delta x, k\Delta y)$, whose Euclidean distance $k\sqrt{\Delta x^2 + \Delta y^2}$ diverges as $k \to \infty$, so both clauses of `(x == 0 && y == 0) || (dir != 0)` evaluate to `false`.

**Encoding directions as an indexed table.** Representing north, east, south, and west as unit vectors in clockwise order reduces right turns to `(dir + 1) % 4`, left turns to `(dir + 3) % 4`, and forward steps to a single vector addition, following the directions-as-data idiom in [6.x](../ch06-graphs/pattern-primer.md).

<div class="callout warn">
<span class="label">Boundary Condition</span>

Computing a counterclockwise turn as <code>(dir - 1) % 4</code> produces <code>-1</code> when <code>dir == 0</code> in Kotlin, Java, and C++, causing an out-of-bounds array access. Adding <code>3</code> before taking modulo <code>4</code> (<code>(dir + 3) % 4</code>) keeps the heading index strictly inside <code>0..3</code> across all languages. Also note that an instruction string with no <code>'G'</code> commands (such as <code>"LLLL"</code>) ends at <code>(0, 0)</code> with <code>dir == 0</code> and is correctly classified as bounded by the origin clause.

</div>

Tracing the state transitions on `instructions = "GGL"` illustrates a path that does not close in one cycle yet is guaranteed to return to the origin after four cycles:

| Step | Command | Heading before | Heading after | Position `(x, y)` |
| :---: | :---: | :---: | :---: | :---: |
| init | - | `0` (N) | `0` (N) | `(0, 0)` |
| `1` | `'G'` | `0` (N) | `0` (N) | `(0, 1)` |
| `2` | `'G'` | `0` (N) | `0` (N) | `(0, 2)` |
| `3` | `'L'` | `0` (N) | `3` (W) | `(0, 2)` |

After one cycle, `(x, y) = (0, 2)` and `dir = 3 != 0`, so the predicate returns `true`. Over cycles 2 through 4, the robot traverses `(-2, 0)`, `(0, -2)`, and `(2, 0)`, closing a $2 \times 2$ square at `(0, 0)`.

## Approach 1: Four-Cycle Simulation

Simulating four consecutive repetitions of `instructions` and checking whether the robot returns to $(0, 0)$ is correct because every bounded trajectory returns to the origin within at most four cycles. However, it performs four times as much work as the single-cycle heading test.

## Approach 2: Single-Cycle Heading Test (Reference Implementation, Optimal)

```kotlin
class RobotBoundedInCircle {
    /**
     * @param instructions G/L/R commands
     * @return            true iff the path is bounded
     */
    fun isRobotBounded(instructions: String): Boolean {
        var (x, y) = 0 to 0
        var dir = 0
        val directions = listOf(0 to 1, 1 to 0, 0 to -1, -1 to 0)   // N E S W

        for (c in instructions) when (c) {
            'G' -> { x += directions[dir].first; y += directions[dir].second }
            'L' -> dir = (dir + 3) % 4
            'R' -> dir = (dir + 1) % 4
        }

        return (x == 0 && y == 0) || (dir != 0)
    }
}
```

```java
public class RobotBoundedInCircle {
    /**
     * @param instructions G/L/R commands
     * @return            true iff the path is bounded
     */
    public boolean isRobotBounded(String instructions) {
        int x = 0, y = 0, dir = 0;                       // 0=N 1=E 2=S 3=W
        int[][] dirs = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};

        for (char c : instructions.toCharArray()) {
            if (c == 'G') { x += dirs[dir][0]; y += dirs[dir][1]; }
            else if (c == 'L') dir = (dir + 3) % 4;
            else dir = (dir + 1) % 4;
        }

        return (x == 0 && y == 0) || dir != 0;
    }
}
```

```cpp
#include <string>

class RobotBoundedInCircle {
public:
    /**
     * @param instructions G/L/R commands
     * @return            true iff the path is bounded
     */
    bool isRobotBounded(std::string instructions) {
        int x = 0, y = 0, dir = 0;                       // 0=N 1=E 2=S 3=W
        int dirs[4][2] = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};

        for (char c : instructions) {
            if (c == 'G') { x += dirs[dir][0]; y += dirs[dir][1]; }
            else if (c == 'L') dir = (dir + 3) % 4;
            else dir = (dir + 1) % 4;
        }

        return (x == 0 && y == 0) || dir != 0;
    }
};
```

```python
def is_robot_bounded(instructions: str) -> bool:
    """
    @param instructions: G/L/R commands
    @return:             true iff the path is bounded
    """
    x = y = 0
    dir = 0                                  # 0=N 1=E 2=S 3=W
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]

    for c in instructions:
        if c == "G":
            x += dirs[dir][0]
            y += dirs[dir][1]
        elif c == "L":
            dir = (dir + 3) % 4
        else:
            dir = (dir + 1) % 4

    return (x == 0 and y == 0) or dir != 0
```

```rust
impl Solution {
    /// @param instructions G/L/R commands
    /// @return            true iff the path is bounded
    pub fn is_robot_bounded(instructions: String) -> bool {
        let dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)];
        let (mut x, mut y) = (0i32, 0i32);
        let mut dir = 0usize;                 // 0=N 1=E 2=S 3=W

        for c in instructions.chars() {
            match c {
                'G' => { x += dirs[dir].0; y += dirs[dir].1; }
                'L' => dir = (dir + 3) % 4,
                _ => dir = (dir + 1) % 4,
            }
        }

        (x == 0 && y == 0) || dir != 0
    }
}
```

## Dry Run

**Input:** `instructions = "GL"`.

```
x=0,y=0,dir=0(N)
'G': move N -> (0,1).  dir=0
'L': dir = (0+3)%4 = 3 (W)

End: x=0,y=1, dir=3 != 0 -> true ✓

Cycle 2: from (0,1) facing W: 'G' -> (-1,1).  'L' -> dir=2 (S)
Cycle 3: 'G' -> (-1,0).  'L' -> dir=1 (E)
Cycle 4: 'G' -> (0,0).  'L' -> dir=0 (N).  Back to origin!
```

The heading check captures boundedness even when one cycle does not close the loop. After `"GL"`, the robot stands at $(0, 1)$ facing west (`dir = 3`), so the next three cycles rotate the displacement through $(-1, 0)$, $(0, -1)$, and $(1, 0)$, summing to $(0, 0)$. In contrast, `"GG"` terminates at $(0, 2)$ facing north (`dir = 0`), violating both conditions and returning `false`.

## Complexity

**Time.** Let $n = |\text{instructions}|$ denote the length of the instruction string. The loop executes one pass over the string with $O(1)$ arithmetic per character:

$$
T(n) = O(n)
$$

Each command updates either the `(x, y)` coordinates or the heading index `dir` in constant time.

**Space.** Only constant scalar state (`x`, `y`, `dir`, and the four-entry direction table) is stored:

$$
S(n) = O(1)
$$

No history of visited coordinates is retained.

## Variants and Follow-Ups

- **Design Circular Robot** (`simulation/`): extends directional state simulation on a grid.
- **Interview follow-up:** "Why does ending with a non-north heading guarantee boundedness?" Any nonzero multiple of $90^\circ$ rotates the cycle displacement vector at each repetition: a $180^\circ$ rotation cancels after two cycles, and a $90^\circ$ or $270^\circ$ rotation cancels after four cycles. A trajectory diverges if and only if the robot faces north after one cycle with a nonzero net displacement (`(x != 0 || y != 0) && dir == 0`).
