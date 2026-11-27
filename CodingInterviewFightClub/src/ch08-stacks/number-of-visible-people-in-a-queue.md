# Number of Visible People in a Queue

> **Source:** [`src/main/kotlin/stack/NumberOfVisiblePeopleInAQueue.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/NumberOfVisiblePeopleInAQueue.kt)
> **Pattern:** right-to-left monotonic decreasing stack · **Core page**

## The Problem

Given an array `heights` of $n$ **distinct** positive integers representing people standing in a queue from left to right (indices $0$ through $n - 1$), person $i$ can see person $j$ ($i < j$) if and only if every person strictly between them is shorter than both $i$ and $j$:

$$
\max_{i < k < j} \text{heights}[k] < \min(\text{heights}[i], \text{heights}[j])
$$

Return an array `answer` of length $n$ where `answer[i]` is the number of people person $i$ can see to their right in the queue.

- Constraints: $1 \le n \le 10^5$; $1 \le \text{heights}[i] \le 10^5$; all elements of `heights` are distinct.

## Examples

```
Input:  heights = [10, 6, 8, 5, 11, 9]
Output: [3, 1, 2, 1, 1, 0]
Explanation:
  Index 0 (10) sees indices 1 (6), 2 (8), 4 (11) -> 3.
  Index 1 (6)  sees index 2 (8)                  -> 1.
  Index 2 (8)  sees indices 3 (5), 4 (11)        -> 2.
  Index 3 (5)  sees index 4 (11)                 -> 1.
  Index 4 (11) sees index 5 (9)                  -> 1.
  Index 5 (9)  sees nobody to the right          -> 0.

Input:  heights = [5, 1, 2, 3, 10]
Output: [4, 1, 1, 1, 0]
Explanation: Person 0 (height 5) sees all four people to the right (1, 2, 3, 10).
```

<figure>
<img src="../figures/ch08_number_of_visible_people_in_a_queue.svg" alt="Number of Visible People in a Queue diagram"/>
</figure>

## Intuition: Right-to-Left Visibility Horizon as a Decreasing Stack

Consider `heights = [10, 6, 8, 5, 11, 9]` scanned from right to left. When standing at index `0` (height `10`), the people to the right who are still unobstructed form a strictly increasing sequence from left to right: `[6, 8, 11]`. Person `10` looks over `6` (count `1`), looks over `8` (count `2`), and finally hits `11` (count `3`), which blocks everything beyond it (such as `9`).

Now observe what happens for anyone standing further left (at index `< 0`): because person `0` has height `10`, both `6` and `8` are permanently hidden behind `10` and can never be seen again. Popping `6` and `8` from the stack and pushing `10` maintains the exact visible horizon for all indices to the left.

### Why Baseline Approaches Fail

For each person $i$, scanning rightward while maintaining `maxBetween` and counting every $j > i$ with `heights[j] > maxBetween` (stopping once `heights[j] > heights[i]`) takes $O(n)$ per person in the worst case. On a decreasing prefix followed by a tall element, or a strictly increasing array such as `[100, 1, 2, ..., n - 1]`, the nested scan requires $\Theta(n^2)$ comparisons, which times out for $n = 10^5$.

### Structural Invariant

Scan $i$ from $n - 1$ down to $0$, maintaining a stack $S$ of heights stored in **strictly decreasing order from bottom to top** (so the smallest height sits at `stack.last()`). Before processing person $i$, $S$ holds the exact suffix-left-to-right maxima visible from position $i + 1$ onward:

1. **Shorter Visible People:** While $S$ is non-empty and `heights[i] > S.top()`, person $i$ can see the person at `S.top()` because every person between them was already popped (hence shorter than `S.top()` and shorter than `heights[i]`). Popping `S.top()` increments `answer[i]` by `1` and permanently removes a person now occluded by `heights[i]` for all indices $< i$.
2. **First Taller Blocker:** After the `while` loop terminates, if $S$ is still non-empty, `S.top() > heights[i]`, so person $i$ sees this single taller person as well (incrementing `answer[i]` by `1`), and cannot see anyone deeper in $S$.
3. **Push:** Pushing `heights[i]` onto $S$ restores the strictly decreasing invariant.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every person shorter than `heights[i]` who is visible to person $i$ is simultaneously blocked by person $i$ from everyone to the left. Counting and popping them in one `while` loop charges each visibility event to a unique stack pop, guaranteeing $O(n)$ total work.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Do not forget the post-loop check `if (stack.isNotEmpty()) answer[i]++`. Person $i$ still sees the first taller person blocking their line of sight, even though that taller person stays on the stack because they remain visible to taller people further left.

</div>

### Intermediate State Progression

Tracing `heights = [10, 6, 8, 5, 11, 9]` from right to left (stack shown bottom to top):

| Index `i` | `heights[i]` | Popped (Shorter Visible) | Taller Blocker Remaining? | `answer[i]` | Stack After Push |
|---|---|---|---|---|---|
| `5` | `9` | None | No | `0` | `[9]` |
| `4` | `11` | `9` (1) | No | `1` | `[11]` |
| `3` | `5` | None | Yes (`11`) | `1` | `[11, 5]` |
| `2` | `8` | `5` (1) | Yes (`11`) | `2` | `[11, 8]` |
| `1` | `6` | None | Yes (`8`) | `1` | `[11, 8, 6]` |
| `0` | `10` | `6`, `8` (2) | Yes (`11`) | `3` | `[11, 10]` |

## Approach 1: Pairwise Rightward Line-of-Sight Scan ($O(n^2)$)

For every index $i$, iterate $j$ from $i + 1$ to $n - 1$ tracking `tallestBetween`. Whenever `heights[j] > tallestBetween`, increment `answer[i]` and update `tallestBetween = heights[j]`; break as soon as `heights[j] > heights[i]`. This takes $O(n^2)$ time in the worst case.

## Approach 2: Right-to-Left Monotonic Decreasing Stack (Reference Implementation, Optimal)

```kotlin
class NumberOfVisiblePeopleInAQueue {
    fun canSeePersonsCount(heights: IntArray): IntArray {
        val n = heights.size
        val answer = IntArray(n)
        val stack = ArrayDeque<Int>()

        for (i in n - 1 downTo 0) {
            // Pop elements from the stack that are shorter than the current person
            while (stack.isNotEmpty() && heights[i] > stack.last()) {
                stack.removeLast()
                answer[i]++
            }
            // If the stack is not empty, the current person can see one more person (the taller one)
            if (stack.isNotEmpty()) {
                answer[i]++
            }
            // Push the current person's height onto the stack
            stack.addLast(heights[i])
        }

        return answer
    }
}
```

```java
import java.util.ArrayDeque;
import java.util.Deque;

public class NumberOfVisiblePeopleInAQueue {
    public int[] canSeePersonsCount(int[] heights) {
        int n = heights.length;
        int[] answer = new int[n];
        Deque<Integer> stack = new ArrayDeque<>();

        for (int i = n - 1; i >= 0; i--) {
            int visible = 0;

            while (!stack.isEmpty() && heights[i] > stack.peek()) {
                stack.pop();
                visible++;
            }
            if (!stack.isEmpty()) {
                visible++;
            }
            answer[i] = visible;
            stack.push(heights[i]);
        }

        return answer;
    }
}
```

```cpp
#include <vector>

class NumberOfVisiblePeopleInAQueue {
public:
    std::vector<int> canSeePersonsCount(const std::vector<int>& heights) {
        int n = static_cast<int>(heights.size());
        std::vector<int> answer(n, 0);
        std::vector<int> stack;
        stack.reserve(n);

        for (int i = n - 1; i >= 0; --i) {
            int visible = 0;

            while (!stack.empty() && heights[i] > stack.back()) {
                stack.pop_back();
                ++visible;
            }
            if (!stack.empty()) {
                ++visible;
            }
            answer[i] = visible;
            stack.push_back(heights[i]);
        }

        return answer;
    }
};
```

```python
def can_see_persons_count(heights: list[int]) -> list[int]:
    n = len(heights)
    answer = [0] * n
    stack: list[int] = []

    for i in range(n - 1, -1, -1):
        visible = 0

        while stack and heights[i] > stack[-1]:
            stack.pop()
            visible += 1
        if stack:
            visible += 1
        answer[i] = visible
        stack.append(heights[i])

    return answer
```

```rust
impl Solution {
    pub fn can_see_persons_count(heights: Vec<i32>) -> Vec<i32> {
        let n = heights.len();
        let mut answer = vec![0; n];
        let mut stack: Vec<i32> = Vec::with_capacity(n);

        for i in (0..n).rev() {
            let h = heights[i];
            let mut visible = 0;

            while stack.last().is_some_and(|&top| h > top) {
                stack.pop();
                visible += 1;
            }

            if !stack.is_empty() {
                visible += 1;
            }

            answer[i] = visible;
            stack.push(h);
        }

        answer
    }
}
```

## Dry Run

**Input:** `heights = [10, 6, 8, 5, 11, 9]`.

```
i=5 (h=9):  pop=[]      | stack empty -> +0 | ans[5]=0 | stack=[9]
i=4 (h=11): pop=[9]     | stack empty -> +0 | ans[4]=1 | stack=[11]
i=3 (h=5):  pop=[]      | top=11      -> +1 | ans[3]=1 | stack=[11, 5]
i=2 (h=8):  pop=[5]     | top=11      -> +1 | ans[2]=2 | stack=[11, 8]
i=1 (h=6):  pop=[]      | top=8       -> +1 | ans[1]=1 | stack=[11, 8, 6]
i=0 (h=10): pop=[6, 8]  | top=11      -> +1 | ans[0]=3 | stack=[11, 10]
return [3, 1, 2, 1, 1, 0]
```

## Complexity

**Time.** Each of the $n$ heights is pushed onto the stack once and popped at most once, so the `while` loop executes at most $n$ pops across the entire scan:

$$
T(n) = O(n)
$$

**Space.** The monotonic stack holds at most $n$ heights (worst case when `heights` is strictly increasing from left to right):

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Buildings With an Ocean View** ([buildings-with-an-ocean-view.md](buildings-with-an-ocean-view.md)): tracks only the suffix maximum from right to left to identify indices with no taller building to their right.
- **Daily Temperatures** ([daily-temperatures.md](daily-temperatures.md)): finds the distance to the first strictly taller element to the right using the same monotonic decreasing stack.
- **Equal Heights Variant:** If duplicate heights are permitted and an equal-height person blocks sightlines beyond them, change the `while` condition to `heights[i] > stack.last()` so equal-height people are not popped before counting them as the single blocking person (or pop equal heights after counting them once so they do not double-block).
