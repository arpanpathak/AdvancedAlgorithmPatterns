# 15.6 Sliding Window Maximum

> **Source:** [`src/main/kotlin/sliding_window/SlidingWindowMaximum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sliding_window/SlidingWindowMaximum.kt)
> **Pattern:** monotonic deque · **Core page**

## The Problem

Given an integer array `nums` (whose elements may be negative, zero, or positive) and a window size `k`, return an integer array containing the **maximum element of each** contiguous length-`k` window as the window slides one position at a time from left to right. The output has length $n - k + 1$, where output entry `i` equals $\max(\text{nums}[i], \text{nums}[i + 1], \dots, \text{nums}[i + k - 1])$ for $0 \le i \le n - k$.

- Constraints: $1 \le k \le n \le 10^5$; $-10^4 \le \text{nums}[i] \le 10^4$ (elements fit in 32-bit signed `Int`).

## Examples

```
Input:  nums = [1, 3, -1, -3, 5, 3, 6, 7], k = 3
Output: [3, 3, 5, 5, 6, 7]
Explanation: There are 8 - 3 + 1 = 6 contiguous windows of length 3:
  - [1,  3, -1] -> max = 3
  - [3, -1, -3] -> max = 3
  - [-1, -3, 5] -> max = 5
  - [-3,  5, 3] -> max = 5
  - [5,   3, 6] -> max = 6
  - [3,   6, 7] -> max = 7
```

```
Input:  nums = [4, 2, -1], k = 1
Output: [4, 2, -1]
Explanation: With window size k = 1, each window holds a single element
  ([4], [2], [-1]), so the maximum of each window is the element itself.
```

<figure>
<img src="../figures/ch15_sliding_window_maximum.svg" alt="Sliding Window Maximum diagram"/>
</figure>

## Intuition: Monotonic Deque of Candidate Indices

Trace `nums = [1, 3, -1, -3, 5, 3, 6, 7]` with window size `k = 3`. When `1` (index `0`) enters, it is the only candidate. When `3` (index `1`) arrives, it is both larger *and* stays in future windows longer than `1`, so `1` can never be the maximum of any window again and is discarded immediately. Next, `-1` (index `2`) and `-3` (index `3`) are smaller than `3`, so they stay behind `3` as backups in case `3` expires (`[1(3), 2(-1), 3(-3)]`). At index `4`, `5` arrives: index `1` (`3`) has fallen outside the window `[2, 4]` and exits from the front, while `-3` and `-1` are smaller than `5` and are popped from the back, leaving `[4(5)]` as the sole surviving candidate.

### Why the Baseline Fails

Let $n = |\text{nums}|$ be the array length and $k$ be the window size. Scanning all $k$ elements of every window to find its maximum costs $\Theta(nk)$ time. Unlike a running sum ([15.4](maximum-average-subarray.md)), the `max` operator has no algebraic inverse: when the outgoing element `nums[i - k]` equals the current maximum, subtracting it does not reveal the next-largest element in the window. A balanced binary search tree or lazy-deletion max-heap restores support for arbitrary removals at $O(\log k)$ per step ($O(n \log k)$ total), still leaving a logarithmic factor on the table.

### The Structural Invariant

A **monotonic deque** reduces the amortized cost to $O(1)$ per step by retaining *only those indices that can still become the maximum of the current or a future window*. For each incoming index `i` (representing the right endpoint of `[i - k + 1, i]`), the deque enforces two complementary eviction rules:

- **Decreasing invariant:** The deque stores array indices whose corresponding values in `nums` are strictly decreasing from front to back, so `nums[deque.first()]` is always the current window maximum.
- **Expiration (front eviction):** Before inserting `i`, remove the front index if it has fallen outside the active window (`deque.first() <= i - k`).
- **Dominance (back eviction):** Before inserting `i`, remove indices from the back while `nums[deque.last()] <= nums[i]`. For any older index $j < i$ with $\text{nums}[j] \le \text{nums}[i]$, index $j$ expires strictly earlier than `i` and has a value no larger than `nums[i]`, so $j$ can never be the unique maximum of any window containing `i`.

In the algorithm, the front `if` check trims expired winners while the back `while` loop prunes dominated candidates before appending `i`. Once the window is full (`i >= k - 1`), `nums[deque.first()]` is appended to the output.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every element is pushed onto the back of the deque once and popped at most once (either from the front by expiration or from the back by dominance). Because the total number of deque operations across the entire array is bounded by $2n$, the amortized work per step is $O(1)$, yielding $O(n)$ total time.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

The deque must store **indices**, not raw values. Checking expiration requires testing `deque.first() <= i - k`, which depends on position rather than value; storing values alone cannot distinguish a duplicate value that has exited the window from an identical value that remains inside. In Rust, guard `i - k` with `i >= k` to avoid unsigned integer underflow when `i < k`.

</div>

### Intermediate State Progression (`nums = [1, 3, -1, -3, 5, 3, 6, 7]`, `k = 3`)

| `i` | `nums[i]` | Front Expiration (`<= i - 3`) | Back Dominance (`<= nums[i]`) | Deque `idx(val)` | Window Max (`i >= 2`) |
|-----|-----------|-------------------------------|-------------------------------|------------------|-----------------------|
| 0 | `1` | none | none | `[0(1)]` | - |
| 1 | `3` | none | pop `0(1)` | `[1(3)]` | - |
| 2 | `-1` | none | none | `[1(3), 2(-1)]` | `3` |
| 3 | `-3` | none (`1 > 0`) | none | `[1(3), 2(-1), 3(-3)]` | `3` |
| 4 | `5` | pop `1(3)` (`1 <= 1`) | pop `3(-3)`, `2(-1)` | `[4(5)]` | `5` |
| 5 | `3` | none | none | `[4(5), 5(3)]` | `5` |
| 6 | `6` | none | pop `5(3)`, `4(5)` | `[6(6)]` | `6` |
| 7 | `7` | none | pop `6(6)` | `[7(7)]` | `7` |

<figure>
<img src="../figures/ch15_sliding_window_maximum_trace.svg" alt="Sliding Window Maximum monotonic deque expiration and dominance trace"/>
</figure>

**Relation to monotonic stacks:** Removing dominated indices from the back mirrors the [monotonic stack](../ch08-stacks/index.md), while adding front-end expiration converts the stack into a double-ended queue suited to fixed-length sliding windows.

## Approach 1: Max-Heap with Lazy Deletion ($O(n \log k)$)

Maintaining a max-heap of `(value, index)` pairs and discarding stale heap tops whose indices fall outside `[i - k + 1, i]` (analogous to [7.3](../ch07-heaps/sliding-window-median.md)) computes all window maxima in $O(n \log k)$ time.

## Approach 2: Monotonic Deque (Optimal)

```kotlin
class SlidingWindowMaximum {
    /**
     * @param nums input array
     * @param k    window size
     * @return     max of each length-k window
     */
    fun maxSlidingWindow(nums: IntArray, k: Int): IntArray {
        if (nums.isEmpty()) return intArrayOf()

        val result = mutableListOf<Int>()
        val deque = ArrayDeque<Int>()              // indices, decreasing values

        nums.forEachIndexed { i, num ->
            // Remove elements outside the current window
            if (deque.isNotEmpty() && deque.first() <= i - k) deque.removeFirst()

            // Remove smaller elements from the back; keep max at front
            while (deque.isNotEmpty() && nums[deque.last()] <= num) {
                deque.removeLast()
            }
            deque.addLast(i)

            // Once the first k elements are processed, the front is the window's max
            if (i >= k - 1) result.add(nums[deque.first()])
        }
        return result.toIntArray()
    }
}
```

```java
import java.util.*;

public class SlidingWindowMaximum {
    /**
     * @param nums input array
     * @param k    window size
     * @return     max of each length-k window
     */
    public int[] maxSlidingWindow(int[] nums, int k) {
        Deque<Integer> deque = new ArrayDeque<>();   // indices, decreasing values
        int[] result = new int[nums.length - k + 1];
        int idx = 0;

        for (int i = 0; i < nums.length; i++) {
            while (!deque.isEmpty() && deque.peekFirst() <= i - k) deque.pollFirst();  // expiry
            while (!deque.isEmpty() && nums[deque.peekLast()] <= nums[i]) deque.pollLast();  // dominance
            deque.offerLast(i);

            if (i >= k - 1) result[idx++] = nums[deque.peekFirst()];   // window's max
        }

        return result;
    }
}
```

```cpp
#include <deque>
#include <vector>

class SlidingWindowMaximum {
public:
    /**
     * @param nums input array
     * @param k    window size
     * @return     max of each length-k window
     */
    std::vector<int> maxSlidingWindow(std::vector<int>& nums, int k) {
        std::deque<int> dq;                        // indices, decreasing values
        std::vector<int> result;

        for (int i = 0; i < (int)nums.size(); i++) {
            if (!dq.empty() && dq.front() <= i - k) dq.pop_front();    // expiry
            while (!dq.empty() && nums[dq.back()] <= nums[i]) dq.pop_back();  // dominance
            dq.push_back(i);

            if (i >= k - 1) result.push_back(nums[dq.front()]);        // window's max
        }

        return result;
    }
};
```

```python
from collections import deque

def max_sliding_window(nums: list[int], k: int) -> list[int]:
    """
    @param nums: input array
    @param k:    window size
    @return:     max of each length-k window
    """
    dq = deque()                       # indices, decreasing values
    result = []

    for i, num in enumerate(nums):
        if dq and dq[0] <= i - k:      # expiry: front left the window
            dq.popleft()
        while dq and nums[dq[-1]] <= num:   # dominance: older smaller can never be max
            dq.pop()
        dq.append(i)

        if i >= k - 1:
            result.append(nums[dq[0]])  # window's max

    return result
```

```rust
use std::collections::VecDeque;

impl Solution {
    /// @param nums input array
    /// @param k    window size
    /// @return     max of each length-k window
    pub fn max_sliding_window(nums: Vec<i32>, k: i32) -> Vec<i32> {
        let k = k as usize;
        let mut dq: VecDeque<usize> = VecDeque::new();
        let mut result = Vec::with_capacity(nums.len().saturating_sub(k) + 1);

        for (i, &num) in nums.iter().enumerate() {
            if dq.front().is_some_and(|&f| i >= k && f <= i - k) {
                dq.pop_front();
            }

            while dq.back().is_some_and(|&b| nums[b] <= num) {
                dq.pop_back();
            }
            dq.push_back(i);

            if i + 1 >= k {
                result.push(nums[dq[0]]);
            }
        }

        result
    }
}
```

## Dry Run

**Input:** `nums = [1,3,-1,-3,5,3,6,7]`, `k = 3`.

```
i=0 (1): dq=[] -> add 0.              dq=[0]
i=1 (3): 3 >= nums[0]=1 -> pop 0.  dq=[1]
i=2 (-1): -1 < nums[1]=3 -> keep.  add 2.   dq=[1,2].  full -> max = nums[1] = 3 ✓
i=3 (-3): add 3.  dq=[1,2,3].  full -> max = 3 ✓
i=4 (5): pop 3 (-3), pop 2 (-1), pop 1 (3) -> all <= 5.  dq=[4].  full -> max = 5 ✓
i=5 (3): 3 < 5 -> add.  dq=[4,5].  full -> max = 5 ✓
i=6 (6): pop 5 (3), pop 4 (5).  dq=[6].  full -> max = 6 ✓
i=7 (7): pop 6.  dq=[7].  full -> max = 7 ✓

Output: [3,3,5,5,6,7] ✓
```

At `i = 4`, the incoming value `5` evicts indices `3` (`-3`), `2` (`-1`), and `1` (`3`) from the back because `5` is both larger and longer-lived. Because every index is pushed once and popped at most once, the amortized cost per step is $O(1)$.

## Complexity

Let $n = |\text{nums}|$ be the array length and $k$ be the window size.

**Time.** Each index enters and leaves the deque at most once:

$$
T(n) = O(n)
$$

Every index is pushed onto the back once and popped at most once (either from the front by expiration or from the back by dominance), bounding total deque operations by $2n$.

**Space.** The deque stores at most $k$ active indices (excluding the $n - k + 1$ output array):

$$
S(n) = O(k)
$$

Front expiration guarantees that every index remaining in the deque belongs to the current length-$k$ window.

## Variants and Follow-Ups

- **Longest Continuous Subarray With Absolute Difference <= Limit** ([`src/main/kotlin/sliding_window/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/sliding_window/)): tracks both the window maximum and minimum simultaneously using two monotonic deques.
- **Sliding Window Median** ([7.3](../ch07-heaps/sliding-window-median.md)): queries the median rather than the maximum over each length-`k` window, requiring two heaps with lazy deletion.
- **Soundness of dominance eviction:** An index `j < i` is evicted only when `nums[j] <= nums[i]`. Every subsequent window containing `j` also contains `i`, so `nums[j]` can never strictly exceed `nums[i]`, proving that discarding `j` never alters any window maximum.
