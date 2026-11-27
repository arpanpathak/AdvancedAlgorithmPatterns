# 7.12 Find Score Of An Array After Marking All Elements

> **Source:** [`src/main/kotlin/heap/FindScoreOfAnArrayAfterMarkingAllElements.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/heap/FindScoreOfAnArrayAfterMarkingAllElements.kt)
> **Pattern:** min-heap with lazy skip · **Core page**

## The Problem

Given a 0-indexed array `nums` of $n$ positive integers, initialize `score = 0` with all indices unmarked and repeat the following step until every element in `nums` is marked: select the **smallest unmarked** element (breaking ties by **smallest index** `i`), add `nums[i]` to `score`, and mark index `i` together with its immediate neighbors `i - 1` and `i + 1` (whenever those indices lie within `0..n - 1`; marking an already-marked neighbor has no additional effect). Return the final `score` as a 64-bit signed integer.

- Constraints: $1 \le n \le 10^5$; $1 \le \text{nums}[i] \le 10^6$; the resulting score fits in a 64-bit signed integer (`Long`).

## Examples

**Example 1:**
```
Input:  nums = [2, 1, 3, 4, 5, 2]
Output: 7
```
**Explanation:**
- Step 1: the smallest unmarked element is `1` at index `1`; add `1` (`score = 1`) and mark indices `{0, 1, 2}`. Unmarked elements remaining: `nums[3] = 4, nums[4] = 5, nums[5] = 2`.
- Step 2: the smallest unmarked element is `2` at index `5`; add `2` (`score = 3`) and mark indices `{4, 5}` (index `6` is out of bounds). Unmarked element remaining: `nums[3] = 4`.
- Step 3: select `4` at index `3`; add `4` (`score = 7`) and mark `{2, 3, 4}`. All indices are now marked, returning `7`.

**Example 2:**
```
Input:  nums = [2, 3, 5, 1, 3, 2]
Output: 5
```
**Explanation:**
- Step 1: the smallest unmarked element is `1` at index `3`; add `1` (`score = 1`) and mark `{2, 3, 4}`. Unmarked elements remaining: `nums[0] = 2, nums[1] = 3, nums[5] = 2`.
- Step 2: indices `0` and `5` tie for the smallest unmarked value `2`; breaking the tie by smallest index selects index `0`, adds `2` (`score = 3`), and marks `{0, 1}`.
- Step 3: only index `5` (`value = 2`) remains unmarked; add `2` (`score = 5`) and mark `{4, 5}`. All indices are marked, returning `5`.

<figure>
<img src="../figures/ch07_find_score_of_an_array_after_marking.svg" alt="Find Score Of An Array After Marking All Elements diagram"/>
</figure>

## Intuition: a min-heap of `(value, index)` with lazy skipping

Consider `nums = [2, 1, 3, 4, 5, 2]`. The smallest value in the entire array is `1` at index `1`; selecting it adds `1` to `score` and crosses out indices `{0, 1, 2}`. The next smallest value overall is `2` at index `0`, which is already crossed out and skipped. Next comes `2` at index `5`, which adds `2` and crosses out `{4, 5}`. Skipping the crossed-out `3` at index `2` leads to `4` at index `3`, adding `4` for a total of `7`. Notice that array values never change: if all `(value, index)` pairs are lined up in ascending order upfront, each step reads the next entry and skips past any index already crossed out in `marked`.

Let $n$ be the length of `nums`. A direct simulation scans the entire `nums` array in every round to locate the smallest unmarked element and its smallest index. Because each round marks at most three elements, up to $\lceil n / 2 \rceil$ rounds occur in the worst case, degrading to $\Theta(n^2)$ time ($10^{10}$ operations for $n = 10^5$).

Because array values never change after initialization, the global priority order over all $n$ elements is fixed upfront as `(nums[i], i)`. Placing all `(value, index)` pairs into a **min-heap** exposes the globally smallest remaining candidate in $O(\log n)$ time. Marking neighbors `index - 1` and `index + 1` invalidates other queued entries sitting inside the heap; instead of removing them eagerly in $O(n)$ time, the algorithm marks a boolean array `marked[index]` in $O(1)$ time and skips invalidated entries lazily when they reach the heap root.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Static-priority lazy-skip invariant:** Ordering the min-heap by `(value, index)` guarantees that the first unmarked entry popped at every step is the exact global minimum among all remaining unmarked elements. Physically, every index enters `minHeap` once and is popped once, while the guard `if (marked[index]) continue` discards neighbor-consumed entries in $O(1)$ time upon extraction, reducing total time from $\Theta(n^2)$ to $O(n \log n)$.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two boundary and overflow traps must be guarded: (1) accumulating `score` in a 32-bit `Int` overflows when $n = 10^5$ and elements approach $10^6$ (maximum sum $\approx 5 \times 10^{10}$), so `score` must be 64-bit (`Long` / `long` / `i64`); and (2) neighbor marking must guard `index > 0` and `index < n - 1` to avoid out-of-bounds array writes at the array ends.

</div>

Tracing `nums = [2, 1, 3, 4, 5, 2]` with the min-heap ordered by `(value, index)` demonstrates lazy skipping in action:

| Step | Popped `(val, idx)` | `marked[idx]`? | Action | Newly Marked Indices | Running `score` |
| :---: | :---: | :---: | :--- | :---: | :---: |
| 1 | `(1, 1)` | No | Add `1`, mark `{0, 1, 2}` | `0, 1, 2` | `1` |
| 2 | `(2, 0)` | Yes | Skip (marked by `idx = 1`) | None | `1` |
| 3 | `(2, 5)` | No | Add `2`, mark `{4, 5}` | `4, 5` | `3` |
| 4 | `(3, 2)` | Yes | Skip (marked by `idx = 1`) | None | `3` |
| 5 | `(4, 3)` | No | Add `4`, mark `{2, 3, 4}` | `3` | `7` |
| 6 | `(5, 4)` | Yes | Skip (marked by `idx = 5`) | None | `7` |

```kotlin
val minHeap = PriorityQueue<Pair<Int, Int>> { a, b ->
    if (a.first == b.first) a.second - b.second else a.first - b.first
}
nums.forEachIndexed { index, value -> minHeap.add(Pair(value, index)) }

var score = 0L
while (minHeap.isNotEmpty()) {
    val (value, index) = minHeap.poll()
    if (marked[index]) continue        // already consumed via a neighbor

    score += value
    marked[index] = true
    if (index > 0) marked[index - 1] = true
    if (index < n - 1) marked[index + 1] = true
}
return score
```

**Tie-breaking comparator.** When two indices hold equal values, the problem specifies selecting the smaller index. Comparing `a.second - b.second` on equal values enforces this requirement deterministically, following the comparator-driven min-heap pattern from [7.1](top-k-frequent-elements.md) and the lazy-deletion discipline from [7.3](sliding-window-median.md).

## Approach 1: Linear scan per round ($O(n^2)$)

Scanning the entire array in each round to locate the smallest unmarked element is correct but requires $\Theta(n^2)$ time in the worst case.

## Approach 2: Min-heap with lazy skipping (optimal)

```kotlin
import java.util.*

class FindScoreOfAnArrayAfterMarkingAllElements {
    /**
     * @param nums input array
     * @return     the final score
     */
    fun findScore(nums: IntArray): Long {
        val n = nums.size
        val marked = BooleanArray(n) { false }

        val minHeap = PriorityQueue<Pair<Int, Int>> { a, b ->
            if (a.first == b.first) a.second - b.second else a.first - b.first
        }

        nums.forEachIndexed { index, value -> minHeap.add(Pair(value, index)) }

        var score = 0L

        while (minHeap.isNotEmpty()) {
            val (value, index) = minHeap.poll()
            if (marked[index]) continue

            score += value
            marked[index] = true
            if (index > 0) marked[index - 1] = true
            if (index < n - 1) marked[index + 1] = true
        }
        return score
    }
}
```

```java
import java.util.*;

public class FindScoreOfAnArrayAfterMarkingAllElements {
    /**
     * @param nums input array
     * @return     the final score
     */
    public long findScore(int[] nums) {
        int n = nums.length;
        boolean[] marked = new boolean[n];

        PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) ->
            a[0] != b[0] ? a[0] - b[0] : a[1] - b[1]);          // {value, index}

        for (int i = 0; i < n; i++) heap.offer(new int[]{nums[i], i});

        long score = 0;

        while (!heap.isEmpty()) {
            int[] top = heap.poll();
            int idx = top[1];
            if (marked[idx]) continue;

            score += top[0];
            marked[idx] = true;
            if (idx > 0) marked[idx - 1] = true;
            if (idx < n - 1) marked[idx + 1] = true;
        }

        return score;
    }
}
```

```cpp
#include <queue>
#include <vector>

