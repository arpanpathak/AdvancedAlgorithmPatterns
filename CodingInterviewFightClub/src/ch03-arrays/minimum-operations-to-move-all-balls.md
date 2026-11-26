# 3.50 Minimum Operations To Move All Balls To Each Box

> **Source:** [`src/main/kotlin/array/prefixsum/Minimum NumberofOperationstoMoveAllBallstoEachBox.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/prefixsum/Minimum%20NumberofOperationstoMoveAllBallstoEachBox.kt)
> **Pattern:** two-pass running cost · **Core page**

## The Problem

Given a binary string `boxes` of length $n$, where `boxes[i] == '1'` indicates that box $i$ contains one ball and `boxes[i] == '0'` indicates an empty box, return an integer array `answer` of length $n$ such that `answer[i]` equals the minimum number of adjacent moves required to gather all balls into box $i$.

- Constraints: $n \le 2000$.

## Examples

```
Input:  boxes = "110"   -> Output: [1,1,3]
```

<figure>
<img src="../figures/ch03_minimum_operations_to_move_all_balls.svg" alt="Minimum Operations To Move All Balls To Each Box diagram"/>
</figure>

## Intuition: Prefix and Suffix Running Costs

Computing `answer[i]` directly by summing $|i - j|$ across every box $j$ containing a ball requires $O(n)$ work per target box, resulting in $O(n^2)$ total time. That quadratic baseline repeatedly recomputes nearly identical distance sums for adjacent boxes.

Splitting the absolute-value sum at index $i$ separates the contributions of balls strictly to the left of $i$ from those strictly to the right of $i$:

$$
\text{answer}[i] = \sum_{\substack{j < i \\ \text{boxes}[j] = \text{'1'}}} (i - j) + \sum_{\substack{j > i \\ \text{boxes}[j] = \text{'1'}}} (j - i)
$$

Consider how the left sum evolves as the target index advances from $i$ to $i + 1$. Let `leftCount` denote the cumulative number of balls in `boxes[0..i]` and `leftMoves` denote the cumulative moves required to bring all balls strictly to the left of the current index to that index. After adding `leftMoves` to `result[i]`, box $i$ is incorporated into `leftCount` if `boxes[i] == '1'`. Advancing one position rightward to $i + 1$ increases the travel distance of every ball at or to the left of $i$ by exactly `1`, so the prefix cost updates in $O(1)$ time via `leftMoves += leftCount`. A symmetric right-to-left sweep with `rightCount` and `rightMoves` accumulates the second summation into `result[i]`, completing all $n$ answers in two linear passes.

```kotlin
val n = boxes.length
val result = IntArray(n) { 0 }

var (leftMoves, leftCount) = 0 to 0
for (i in 0 until n) {
    result[i] += leftMoves
    if (boxes[i] == '1') leftCount++
    leftMoves += leftCount
}

var (rightMoves, rightCount) = 0 to 0
for (i in n - 1 downTo 0) {
    result[i] += rightMoves
    if (boxes[i] == '1') rightCount++
    rightMoves += rightCount
}
return result
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Advancing the target index by one box increases the travel distance of every ball already passed by exactly <code>1</code>. Updating <code>moves += count</code> shifts the entire running prefix or suffix distance sum in $O(1)$ time per box, reducing the total complexity from $O(n^2)$ to $O(n)$.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Within each pass, the three statements must execute in strict order: first accumulate <code>result[i] += moves</code> (charging only balls strictly preceding index <code>i</code>), then increment <code>count</code> if <code>boxes[i] == '1'</code>, and finally advance <code>moves += count</code> for the next index. Incrementing <code>count</code> or <code>moves</code> before updating <code>result[i]</code> would falsely charge a ball at box <code>i</code> a distance of <code>1</code> to reach its own box. For an all-zero string or a single box (<code>n = 1</code>), both passes add <code>0</code> to every entry.

</div>

### State Progression Trace

Consider `boxes = "110"`, initialized with `result = [0, 0, 0]`:

| Pass | `i` | `boxes[i]` | `moves` Added to `result[i]` | `result` After Add | `count` After Check | `moves` After Step |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Left -> Right | `0` | `'1'` | `0` | `[0, 0, 0]` | `1` | `1` |
| Left -> Right | `1` | `'1'` | `1` | `[0, 1, 0]` | `2` | `3` |
| Left -> Right | `2` | `'0'` | `3` | `[0, 1, 3]` | `2` | `5` |
| Right -> Left | `2` | `'0'` | `0` | `[0, 1, 3]` | `0` | `0` |
| Right -> Left | `1` | `'1'` | `0` | `[0, 1, 3]` | `1` | `1` |
| Right -> Left | `0` | `'1'` | `1` | `[1, 1, 3]` | `2` | `3` |

## Approach 1: Two-Pass Running Cost (Reference Implementation, Optimal)

```kotlin
class MinimumNumberofOperationstoMoveAllBallstoEachBox {
    /**
     * @param boxes binary string
     * @return      moves per box
     */
    fun minOperations(boxes: String): IntArray {
        val n = boxes.length
        val result = IntArray(n) { 0 }

        var (leftMoves, leftCount) = 0 to 0
        for (i in 0 until n) {
            result[i] += leftMoves
            if (boxes[i] == '1') leftCount++
            leftMoves += leftCount
        }

        var (rightMoves, rightCount) = 0 to 0
        for (i in n - 1 downTo 0) {
            result[i] += rightMoves
            if (boxes[i] == '1') rightCount++
            rightMoves += rightCount
        }
        return result
    }
}
```

```java
public class MinimumOperationsToMoveAllBalls {
    /**
     * @param boxes binary string
     * @return      moves per box
     */
    public int[] minOperations(String boxes) {
        int n = boxes.length();
        int[] result = new int[n];

        int moves = 0, count = 0;
        for (int i = 0; i < n; i++) {
            result[i] += moves;
            if (boxes.charAt(i) == '1') count++;
            moves += count;
        }

        moves = 0;
        count = 0;
        for (int i = n - 1; i >= 0; i--) {
            result[i] += moves;
            if (boxes.charAt(i) == '1') count++;
            moves += count;
        }
        return result;
    }
}
```

```cpp
#include <string>
#include <vector>

class MinimumOperationsToMoveAllBalls {
public:
    /**
     * @param boxes binary string
     * @return      moves per box
     */
    std::vector<int> minOperations(std::string boxes) {
        int n = boxes.size();
        std::vector<int> result(n, 0);

        int moves = 0, count = 0;
        for (int i = 0; i < n; i++) {
            result[i] += moves;
            if (boxes[i] == '1') count++;
            moves += count;
        }

        moves = 0;
        count = 0;
        for (int i = n - 1; i >= 0; i--) {
            result[i] += moves;
            if (boxes[i] == '1') count++;
            moves += count;
        }
        return result;
    }
};
```

```python
def min_operations(boxes: str) -> list[int]:
    """
    @param boxes: binary string
    @return:      moves per box
    """
    n = len(boxes)
    result = [0] * n

    moves = count = 0
    for i in range(n):
        result[i] += moves
        if boxes[i] == "1":
            count += 1
        moves += count

    moves = count = 0
    for i in range(n - 1, -1, -1):
        result[i] += moves
        if boxes[i] == "1":
            count += 1
        moves += count

    return result
```

```rust
impl Solution {
    /// @param boxes binary string
    /// @return      moves per box
    pub fn min_operations(boxes: String) -> Vec<i32> {
        let bytes: Vec<char> = boxes.chars().collect();
        let n = bytes.len();
        let mut result = vec![0; n];

        let (mut moves, mut count) = (0, 0);
        for i in 0..n {
            result[i] += moves;
            if bytes[i] == '1' { count += 1; }
            moves += count;
        }

        let (mut moves, mut count) = (0, 0);
        for i in (0..n).rev() {
            result[i] += moves;
            if bytes[i] == '1' { count += 1; }
            moves += count;
        }
        result
    }
}
```

## Dry Run

**Input:** `boxes = "110"`.

```
left pass: i=0: +0.  count 1.  moves 1.  i=1: +1.  count 2.  moves 3.  i=2: +3.  count 2.
  result [0,1,3].
right pass: i=2: +0.  count 0? boxes[2]='0'.  moves 0.  i=1: +0.  count 1.  moves 1.  i=0: +1.
  result [1,1,3].  Output: [1,1,3] ✓
```

## Complexity

**Time.** Two linear passes over the string compute all prefix and suffix contributions:

$$
T(n) = O(n)
$$

**Space.** The output array occupies $O(n)$ space, while auxiliary scalar state is $O(1)$:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why does `moves += count` accumulate the exact distance?" Advancing one position to the right increases the travel distance of every ball located at or to the left of the current index by exactly one step. Adding `count` to `moves` therefore shifts the entire prefix sum of distances forward by one box in constant time.
