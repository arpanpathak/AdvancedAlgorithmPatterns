# Minimum Swaps to Group All 1's Together

> **Source:** [`src/main/kotlin/sliding_window/MinimumSwapsToGroupAllOnesTogether.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sliding_window/MinimumSwapsToGroupAllOnesTogether.kt)
> **Pattern:** fixed-size sliding window · **Core page**

## The Problem

Given a binary array `data` consisting solely of `0`s and `1`s, return the **minimum number of swaps** required to group all `1`s present in `data` into any single contiguous subarray. A swap may exchange any two indices `i` and `j` (not necessarily adjacent).

- Constraints: $1 \le |\text{data}| \le 10^5$; $\text{data}[i] \in \{0, 1\}$.

## Examples

```
Input:  data = [1, 0, 1, 0, 1]
Output: 1
Explanation: Three 1's exist in total. Swapping index 1 and index 4
             produces [1, 1, 1, 0, 0] in 1 swap.
```

```
Input:  data = [1, 0, 1, 0, 1, 0, 0, 1, 1, 0, 1]
Output: 3
Explanation: Six 1's exist in total. The best length-6 window contains
             three 1's (e.g., [1, 0, 1, 0, 1, 0]), requiring 6 - 3 = 3 swaps.
```

<figure>
<img src="../figures/ch15_minimum_swaps_to_group_all_ones_together.svg" alt="Minimum Swaps to Group All 1's Together diagram"/>
</figure>

## Intuition: Counting Zeros Inside the Best Window of Size `totalOnes`

Trace `data = [1, 0, 1, 0, 1]`. First count the total number of `1`s: `totalOnes = 3`. In any final configuration where all `1`s are grouped together, they must occupy some contiguous subarray of length exactly `3`: `[0..2]`, `[1..3]`, or `[2..4]`.

- Window `[0..2]` = `[1, 0, 1]` holds two `1`s and one `0`. Moving the one outside `1` into that single `0` slot takes `3 - 2 = 1` swap.
- Window `[1..3]` = `[0, 1, 0]` holds one `1` and two `0`s, requiring `3 - 1 = 2` swaps.
- Window `[2..4]` = `[1, 0, 1]` holds two `1`s and one `0`, requiring `3 - 2 = 1` swap.

The best window already contains `maxOnesInWindow = 2` ones, so the minimum number of swaps is `totalOnes - maxOnesInWindow = 3 - 2 = 1`.

### Why the Baseline Fails

Let $n = |\text{data}|$ and $W = \sum_{i=0}^{n-1} \text{data}[i]$ be the total count of `1`s. Recomputing the count of `1`s inside each of the $n - W + 1$ candidate length-$W$ windows from scratch takes $O((n - W + 1) \cdot W)$ time, which degrades to $\Theta(n^2)$ when $W \approx n / 2$.

### The Structural Invariant

Let $W = \text{totalOnes}$. If $W = 0$ or $W = n$, all `1`s are already grouped and `0` swaps suffice. Otherwise, any target grouping chooses a contiguous interval $I = [l, l + W - 1]$ of length $W$:

1. **Exact swap bijection:** Let $c(I)$ be the number of `1`s already inside $I$. Then $I$ contains exactly $W - c(I)$ zeros, and the complement of $I$ contains exactly $W - c(I)$ ones. Pairing each `0` inside $I$ with an outside `1` takes $W - c(I)$ arbitrary swaps, and no fewer swaps can fill all $W - c(I)$ zero slots in $I$.
2. **Sliding update:** As the fixed-length window shifts from $[i - W, i - 1]$ to $[i - W + 1, i]$, only two elements change: `data[i]` enters on the right and `data[i - W]` exits on the left. Updating `currentOnesInWindow` in $O(1)$ time evaluates every candidate interval $I$ in a single pass.

Therefore:

$$
\text{minSwaps} = \min_{I:\, |I| = W} \bigl(W - c(I)\bigr) = W - \max_{I:\, |I| = W} c(I)
$$

<div class="callout keyidea">
<span class="label">Key idea</span>

Every final grouping of all `1`s occupies a contiguous window of fixed width $W = \text{totalOnes}$. Minimizing swaps is equivalent to maximizing the number of `1`s already present in a length-$W$ window, reducing the problem to a fixed-width sliding window sum.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Guard the degenerate cases `totalOnes == 0` and `totalOnes == data.size` up front and return `0`. When `totalOnes == 0`, indexing `data[i - totalOnes]` in a naive sliding loop or dividing by window length would misbehave; early return keeps the main loop clean and strictly bounded.

</div>

### Intermediate State Progression (`data = [1, 0, 1, 0, 1]`, `totalOnes = 3`)

| Step | Window Range | Window Slice | Entering `data[i]` | Exiting `data[i - 3]` | `currentOnes` | `maxOnes` |
|------|--------------|--------------|--------------------|-----------------------|---------------|-----------|
| init | `[0, 2]` | `[1, 0, 1]` | - | - | `2` | `2` |
| `i=3` | `[1, 3]` | `[0, 1, 0]` | `0` | `1` | `1` | `2` |
| `i=4` | `[2, 4]` | `[1, 0, 1]` | `1` | `0` | `2` | `2` |

Result: `totalOnes - maxOnes = 3 - 2 = 1`.

## Approach 1: Brute-Force Window Counting ($O(n \cdot W)$)

Count $W = \text{totalOnes}$, then for each starting index $l \in [0, n - W]$, sum `data[l .. l + W - 1]` from scratch and track the maximum. This uses $O(1)$ space but $O(n \cdot W) = O(n^2)$ time when $W = \Theta(n)$.

## Approach 2: Fixed-Size Sliding Window (Optimal)

```kotlin
class MinimumSwapsToGroupAllOnesTogether {
    fun minSwaps(data: IntArray): Int {
        val totalOnes = data.count { it == 1 }

        if (totalOnes == 0 || totalOnes == data.size) {
            return 0  // Already grouped or no 1's
        }

        var maxOnesInWindow = 0
        var currentOnesInWindow = 0

        // Initial window of size `totalOnes`
        for (i in 0 until totalOnes) {
            if (data[i] == 1) currentOnesInWindow++
        }

        maxOnesInWindow = currentOnesInWindow

        // Slide the window through the rest of the array
        for (i in totalOnes until data.size) {
            if (data[i] == 1) currentOnesInWindow++
            if (data[i - totalOnes] == 1) currentOnesInWindow--

            maxOnesInWindow = maxOf(maxOnesInWindow, currentOnesInWindow)
        }

        return totalOnes - maxOnesInWindow
    }
}
```

```java
public class MinimumSwapsToGroupAllOnesTogether {
    public int minSwaps(int[] data) {
        int totalOnes = 0;

        for (int bit : data) {
            totalOnes += bit;
        }

        if (totalOnes == 0 || totalOnes == data.length) {
            return 0;
        }

        int currentOnes = 0;

        for (int i = 0; i < totalOnes; i++) {
            currentOnes += data[i];
        }

        int maxOnes = currentOnes;

        for (int i = totalOnes; i < data.length; i++) {
            currentOnes += data[i] - data[i - totalOnes];
            maxOnes = Math.max(maxOnes, currentOnes);
        }

        return totalOnes - maxOnes;
    }
}
```

```cpp
#include <algorithm>
#include <numeric>
#include <vector>

class MinimumSwapsToGroupAllOnesTogether {
public:
    int minSwaps(const std::vector<int>& data) {
        int totalOnes = std::accumulate(data.begin(), data.end(), 0);

        if (totalOnes == 0 || totalOnes == static_cast<int>(data.size())) {
            return 0;
        }

        int currentOnes = 0;

        for (int i = 0; i < totalOnes; i++) {
            currentOnes += data[i];
        }

        int maxOnes = currentOnes;

        for (int i = totalOnes; i < static_cast<int>(data.size()); i++) {
            currentOnes += data[i] - data[i - totalOnes];
            maxOnes = std::max(maxOnes, currentOnes);
        }

        return totalOnes - maxOnes;
    }
};
```

```python
class MinimumSwapsToGroupAllOnesTogether:
    def min_swaps(self, data: list[int]) -> int:
        total_ones = sum(data)

        if total_ones == 0 or total_ones == len(data):
            return 0

        current_ones = sum(data[:total_ones])
        max_ones = current_ones

        for i in range(total_ones, len(data)):
            current_ones += data[i] - data[i - total_ones]
            if current_ones > max_ones:
                max_ones = current_ones

        return total_ones - max_ones
```

```rust
impl Solution {
    pub fn min_swaps(data: Vec<i32>) -> i32 {
        let total_ones: usize = data.iter().filter(|&&x| x == 1).count();

        if total_ones == 0 || total_ones == data.len() {
            return 0;
        }

        let mut current_ones: usize = data[..total_ones]
            .iter()
            .filter(|&&x| x == 1)
            .count();
        let mut max_ones = current_ones;

        for i in total_ones..data.len() {
            if data[i] == 1 {
                current_ones += 1;
            }
            if data[i - total_ones] == 1 {
                current_ones -= 1;
            }
            max_ones = max_ones.max(current_ones);
        }

        (total_ones - max_ones) as i32
    }
}
```

## Dry Run

**Input:** `data = [1, 0, 1, 0, 1, 0, 0, 1, 1, 0, 1]`.

```
totalOnes = 6
Initial window [0..5] = [1,0,1,0,1,0] -> current=3, max=3
i=6  (in=0, out=1): [1..6]  -> current=2, max=3
i=7  (in=1, out=0): [2..7]  -> current=3, max=3
i=8  (in=1, out=1): [3..8]  -> current=3, max=3
i=9  (in=0, out=0): [4..9]  -> current=3, max=3
i=10 (in=1, out=1): [5..10] -> current=3, max=3

Output: totalOnes - maxOnes = 6 - 3 = 3
```

## Complexity

Let $n = |\text{data}|$.

**Time.** One pass counts `totalOnes`, and a second pass slides the fixed window across the array with $O(1)$ work per step:

$$
T(n) = O(n)
$$

**Space.** Only scalar counters are stored:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Minimum Swaps to Group All 1's Together II (Circular Array):** When `data` is circular, wrap-around windows are allowed; slide the same length-`totalOnes` window over indices `0 .. n + totalOnes - 1` using `data[i % n]` in $O(n)$ time and $O(1)$ space.
- **Adjacent swaps only:** If only adjacent swaps are permitted, the optimal grouping centers all `1`s around the median `1`'s index, solvable in $O(n)$ time via prefix sums of `1`-positions rather than a fixed-width window.
- **Maximum Average Subarray I** ([maximum-average-subarray.md](maximum-average-subarray.md)): applies the exact same fixed-width sliding window sum template.