class FindScoreOfAnArrayAfterMarkingAllElements {
public:
    /**
     * @param nums input array
     * @return     the final score
     */
    long long findScore(std::vector<int>& nums) {
        int n = nums.size();
        std::vector<bool> marked(n, false);

        auto cmp = [](const std::pair<int, int>& a, const std::pair<int, int>& b) {
            return a.first != b.first ? a.first > b.first : a.second > b.second;
        };
        std::priority_queue<std::pair<int, int>, std::vector<std::pair<int, int>>, decltype(cmp)> heap(cmp);

        for (int i = 0; i < n; i++) heap.push({nums[i], i});

        long long score = 0;

        while (!heap.empty()) {
            auto [value, idx] = heap.top(); heap.pop();
            if (marked[idx]) continue;

            score += value;
            marked[idx] = true;
            if (idx > 0) marked[idx - 1] = true;
            if (idx < n - 1) marked[idx + 1] = true;
        }

        return score;
    }
};
```

```python
import heapq

def find_score(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     the final score
    """
    n = len(nums)
    marked = [False] * n
    heap = [(v, i) for i, v in enumerate(nums)]
    heapq.heapify(heap)

    score = 0

    while heap:
        value, idx = heapq.heappop(heap)
        if marked[idx]:
            continue

        score += value
        marked[idx] = True
        if idx > 0:
            marked[idx - 1] = True
        if idx < n - 1:
            marked[idx + 1] = True

    return score
```

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

impl Solution {
    /// @param nums input array
    /// @return     the final score
    pub fn find_score(nums: Vec<i32>) -> i64 {
        let n = nums.len();
        let mut marked = vec![false; n];
        let mut heap: BinaryHeap<Reverse<(i32, usize)>> = nums
            .iter()
            .enumerate()
            .map(|(i, &v)| Reverse((v, i)))
            .collect();

        let mut score = 0i64;

        while let Some(Reverse((value, idx))) = heap.pop() {
            if marked[idx] {
                continue;
            }
            score += value as i64;
            marked[idx] = true;
            if idx > 0 {
                marked[idx - 1] = true;
            }
            if idx + 1 < n {
                marked[idx + 1] = true;
            }
        }

        score
    }
}
```

## Dry run

**Input:** `nums = [2, 1, 3, 4, 5, 2]`.

```
heap: (1,1), (2,0), (2,5), (3,2), (4,3), (5,4)
pop (1,1): unmarked -> score = 1; mark 1, 0, 2
pop (2,0): marked -> skip
pop (2,5): unmarked -> score = 3; mark 5, 4
pop (3,2): marked -> skip
pop (4,3): unmarked -> score = 7; mark 3
pop (5,4): marked -> skip

Output: 7
```

Both `(2, 0)` and `(3, 2)` remain in the heap after `(1, 1)` is processed, and the `if (marked[index]) continue` guard discards them upon extraction. Because the heap emits pairs in ascending `(value, index)` order, every accepted entry is guaranteed to be the globally smallest unmarked element.

## Complexity

Let $n$ be the length of `nums`.

**Time.** Each of the $n$ elements is inserted once and extracted once:

$$
T(n) = O(n \log n)
$$

In the algorithm, pushing all $n$ `(value, index)` pairs and popping them in the `while` loop each perform $n$ heap sift operations of cost $O(\log n)$, while marking neighbors and checking `marked[index]` take $O(1)$ time per step.

**Space.** The heap and the `marked` boolean array each require linear space:

$$
S(n) = O(n)
$$

Both `minHeap` and `marked` hold exactly one slot per index of `nums`.

## Variants and follow-ups

- **Top K Frequent Elements** ([7.1](top-k-frequent-elements.md)): uses the same custom-comparator min-heap pattern.
- **Sliding Window Median** ([7.3](sliding-window-median.md)): applies lazy deletion to invalidate stale heap entries.
- **Why defer deletion instead of removing neighbors eagerly?** Standard binary heaps do not support $O(\log n)$ deletion by arbitrary index without maintaining an auxiliary index table. Checking a boolean array upon extraction costs $O(1)$ per stale entry and at most $O(n)$ total extra work across the entire run.
