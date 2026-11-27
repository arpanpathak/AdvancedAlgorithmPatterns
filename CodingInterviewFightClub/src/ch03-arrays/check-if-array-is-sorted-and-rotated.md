# 3.42 Check If Array Is Sorted And Rotated

> **Source:** [`src/main/kotlin/array/CheckkIfArrayIsSortedAndRotated.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/CheckkIfArrayIsSortedAndRotated.kt)
> **Pattern:** descent-count test · **Core page**

## The Problem

Given an integer array `nums`, determine whether it was originally sorted in non-decreasing order and then rotated by some number of positions (including zero). Duplicate values are permitted.

- Constraints: $n \le 100$.

## Examples

```
Example 1
Input:  nums = [3, 4, 5, 1, 2]
Output: true
Explanation: Starting from the sorted array [1, 2, 3, 4, 5], rotating right by
  3 positions produces [3, 4, 5, 1, 2]. Checking circularly adjacent pairs shows
  one descent (5 > 1), which matches a valid rotation.

Example 2
Input:  nums = [2, 1, 3, 4]
Output: false
Explanation: Circularly adjacent pairs contain two descents: 2 > 1 (index 0 to 1)
  and 4 > 2 (wrapping from index 3 to 0). No rotation of [1, 2, 3, 4] yields [2, 1, 3, 4].
```

<figure>
<img src="../figures/ch03_check_if_array_is_sorted_and_rotated.svg" alt="Check If Array Is Sorted And Rotated diagram"/>
</figure>

## Intuition: At Most One Cyclic Descent

Imagine bending the array into a closed loop where the last element wraps directly back to the first. Walking around `[3, 4, 5, 1, 2]` visits the five consecutive transitions `3 -> 4`, `4 -> 5`, `5 -> 1`, `1 -> 2`, and the wrap-around `2 -> 3`; the values climb everywhere except at the single drop `5 > 1`, so cutting the loop immediately after `5` restores the sorted array `[1, 2, 3, 4, 5]`. Walking around `[2, 1, 3, 4]` visits `2 -> 1`, `1 -> 3`, `3 -> 4`, and the wrap-around `4 -> 2`, which drops twice (`2 > 1` and `4 > 2`), so no single cut can straighten the loop into non-decreasing order.

A baseline approach constructs a sorted copy of an input array `nums` of length $n$ in $O(n \log n)$ time and tests all $n$ cyclic shifts of the sorted copy against the input in $O(n^2)$ time (or concatenates `nums` with itself and searches for the sorted copy as a contiguous subarray). Both strategies perform redundant work because verifying cyclic sortedness requires neither sorting nor materializing rotated copies.

Formally, arrange the elements of a non-decreasing array $a_0 \le a_1 \le \dots \le a_{n-1}$ of length $n$ around a directed ring so that the last element $a_{n-1}$ is followed immediately by $a_0$. Around this ring, every consecutive step from index $i$ to its cyclic successor $(i + 1) \bmod n$ satisfies $a_i \le a_{(i+1) \bmod n}$, except possibly the single wrap-around edge from the global maximum $a_{n-1}$ back to the global minimum $a_0$, where $a_{n-1} > a_0$ whenever the array contains at least two distinct values. Rotating the linear array by any shift $r$ moves the starting index along the ring without altering any directed adjacency edge. Consequently, the number of strict descents $\text{nums}[i] > \text{nums}[(i + 1) \bmod n]$ is a rotation invariant; the algorithm checks each cyclic pair once and rejects the input as soon as a second descent appears.

<div class="callout keyidea">
<span class="label">Key idea</span> An array is a cyclic rotation of a non-decreasing sequence if and only if the directed ring formed by connecting <code>nums[n - 1]</code> to <code>nums[0]</code> contains at most one strict descent where <code>nums[i] &gt; nums[(i + 1) % n]</code>.
</div>

The sufficiency of this invariant follows directly from cutting the ring. If the ring contains zero strict descents, all elements are equal and every rotation is non-decreasing. If the ring contains exactly one strict descent at some index $p$, cutting the ring immediately after index $p$ places `nums[(p + 1) % n]` at the front and traverses the remaining $n - 1$ edges with no strict descents, yielding a non-decreasing linear sequence. Conversely, if two or more strict descents exist on the ring, any single cut removes at most one descent, leaving at least one inversion in the linearized array.

```kotlin
var count = 0
val n = nums.size

for (i in 0 until n) {
    if (nums[i] > nums[(i + 1) % n]) count++
    if (count > 1) return false
}
return true
```

<div class="callout warn">
<span class="label">Boundary Condition</span> Omitting the wrap-around comparison between <code>nums[n - 1]</code> and <code>nums[0]</code> fails on inputs such as <code>[2, 1, 3, 4]</code>, which have only one interior descent (<code>2 &gt; 1</code>) yet violate cyclic order because <code>4 &gt; 2</code> across the boundary. In addition, the inequality must be strict (<code>&gt;</code> rather than <code>&gt;=</code>) so that adjacent duplicate values and constant arrays (such as <code>[2, 2, 2]</code>, where <code>count == 0</code>) do not register false descents.
</div>

The following state table contrasts the cyclic descent scan on a valid rotated input `[3, 4, 5, 1, 2]` and an invalid input `[2, 1, 3, 4]`:

| Step `i` | Valid `[3,4,5,1,2]` Pair `(nums[i], nums[(i+1)%n])` | Descent? | `count` | Invalid `[2,1,3,4]` Pair `(nums[i], nums[(i+1)%n])` | Descent? | `count` |
|---|---|---|---|---|---|---|
| `0` | `(3, 4)` | No | `0` | `(2, 1)` | Yes | `1` |
| `1` | `(4, 5)` | No | `0` | `(1, 3)` | No | `1` |
| `2` | `(5, 1)` | Yes | `1` | `(3, 4)` | No | `1` |
| `3` | `(1, 2)` | No | `1` | `(4, 2)` (wrap) | Yes | `2` |
| `4` | `(2, 3)` (wrap) | No | `1` | terminated (`n = 4`) | | `2` (`false`) |

## Approach 1: Cyclic Descent Count (Reference Implementation, Optimal)

```kotlin
class CheckkIfArrayIsSortedAndRotated {
    /**
     * @param nums input array
     * @return     true iff sorted and rotated
     */
    fun check(nums: IntArray): Boolean {
        var count = 0
        val n = nums.size

        for (i in 0 until n) {
            if (nums[i] > nums[(i + 1) % n]) {
                count++
            }
        }
        return count <= 1
    }
}
```

```java
public class CheckIfArrayIsSortedAndRotated {
    /**
     * @param nums input array
     * @return     true iff sorted and rotated
     */
    public boolean check(int[] nums) {
        int count = 0;
        int n = nums.length;

        for (int i = 0; i < n; i++) {
            if (nums[i] > nums[(i + 1) % n]) count++;
        }

        return count <= 1;
    }
}
```

```cpp
#include <vector>

class CheckIfArrayIsSortedAndRotated {
public:
    /**
     * @param nums input array
     * @return     true iff sorted and rotated
     */
    bool check(std::vector<int>& nums) {
        int count = 0;
        int n = nums.size();

        for (int i = 0; i < n; i++) {
            if (nums[i] > nums[(i + 1) % n]) count++;
        }

        return count <= 1;
    }
};
```

```python
def check(nums: list[int]) -> bool:
    """
    @param nums: input array
    @return:     true iff sorted and rotated
    """
    count = sum(1 for i in range(len(nums)) if nums[i] > nums[(i + 1) % len(nums)])
    return count <= 1
```

```rust
impl Solution {
    /// @param nums input array
    /// @return     true iff sorted and rotated
    pub fn check(nums: Vec<i32>) -> bool {
        let n = nums.len();
        (0..n).filter(|&i| nums[i] > nums[(i + 1) % n]).count() <= 1
    }
}
```

## Code Walkthrough

```kotlin
var count = 0
val n = nums.size
for (i in 0 until n) {
    if (nums[i] > nums[(i + 1) % n]) {
        count++
    }
}
return count <= 1
```

Treating the array as a ring places `nums[n - 1]` immediately before `nums[0]`. Traversing a sorted-and-rotated array around this ring visits values in non-decreasing order everywhere except at the rotation boundary, where the maximum element transitions to the minimum element.

- **Strict inequality `nums[i] > nums[(i + 1) % n]` detects a descent.** In `[3,4,5,1,2]`, the sole descent occurs at `5 > 1`. Because the comparison is strict, adjacent duplicate values do not register as descents.
- **Modulo indexing `(i + 1) % n` closes the ring.** At `i = n - 1`, the successor is `nums[0]`. For an already sorted array such as `[1,2,3,4]`, the single descent occurs at the wrap boundary (`4 > 1`), yielding `count = 1`. If all elements are identical, `count = 0`.
- **The threshold `count <= 1` characterizes validity.** Zero or one descent implies the cyclic sequence can be cut at a single point to form a non-decreasing array. Two or more descents, as in `[2,1,3,4]` (`2 > 1` at index 0 and `4 > 2` across the wrap), prove that no single rotation restores sorted order.

Tracing `[3,4,5,1,2]`: `3 > 4` (false), `4 > 5` (false), `5 > 1` (true, `count = 1`), `1 > 2` (false), `2 > 3` (false), returning `true`.

## Dry Run

**Input:** `nums = [3,4,5,1,2]`.

```
3>4? no.  4>5? no.  5>1? yes (1).  1>2? no.  2>3 (wrap)? no.
count = 1 <= 1 -> true
Input: [2,1,3,4]: 2>1 (1).  1>3 no.  3>4 no.  4>2 wrap (2).  count=2 -> false
```

## Complexity

**Time.** One linear scan across all $n$ cyclic pairs:

$$
T(n) = O(n)
$$

**Space.** Constant auxiliary storage:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Find Minimum In Rotated Sorted Array** ([1.x](../ch01-binary-search/pattern-primer.md)): locating the pivot index in $O(\log n)$ time using binary search.
- **Interview follow-up:** "Why does having at most one cyclic descent characterize all sorted-and-rotated arrays?" A non-decreasing sequence arranged on a circle drops at most once (from the maximum back to the minimum). Any second drop breaks cyclic monotonicity, making it impossible to linearize the array into non-decreasing order by a single rotation.
