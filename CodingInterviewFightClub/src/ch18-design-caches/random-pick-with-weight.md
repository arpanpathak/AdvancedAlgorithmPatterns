# 18.24 Random Pick With Weight

> **Source**: [`src/main/kotlin/binarysearch/RandomPickWithWeight.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/RandomPickWithWeight.kt)
> **Pattern**: prefix sums + binary search · **Core page**

## The Problem

Given an array of positive integer weights `w`, design a class `RandomPickWithWeight` supporting weighted random index sampling:

- `RandomPickWithWeight(w)`: initializes the sampler with the 0-indexed array of positive weights `w`.
- `pickIndex()`: randomly selects and returns an index `i` in $[0, \text{w.length} - 1]$ with probability proportional to its weight, $P(i) = w[i] / \sum_{j=0}^{n-1} w[j]$.

- Constraints: $1 \le \text{w.length} \le 5 \times 10^4$; $1 \le w[i] \le 10^5$; at most $10^4$ calls to `pickIndex`.

## Examples

### Example 1 (Two-Element Skewed Distribution)

- **Input:**
  ```
  ["RandomPickWithWeight", "pickIndex", "pickIndex", "pickIndex", "pickIndex"]
  [[[1, 3]], [], [], [], []]
  ```
- **Output:** `[null, 1, 1, 0, 1]` (index `0` has probability $1/4$; index `1` has probability $3/4$)
- **Explanation:** Construction builds `prefixSum = [1, 4]` with `totalSum = 4`, assigning integer `1` to index `0` and integers `{2, 3, 4}` to index `1`. Each `pickIndex()` draws a uniform integer $r \in \{1, 2, 3, 4\}$ and finds the smallest index with `prefixSum[i] >= r`: `r = 1` maps to `0` (probability $1/4$), while `r in {2, 3, 4}` maps to `1` (probability $3/4$).

### Example 2 (Multi-Bucket Partition with Lower-Bound Binary Search)

- **Input:**
  ```
  ["RandomPickWithWeight", "pickIndex", "pickIndex", "pickIndex"]
  [[[1, 3, 2]], [], [], []]
  ```
- **Output:** `[null, 1, 2, 0]` (probabilities are $1/6$ for `0`, $3/6 = 1/2$ for `1`, and $2/6 = 1/3$ for `2`)
- **Explanation:** Construction computes `prefixSum = [1, 4, 6]` with `totalSum = 6`, partitioning `1..6` into `{1}` (index `0`), `{2, 3, 4}` (index `1`), and `{5, 6}` (index `2`). Suppose three calls draw `r = 3`, `r = 5`, and `r = 1`: binary search locates `prefixSum[1] = 4 >= 3` returning `1`, `prefixSum[2] = 6 >= 5` returning `2`, and `prefixSum[0] = 1 >= 1` returning `0`.

<figure>
<img src="../figures/ch18_random_pick_with_weight.svg" alt="Random Pick With Weight diagram"/>
</figure>

## Intuition: Cumulative Distribution Function and Inverse Transform Sampling

Trace `w = [1, 3, 2]`, whose total weight is `totalSum = 6`. Computing cumulative prefix sums yields `prefixSum = [1, 4, 6]`, which partitions the integer line `1..6` into three disjoint segments: `{1}` for index `0` (width `1`), `{2, 3, 4}` for index `1` (width `3`), and `{5, 6}` for index `2` (width `2`). Drawing a uniform random integer $r \in \{1, 2, 3, 4, 5, 6\}$ and locating the first prefix sum greater than or equal to $r$ lands on index `1` for three of the six outcomes (`2`, `3`, or `4`), achieving exact probability $3/6 = 1/2$ without expanding `w` into repeated copies.

For an array of $n$ positive weights `w[0..n-1]`, expanding each index `i` into `w[i]` repeated copies inside a flat array allows $O(1)$ uniform sampling, but consumes $O(\sum w[i])$ memory and fails completely when weights are large (for example, $w[i] = 10^5$). Conversely, scanning `w` linearly on every `pickIndex()` call takes $O(n)$ time per query.

<div class="callout keyidea">
<span class="label">Key idea</span>

Build the strictly increasing prefix-sum array `prefixSum[i] = w[0] + ... + w[i]` in $O(n)$ space. This partitions the discrete interval $[1, \text{totalSum}]$ into $n$ disjoint sub-intervals where index `i` owns exactly `w[i]` integers: $(\text{prefixSum}[i - 1], \text{prefixSum}[i]]$. Drawing a uniform integer $r \in [1, \text{totalSum}]$ and finding the smallest index with `prefixSum[i] >= r` via lower-bound binary search implements exact discrete inverse transform sampling in $O(\log n)$ time per query.

</div>

The partition table below shows the discrete CDF intervals for `w = [1, 3, 2]` (`totalSum = 6`):

| Index `i` | Weight `w[i]` | `prefixSum[i]` | Owned Integer Range for $r \in [1, 6]$ | Selection Probability |
|---|---|---|---|---|
| `0` | `1` | `1` | `{1}` | $1/6$ |
| `1` | `3` | `4` | `{2, 3, 4}` | $3/6 = 1/2$ |
| `2` | `2` | `6` | `{5, 6}` | $2/6 = 1/3$ |

<div class="callout warn">
<span class="label">Boundary trap</span>

Drawing $r$ from `[0, totalSum - 1]` instead of `[1, totalSum]` while testing `prefixSum[mid] < r` biases index `0` upward by one unit (`r = 0` and `r = 1` both map to index `0`). Either sample $r \in [1, \text{totalSum}]$ with lower-bound `prefixSum[mid] < r`, or sample $r \in [0, \text{totalSum} - 1]$ with upper-bound `prefixSum[mid] <= r`.

</div>

```kotlin
class RandomPickWithWeight(w: IntArray) {
    private val prefixSum = IntArray(w.size) { 0 }
    private val totalSum: Int

    init {
        for (i in w.indices) {
            prefixSum[i] = if (i > 0) prefixSum[i - 1] + w[i] else w[i]
        }
        totalSum = prefixSum.last()
    }

    fun pickIndex(): Int {
        val r = Random.nextInt(totalSum) + 1     // 1..total
        var left = 0
        var right = prefixSum.lastIndex

        while (left < right) {                   // lower bound
            val mid = left + (right - left) / 2
            if (prefixSum[mid] < r) left = mid + 1
            else right = mid
        }
        return left
    }
}
```

**Why prefix sums paired with lower-bound binary search?** Because all weights $w[i] \ge 1$ are positive, `prefixSum` is strictly increasing. Index $i$ owns the half-open interval $(\text{prefixSum}[i - 1], \text{prefixSum}[i]]$ (with sentinel $\text{prefixSum}[-1] = 0$), which contains exactly $w[i]$ integers out of `totalSum`. In the algorithm, the lower-bound binary search ([1.0](../ch01-binary-search/pattern-primer.md)) shrinks `[left, right]` by advancing `left = mid + 1` whenever `prefixSum[mid] < r` and pulling `right = mid` otherwise, converging on the unique index $i$ whose interval contains $r$ and guaranteeing selection probability $w[i] / \text{totalSum}$.

## Approach 1: Prefix Sums with Lower-Bound Binary Search (Optimal)

```kotlin
import java.util.*

class RandomPickWithWeight(w: IntArray) {
    private val prefixSum = IntArray(w.size) { 0 }
    private val totalSum: Int

    init {
        for (i in w.indices) {
            prefixSum[i] = if (i > 0) prefixSum[i - 1] + w[i] else w[i]
        }
        totalSum = prefixSum.last()
    }

    /**
     * @return an index proportional to its weight
     */
    fun pickIndex(): Int {
        val r = Random.nextInt(totalSum) + 1

        var left = 0
        var right = prefixSum.lastIndex

        while (left < right) {
            val mid = left + (right - left) / 2
            if (prefixSum[mid] < r) left = mid + 1
            else right = mid
        }
        return left
    }
}
```

```java
import java.util.*;

public class RandomPickWithWeight {
    private final int[] prefix;
    private final Random random = new Random();

    public RandomPickWithWeight(int[] w) {
        prefix = new int[w.length];
        prefix[0] = w[0];

        for (int i = 1; i < w.length; i++) prefix[i] = prefix[i - 1] + w[i];
    }

    /**
     * @return an index proportional to its weight
     */
    public int pickIndex() {
        int r = random.nextInt(prefix[prefix.length - 1]) + 1;

        int left = 0, right = prefix.length - 1;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (prefix[mid] < r) left = mid + 1;
            else right = mid;
        }

        return left;
    }
}
```

```cpp
#include <vector>
#include <cstdlib>

