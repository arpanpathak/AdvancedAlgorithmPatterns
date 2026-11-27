# 3.41 Longest Mountain In Array

> **Source:** [`src/main/kotlin/array/twopointer/LongestMountainInArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/LongestMountainInArray.kt)
> **Pattern:** Peak-expansion scan · **Core page**

## The Problem

Given an integer array `arr`, return the length of the longest contiguous mountain subarray, or `0` if no mountain exists. A subarray of length at least `3` is a mountain if there exists an interior index `i` such that elements strictly increase up to `arr[i]` and strictly decrease afterward.

- Constraints: $1 \le n \le 10^4$.

## Examples

```
Example 1
Input:  arr = [2, 1, 4, 7, 3, 2, 5]
Output: 5
Explanation: The contiguous subarray [1, 4, 7, 3, 2] (indices 1 through 5) strictly
  increases up to peak 7 (1 < 4 < 7) and strictly decreases afterward (7 > 3 > 2),
  giving length 5. No longer mountain subarray exists.

Example 2
Input:  arr = [2, 2, 2]
Output: 0
Explanation: Equal adjacent elements violate both strict ascent and strict descent,
  so no valid mountain of length at least 3 exists.
```

<figure>
<img src="../figures/ch03_longest_mountain_in_array.svg" alt="Longest Mountain In Array diagram"/>
</figure>

## Intuition: Locate Peaks and Expand Outward

Scan `arr = [2, 1, 4, 7, 3, 2, 5]` from left to right looking for a summit where both immediate neighbors are strictly smaller. Neither `1` (between `2` and `4`) nor `4` (between `1` and `7`) qualifies, but `7` at index `3` satisfies `4 < 7 > 3`. Standing on that peak, walk left down the rising slope (`7 -> 4 -> 1`, stopping at index `1` because `2 > 1`) and walk right down the falling slope (`7 -> 3 -> 2`, stopping at index `5` because `2 < 5`). That outward expansion spans `[1, 5]`, capturing the maximal mountain `[1, 4, 7, 3, 2]` of length `5`. Because every step from index `3` to index `5` goes strictly downhill, no new peak can exist along that descent, so the outer scan jumps directly to index `5` and resumes from the valley.

For an array of length $n$, checking every contiguous subarray `[l, r]` (from start index `l` to end index `r`) to verify whether it rises strictly to a single peak and falls strictly afterward requires $O(n^3)$ time, or $O(n^2)$ time with incremental validation. A dynamic programming baseline computes two auxiliary arrays `up[i]` (length of the strictly increasing run ending at index `i`) and `down[i]` (length of the strictly decreasing run starting at index `i`), returning the maximum `up[i] + down[i] + 1` where both `up[i] > 0` and `down[i] > 0`. Although that two-pass formulation runs in $O(n)$ time, it requires $O(n)$ auxiliary memory.

Observing the geometry of a mountain removes the need for auxiliary arrays. Every valid mountain subarray of length at least `3` contains a unique interior index `i` (`1 <= i <= n - 2`) that is a strict local peak: `arr[i - 1] < arr[i] && arr[i] > arr[i + 1]`. Conversely, every strict local peak `i` uniquely determines a maximal mountain `[left, right]` by expanding the left foot `left` leftward as long as `arr[left - 1] < arr[left]` and expanding the right foot `right` rightward as long as `arr[right] > arr[right + 1]`.

The mechanism that achieves $O(n)$ time is what happens after measuring `[left, right]`. Because every index `k` along the descending slope `(i, right]` satisfies `arr[k - 1] > arr[k]`, no index strictly between `i` and `right` can satisfy `arr[k - 1] < arr[k]`, so no peak can exist there. Advancing the outer scan index directly to `i = right` skips the entire descending slope without missing any future mountain. Two adjacent maximal mountains can share at most one boundary index (a valley where the right foot of one mountain serves as the left foot of the next), so every array element is visited a constant number of times across the entire execution.

```kotlin
var maxLength = 0
var i = 1

while (i < arr.size - 1) {
    if (arr[i - 1] < arr[i] && arr[i] > arr[i + 1]) {
        var left = i - 1
        var right = i + 1

        while (left > 0 && arr[left - 1] < arr[left]) left--
        while (right < arr.size - 1 && arr[right] > arr[right + 1]) right++

        maxLength = maxOf(maxLength, right - left + 1)
        i = right
    } else {
        i++
    }
}
return maxLength
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Maximal mountains have pairwise disjoint interiors and can overlap only at a shared valley endpoint. Expanding outward from each strict local peak and jumping <code>i = right</code> guarantees that every index is touched at most twice (once on a scan or descent and at most once on a leftward ascent), yielding $O(n)$ time and $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Arrays with fewer than three elements never enter the loop <code>while (i &lt; arr.size - 1)</code> and return <code>0</code>. Strictly monotonic arrays and arrays with flat plateaus (<code>arr[k] == arr[k + 1]</code>) violate the strict inequality conditions; plateaus terminate slope expansion immediately so equal neighbors are never absorbed into a mountain. Setting <code>i = right</code> rather than <code>i = right + 1</code> preserves the possibility that <code>right</code> is the left foot of a new mountain whose peak lies at <code>right + 1</code> (on the next iteration, <code>i = right</code> fails the peak test because <code>arr[right - 1] &gt; arr[right]</code> and advances to <code>right + 1</code>).

</div>

### State Progression Trace

Consider `arr = [2, 1, 4, 7, 3, 2, 5]`:

| Step | `i` | Window `(arr[i-1], arr[i], arr[i+1])` | Strict Peak? | Expanded `[left, right]` | Length | `maxLength` | Next `i` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `1` | `(2, 1, 4)` | No (`2 > 1`) | None | `0` | `0` | `2` |
| 2 | `2` | `(1, 4, 7)` | No (`4 < 7`) | None | `0` | `0` | `3` |
| 3 | `3` | `(4, 7, 3)` | Yes (`4 < 7 > 3`) | `[1, 5]` (`[1, 4, 7, 3, 2]`) | `5` | `5` | `5` |
| 4 | `5` | `(3, 2, 5)` | No (`3 > 2`) | None | `0` | `5` | `6` (loop ends) |

## Approach 1: Peak Expansion (Optimal)

```kotlin
class LongestMountainInArray {
    /**
     * @param arr input array
     * @return    longest mountain length
     */
    fun longestMountain(arr: IntArray): Int {
        var maxLength = 0
        var i = 1

        while (i < arr.size - 1) {
            if (arr[i - 1] < arr[i] && arr[i] > arr[i + 1]) {
                var left = i - 1
                var right = i + 1

                while (left > 0 && arr[left - 1] < arr[left]) left--
                while (right < arr.size - 1 && arr[right] > arr[right + 1]) right++

                maxLength = maxOf(maxLength, right - left + 1)
                i = right
            } else {
                i++
            }
        }
        return maxLength
    }
}
```

```java
public class LongestMountainInArray {
    /**
     * @param arr input array
     * @return    longest mountain length
     */
    public int longestMountain(int[] arr) {
        int best = 0, i = 1;

        while (i < arr.length - 1) {
            if (arr[i - 1] < arr[i] && arr[i] > arr[i + 1]) {
                int left = i - 1, right = i + 1;

                while (left > 0 && arr[left - 1] < arr[left]) left--;
                while (right < arr.length - 1 && arr[right] > arr[right + 1]) right++;

                best = Math.max(best, right - left + 1);
                i = right;
            } else {
                i++;
            }
        }

        return best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class LongestMountainInArray {
public:
    /**
     * @param arr input array
     * @return    longest mountain length
     */
    int longestMountain(std::vector<int>& arr) {
        int best = 0, i = 1;

        while (i < (int)arr.size() - 1) {
            if (arr[i - 1] < arr[i] && arr[i] > arr[i + 1]) {
                int left = i - 1, right = i + 1;

                while (left > 0 && arr[left - 1] < arr[left]) left--;
                while (right < (int)arr.size() - 1 && arr[right] > arr[right + 1]) right++;

                best = std::max(best, right - left + 1);
                i = right;
            } else {
                i++;
            }
        }

        return best;
    }
};
```

```python
def longest_mountain(arr: list[int]) -> int:
    """
    @param arr: input array
    @return:    longest mountain length
    """
    best = 0
    i = 1

    while i < len(arr) - 1:
        if arr[i - 1] < arr[i] and arr[i] > arr[i + 1]:
            left, right = i - 1, i + 1

            while left > 0 and arr[left - 1] < arr[left]:
                left -= 1
            while right < len(arr) - 1 and arr[right] > arr[right + 1]:
                right += 1

            best = max(best, right - left + 1)
            i = right
        else:
            i += 1

    return best
```

```rust
impl Solution {
    /// @param arr input array
    /// @return    longest mountain length
    pub fn longest_mountain(arr: Vec<i32>) -> i32 {
        let n = arr.len();
        let (mut best, mut i) = (0, 1);

        while i + 1 < n {
            if arr[i - 1] >= arr[i] || arr[i] <= arr[i + 1] {
                i += 1;
                continue;
            }

            let (mut left, mut right) = (i - 1, i + 1);

            while left > 0 && arr[left - 1] < arr[left] {
                left -= 1;
            }

            while right + 1 < n && arr[right] > arr[right + 1] {
                right += 1;
            }

            best = best.max(right - left + 1);
            i = right;
        }
        best as i32
    }
}
```

## Dry Run

**Input:** `arr = [2,1,4,7,3,2,5]`.

```
i=1: 2>1? no (1<2? no).  i=2: arr[1]=1 < 4 < 7 > 3: peak at 4.
  left: 1<4? expand to index 1 (1): arr[0]=2 > 1 stop.  left=1.
  right: 7>3 expand to 5? arr[3]=7 > arr[4]=3 -> 4; arr[4]=3 > arr[5]=2 -> 5; arr[5]=2 < arr[6]=5 stop.
  best = 5-1+1 = 5.  i=5.
i=5: arr[5]=2 < arr[6]=5? peak? arr[4]=3 > 2 no.  i=6 done.
Output: 5 ✓
```

## Complexity

**Time.** For an array of length $n$, each element is visited a constant number of times because the outer index skips directly to the right foot of each measured mountain:

$$
T(n) = O(n)
$$

Jumping `i = right` bypasses every already-measured descending slope, and adjacent maximal mountains overlap at most at a single valley index.

**Space.** Constant auxiliary space for indices and the maximum length:

$$
S(n) = O(1)
$$

Only the scalar variables `i`, `left`, `right`, and `maxLength` are maintained across the scan.

## Variants and Follow-Ups

- **Peak Index In A Mountain Array:** the single-peak special case solvable in $O(\log n)$ time via binary search.
- **Follow-up question:** *Why is it valid to set `i = right` after measuring a mountain?* Because the descending slope from the peak to `right` is strictly decreasing, no index strictly between the peak and `right` can be a local peak. Skipping directly to `right` preserves correctness while guaranteeing linear time.
