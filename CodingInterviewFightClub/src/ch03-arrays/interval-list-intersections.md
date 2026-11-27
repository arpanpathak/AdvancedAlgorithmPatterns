# 3.24 Interval List Intersections

> **Source:** [`src/main/kotlin/array/twopointer/IntervalListIntersection.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/IntervalListIntersection.kt)
> **Pattern:** Two-pointer interval merge · **Core page**

## The Problem

Given two lists of closed intervals, `firstList` and `secondList`, where each list is pairwise disjoint and sorted in ascending order, return the list of all intersections between the two interval lists.

- Constraints: both lists are sorted and disjoint; $n, m \le 10^5$.

## Examples

```
Example 1
Input:  firstList = [[0, 2], [5, 10], [13, 23], [24, 25]]
        secondList = [[1, 5], [8, 12], [15, 24], [25, 26]]
Output: [[1, 2], [5, 5], [8, 10], [15, 23], [24, 24], [25, 25]]
Explanation: Taking [max(a1, b1), min(a2, b2)] whenever max <= min yields:
  [0,2] & [1,5] -> [1,2]; [5,10] & [1,5] -> [5,5]; [5,10] & [8,12] -> [8,10];
  [13,23] & [15,24] -> [15,23]; [24,25] & [15,24] -> [24,24]; [24,25] & [25,26] -> [25,25].

Example 2
Input:  firstList = [[1, 3], [5, 9]], secondList = []
Output: []
Explanation: Because secondList contains no intervals, no pair can intersect,
  so the output is empty.
```

<figure>
<img src="../figures/ch03_interval_list_intersections.svg" alt="Interval List Intersections diagram"/>
</figure>

## Intuition: Overlap Test and Earlier-End Advancement

Start at the front of `firstList = [[0, 2], [5, 10], [13, 23], [24, 25]]` and `secondList = [[1, 5], [8, 12], [15, 24], [25, 26]]` with the pair `[0, 2]` and `[1, 5]`. Their overlap begins at the later start (`max(0, 1) = 1`) and ends at the earlier finish (`min(2, 5) = 2`), emitting `[1, 2]`. Next, compare the two right endpoints: `[0, 2]` finishes at `2`, whereas `[1, 5]` reaches `5`. Because `secondList` is sorted and disjoint, every interval after `[1, 5]` begins strictly after `5` and can never touch `[0, 2]`. Retiring `[0, 2]` and advancing to `[5, 10]` immediately finds the single-point intersection `[5, 5]` with the still-active `[1, 5]`.

Letting $n$ and $m$ denote the lengths of `firstList` and `secondList`, testing every interval in `firstList` against every interval in `secondList` enumerates all intersections in $O(nm)$ time, which becomes prohibitive when both lists contain up to $10^5$ intervals. Because each input list is sorted in ascending order and pairwise disjoint, two pointers `i` (indexing `firstList`) and `j` (indexing `secondList`) can sweep both lists in lockstep in $O(n + m)$ time.

For the active closed intervals `firstList[i] = [start1, end1]` and `secondList[j] = [start2, end2]`, define the later start `startMax = max(start1, start2)` and the earlier end `endMin = min(end1, end2)`. Their geometric intersection is the closed range `[startMax, endMin]`, which is non-empty if and only if `startMax <= endMin`; whenever this inequality holds, `[startMax, endMin]` is appended to the output. Once the current pair has been evaluated, the algorithm decides which pointer to advance. Suppose `end1 < end2`. Because `secondList` is sorted and pairwise disjoint, every subsequent interval `secondList[k]` at any index `k > j` begins strictly after `end2`, and therefore strictly after `end1`. Consequently, `firstList[i]` cannot intersect any remaining interval in `secondList` and is permanently retired by incrementing `i`, while `secondList[j]` remains active to be tested against `firstList[i + 1]`. By symmetry, when `end2 <= end1`, `secondList[j]` is retired by incrementing `j`.

```kotlin
while (i < firstList.size && j < secondList.size) {
    val startMax = maxOf(start1, start2)
    val endMin = minOf(end1, end2)

    if (startMax <= endMin) result.add(intArrayOf(startMax, endMin))

    if (end1 < end2) i++ else j++
}
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Retiring the interval with the smaller right endpoint never misses an intersection. Because each list is sorted and disjoint, every future interval in the opposing list starts strictly after the larger right endpoint, and therefore strictly after the retired interval ends. Each loop iteration permanently eliminates one interval from consideration, bounding total iterations by $n + m$.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Closed intervals that touch at a single coordinate produce a degenerate point intersection <code>[p, p]</code> (for example, <code>[0, 5]</code> and <code>[5, 10]</code> intersect at <code>[5, 5]</code>), so the overlap check must use non-strict inequality (<code>startMax &lt;= endMin</code>). When both intervals share the exact same endpoint (<code>end1 == end2</code>), neither can intersect any subsequent interval in the opposing list; advancing either pointer (here <code>j++</code>) is safe and produces no duplicate intersections. If either input list is empty, the loop terminates immediately and returns an empty array.

</div>

### State Progression Trace

Consider `firstList = [[0, 2], [5, 10], [13, 23], [24, 25]]` and `secondList = [[1, 5], [8, 12], [15, 24], [25, 26]]`:

| Step | `(i, j)` | `firstList[i]` | `secondList[j]` | `[startMax, endMin]` | Emitted | Pointer Advanced |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | `(0, 0)` | `[0, 2]` | `[1, 5]` | `[1, 2]` | `[1, 2]` | `end1 (2) < end2 (5)` -> `i++` |
| 2 | `(1, 0)` | `[5, 10]` | `[1, 5]` | `[5, 5]` | `[5, 5]` | `end1 (10) >= end2 (5)` -> `j++` |
| 3 | `(1, 1)` | `[5, 10]` | `[8, 12]` | `[8, 10]` | `[8, 10]` | `end1 (10) < end2 (12)` -> `i++` |
| 4 | `(2, 1)` | `[13, 23]` | `[8, 12]` | `[13, 12]` | None | `end1 (23) >= end2 (12)` -> `j++` |
| 5 | `(2, 2)` | `[13, 23]` | `[15, 24]` | `[15, 23]` | `[15, 23]` | `end1 (23) < end2 (24)` -> `i++` |
| 6 | `(3, 2)` | `[24, 25]` | `[15, 24]` | `[24, 24]` | `[24, 24]` | `end1 (25) >= end2 (24)` -> `j++` |
| 7 | `(3, 3)` | `[24, 25]` | `[25, 26]` | `[25, 25]` | `[25, 25]` | `end1 (25) < end2 (26)` -> `i++` (done) |

This sweep structure mirrors the event-ordering discipline used in [11.3](../ch11-greedy/meeting-rooms.md), where sorted endpoints govern which active intervals remain relevant.

## Approach 1: All-Pairs Comparison ($O(nm)$)

Testing every interval in `firstList` against every interval in `secondList` finds all intersections in $O(nm)$ time, ignoring the sorted order of both lists.

## Approach 2: Two-Pointer Overlap Sweep (Optimal)

```kotlin
class IntervalListIntersection {
    /**
     * @param firstList  first interval list
     * @param secondList second interval list
     * @return           all intersections
     */
    fun intervalIntersection(firstList: Array<IntArray>, secondList: Array<IntArray>): Array<IntArray> {
        val result = mutableListOf<IntArray>()
        var (i, j) = 0 to 0

        while (i < firstList.size && j < secondList.size) {
            val (start1, end1) = firstList[i]
            val (start2, end2) = secondList[j]

            val startMax = maxOf(start1, start2)
            val endMin = minOf(end1, end2)

            if (startMax <= endMin) {
                result.add(intArrayOf(startMax, endMin))
            }

            if (end1 < end2) i++ else j++
        }
        return result.toTypedArray()
    }
}
```

```java
import java.util.*;

public class IntervalListIntersections {
    /**
     * @param firstList  first interval list
     * @param secondList second interval list
     * @return           all intersections
     */
    public int[][] intervalIntersection(int[][] firstList, int[][] secondList) {
        List<int[]> result = new ArrayList<>();
        int i = 0, j = 0;

        while (i < firstList.length && j < secondList.length) {
            int lo = Math.max(firstList[i][0], secondList[j][0]);
            int hi = Math.min(firstList[i][1], secondList[j][1]);

            if (lo <= hi) result.add(new int[]{lo, hi});

            if (firstList[i][1] < secondList[j][1]) i++;
            else j++;
        }

        return result.toArray(new int[0][]);
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class IntervalListIntersections {
public:
    /**
     * @param firstList  first interval list
     * @param secondList second interval list
     * @return           all intersections
     */
    std::vector<std::vector<int>> intervalIntersection(std::vector<std::vector<int>>& firstList,
                                                       std::vector<std::vector<int>>& secondList) {
        std::vector<std::vector<int>> result;
        int i = 0, j = 0;

        while (i < (int)firstList.size() && j < (int)secondList.size()) {
            int lo = std::max(firstList[i][0], secondList[j][0]);
            int hi = std::min(firstList[i][1], secondList[j][1]);

            if (lo <= hi) result.push_back({lo, hi});

            if (firstList[i][1] < secondList[j][1]) i++;
            else j++;
        }

        return result;
    }
};
```

```python
def interval_intersection(first_list: list[list[int]], second_list: list[list[int]]) -> list[list[int]]:
    """
    @param first_list:  first interval list
    @param second_list: second interval list
    @return:            all intersections
    """
    result = []
    i = j = 0

    while i < len(first_list) and j < len(second_list):
        lo = max(first_list[i][0], second_list[j][0])
        hi = min(first_list[i][1], second_list[j][1])

        if lo <= hi:
            result.append([lo, hi])

        if first_list[i][1] < second_list[j][1]:
            i += 1
        else:
            j += 1

    return result
```

```rust
impl Solution {
    /// @param first_list  first interval list
    /// @param second_list second interval list
    /// @return            all intersections
    pub fn interval_intersection(
        first_list: Vec<Vec<i32>>,
        second_list: Vec<Vec<i32>>,
    ) -> Vec<Vec<i32>> {
        let mut result = Vec::new();
        let (mut i, mut j) = (0, 0);

        while i < first_list.len() && j < second_list.len() {
            let lo = first_list[i][0].max(second_list[j][0]);
            let hi = first_list[i][1].min(second_list[j][1]);

            if lo <= hi {
                result.push(vec![lo, hi]);
            }

            if first_list[i][1] < second_list[j][1] {
                i += 1;
            } else {
                j += 1;
            }
        }

        result
    }
}
```

## Dry Run

**Input:** `firstList = [[0,2],[5,10],[13,23],[24,25]]`, `secondList = [[1,5],[8,12],[15,24],[25,26]]`.

```
[0,2] vs [1,5]: lo=1, hi=2 -> [1,2].  end 2 < 5 -> i++.
[5,10] vs [1,5]: lo=5, hi=5 -> [5,5].  end 10 > 5 -> j++.
[5,10] vs [8,12]: lo=8, hi=10 -> [8,10].  i++.
[13,23] vs [8,12]: lo=13, hi=12 -> invalid.  j++.
[13,23] vs [15,24]: [15,23].  i++.
[24,25] vs [15,24]: [24,24].  j++.
[24,25] vs [25,26]: [25,25].  i++.
Output: [[1,2],[5,5],[8,10],[15,23],[24,24],[25,25]] ✓
```

## Complexity

**Time.** Letting $n$ and $m$ be the lengths of `firstList` and `secondList`, each iteration advances one of the two pointers by one position:

$$
T(n, m) = O(n + m)
$$

Every loop step permanently retires one interval by incrementing either `i` or `j`, bounding total iterations by $n + m$.

**Space.** Output storage for at most $n + m$ intersections (with $O(1)$ auxiliary space):

$$
S(n, m) = O(n + m)
$$

Beyond the output list, the sweep stores only the two scalar pointers `i` and `j`.

## Variants and Follow-Ups

- **Meeting Rooms** ([11.3](../ch11-greedy/meeting-rooms.md)): a foundational problem in the sorted-interval family.
- **Follow-up question:** *Why does the algorithm advance the pointer with the smaller end value?* The interval that terminates earlier cannot intersect any subsequent interval in the opposing list, since all remaining intervals begin strictly after its current partner ends. Advancing it retires one exhausted interval per step while retaining the longer-lived interval for future overlaps.