class RandomPickWithWeight {
    std::vector<int> prefix;
    int total = 0;

public:
    RandomPickWithWeight(std::vector<int>& w) {
        for (int weight : w) {
            total += weight;
            prefix.push_back(total);
        }
    }

    /**
     * @return an index proportional to its weight
     */
    int pickIndex() {
        int r = rand() % total + 1;

        int left = 0, right = prefix.size() - 1;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (prefix[mid] < r) left = mid + 1;
            else right = mid;
        }

        return left;
    }
};
```

```python
import bisect
import random

class Solution:
    def __init__(self, w: list[int]):
        self.prefix = []
        total = 0

        for weight in w:
            total += weight
            self.prefix.append(total)

    def pick_index(self) -> int:
        r = random.randint(1, self.prefix[-1])
        return bisect.bisect_left(self.prefix, r)
```

```rust
use rand::Rng;

struct Solution {
    prefix: Vec<i32>,
}

impl Solution {
    fn new(w: Vec<i32>) -> Self {
        let mut prefix = Vec::with_capacity(w.len());
        let mut total = 0;

        for weight in w {
            total += weight;
            prefix.push(total);
        }
        Self { prefix }
    }

    /// @return an index proportional to its weight
    fn pick_index(&self) -> i32 {
        let total = *self.prefix.last().unwrap();
        let r = rand::thread_rng().gen_range(1..=total);

        let mut left = 0;
        let mut right = self.prefix.len() - 1;

        while left < right {
            let mid = left + (right - left) / 2;
            if self.prefix[mid] < r { left = mid + 1; } else { right = mid; }
        }
        left as i32
    }
}
```

## Dry run

**Input:** `w = [1,3]`.

```
prefix = [1,4].  total = 4.
r=1 -> bisect_left([1,4],1) = 0 (prob 1/4).
r=2,3,4 -> index 1 (prob 3/4).
Output: index 1 with probability 3/4 ✓
```

## Complexity

**Time.** Construction computes the prefix sums in $O(n)$ time, and each `pickIndex()` call executes a binary search over the $n$ prefix entries:

$$
T = O(\log n)
$$

**Space.** The prefix-sum array stores one cumulative total per input weight:

$$
S = O(n)
$$

## Variants & follow-ups

- **Random Pick Index ([18.23](random-pick-index.md)):** The unweighted special case in which every valid occurrence carries unit weight.
- **Weighted Reservoir Sampling ([18.8](weighted-reservoir-sampling.md)):** Extends weighted sampling to unbounded online streams where the total weight is unknown in advance.
- **Interview follow-up:** When asked why `r` is drawn from $[1, \text{totalSum}]$ rather than $[0, \text{totalSum})$, the boundary alignment matches the half-open segments $(\text{prefix}[i - 1], \text{prefix}[i]]$ and the lower-bound predicate `prefix[mid] >= r`. Drawing from $[1, \text{totalSum}]$ assigns exactly $w[i]$ integer outcomes to index $i$ without off-by-one bias at zero. (Equivalently, drawing from $[0, \text{totalSum})$ requires an upper-bound search with strict inequality `prefix[mid] > r`.) For even faster $O(1)$ queries with $O(n)$ preprocessing, Vose's Alias Method is a classic follow-up.
