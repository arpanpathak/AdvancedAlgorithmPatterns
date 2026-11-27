# 1.14 Random Pick With Weight

> **Source:** [`src/main/kotlin/binarysearch/RandomPickWithWeight.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/RandomPickWithWeight.kt)
> **Pattern:** prefix sums + binary search · **Gym page**

## The Problem

Design a data structure initialized with an array of positive weights `w`. The method `pickIndex()` must return a random index `i` with probability proportional to `w[i]`:

$$
P(i) = \frac{w[i]}{\sum_j w[j]}
$$

- Constraints: $1 \le w.\text{length} \le 10^4$, $1 \le w[i] \le 10^5$, and repeated calls to `pickIndex`.

## Examples

```
Example 1
Input:  w = [1, 3], calls = [pickIndex(), pickIndex(), pickIndex(), pickIndex()]
Output: [1, 1, 1, 0] (one valid random outcome)
Explanation: Total weight is 1 + 3 = 4, yielding prefix sums [1, 4].
  A uniform integer draw in [1, 4] maps 1 -> index 0 (probability 1/4 = 25%) and {2, 3, 4} -> index 1 (probability 3/4 = 75%).

Example 2
Input:  w = [2, 5, 3], calls = [pickIndex()]
Output: 1 (if the uniform draw in [1, 10] falls in {3, 4, 5, 6, 7})
Explanation: Total weight is 2 + 5 + 3 = 10, yielding prefix sums [2, 7, 10].
  Draws in [1, 2] map to index 0 (20%), draws in [3, 7] map to index 1 (50%), and draws in [8, 10] map to index 2 (30%).
```

<figure>
<img src="../figures/ch01_random_pick_with_weight.svg" alt="Random Pick With Weight diagram"/>
</figure>

## Intuition: Partitioning a Number Line into Weighted Segments

Picture `w = [1, 3]` laid out end to end on a 4-unit integer ruler `[0, 4)`: index `0` owns the 1-unit segment `[0, 1)` (containing `{0}`), and index `1` owns the 3-unit segment `[1, 4)` (containing `{1, 2, 3}`). Picking a random integer `r` uniformly from `{0, 1, 2, 3}` lands inside segment `0` with probability `1/4` and inside segment `1` with probability `3/4`. Instead of building an array of length `4`, store only the segment right endpoints in a prefix-sum array `prefixSum = [1, 4]`. When a draw produces `r = 2`, finding the first prefix sum strictly greater than `2` locates `4` at index `1` in logarithmic time.

Let $n$ be the number of weights and let $W = \sum_{i=0}^{n-1} w[i]$ denote the total weight. A direct expansion strategy allocates an array of length $W$ containing $w[i]$ copies of index $i$ and samples uniformly from it in $O(1)$ time. When $n = 10^4$ and $w[i] = 10^5$, however, $W$ reaches $10^9$ entries, requiring gigabytes of memory and making explicit materialization infeasible. Conversely, drawing a uniform integer $r \in [0, W)$ and subtracting `w[i]` sequentially takes $O(1)$ space but degrades each `pickIndex()` query to $O(n)$ time.

Representing the weights as **contiguous half-open intervals** on the integer number line $[0, W)$ achieves both $O(n)$ space and $O(\log n)$ query time. For `w = [1, 3]`, index `0` owns `[0, 1)` (length 1) and index `1` owns `[1, 4)` (length 3):

```
w = [1, 3]     total = 4
| 0 |   1    |   2    |   3    |
|seg0|      seg1 (length 3)      |
    ^ random point -> index 1
```

For each index $i \in [0, n - 1]$, define the **prefix sum** $P[i] = \sum_{j=0}^{i} w[j]$, which records the exclusive right endpoint of segment $i$. Because every weight $w[i] \ge 1$ is strictly positive, the prefix-sum array $P$ is **strictly increasing**. Sampling a uniform integer $r \in [0, W)$ and mapping it to its owning segment reduces to finding the smallest index $i$ such that $P[i] > r$: whenever `prefixSum[mid] > r`, segment `mid` or an earlier segment contains `r` so `end = mid`; otherwise `r` lies past segment `mid` so `start = mid + 1`.

<div class="callout keyidea">
<span class="label">Key idea</span>

The discrete cumulative distribution function <code>P[i] = sum(w[0..i])</code> maps index <code>i</code> to the half-open interval <code>[P[i - 1], P[i])</code> of exact width <code>w[i]</code>. Because <code>P</code> is strictly increasing, locating the unique segment containing a uniform draw <code>r in [0, total)</code> is a Template A upper-bound search for the first index satisfying <code>P[mid] &gt; r</code> in <code>O(log n)</code> time.

</div>

The table below illustrates the prefix-sum interval partition and binary search mapping for `w = [1, 3, 2]` (`prefixSum = [1, 4, 6]`, `total = 6`):

| Index `i` | Weight `w[i]` | `prefixSum[i]` | Owned interval `[P[i-1], P[i])` | Matching draws `r` | Exact probability |
|---|---|---|---|---|---|
| `0` | `1` | `1` | `[0, 1)` | `{0}` | `1 / 6` |
| `1` | `3` | `4` | `[1, 4)` | `{1, 2, 3}` | `3 / 6` |
| `2` | `2` | `6` | `[4, 6)` | `{4, 5}` | `2 / 6` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Align the random draw range with the inequality operator strictly. When drawing <code>r</code> uniformly from <code>[0, total)</code> (0-indexed), the predicate must be strict (<code>prefixSum[mid] &gt; r</code>) so that <code>r = P[i]</code> belongs to segment <code>i + 1</code> rather than segment <code>i</code>. If instead <code>r</code> were drawn from <code>[1, total]</code> (1-indexed), the predicate would change to non-strict (<code>prefixSum[mid] &gt;= r</code>). Mixing 0-indexed draws with <code>&gt;=</code> skews probabilities by one unit at every boundary.

</div>

## Approach: Prefix Sums with Binary Search

```kotlin
/**
 * @param w the positive weights; index i must be picked with probability w[i] / sum(w)
 */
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
     * @return a random index i with probability proportional to w[i]
     */
    fun pickIndex(): Int {
        // Uniform point in [0, totalSum). nextInt(exclusive) is exactly this.
        val randomPick = Random.nextInt(totalSum)
        var (start, end) = 0 to w.size

        while (start < end) {
            val mid = start + (end - start) / 2
            when {
                prefixSum[mid] > randomPick -> end = mid    // segment containing r is at or left
                else                        -> start = mid + 1
            }
        }
        return start
    }
}
```

```java
import java.util.concurrent.ThreadLocalRandom;

public class RandomPickWithWeight {
    private final int[] prefixSum;
    private final int totalSum;

    /**
     * @param w the positive weights; index i must be picked with probability w[i] / sum(w)
     */
    public RandomPickWithWeight(int[] w) {
        prefixSum = new int[w.length];

        for (int i = 0; i < w.length; i++) {
            prefixSum[i] = (i > 0 ? prefixSum[i - 1] : 0) + w[i];
        }
        totalSum = prefixSum[prefixSum.length - 1];
    }

    /**
     * @return a random index i with probability proportional to w[i]
     */
    public int pickIndex() {
        int r = ThreadLocalRandom.current().nextInt(totalSum);   // [0, totalSum)
        int start = 0, end = prefixSum.length;

        while (start < end) {
            int mid = start + (end - start) / 2;
            if (prefixSum[mid] > r) end = mid;
            else start = mid + 1;
        }

        return start;
    }
}
```

```cpp
#include <vector>
#include <random>

class RandomPickWithWeight {
    std::vector<int> prefixSum;
    int totalSum;
    std::mt19937 gen{std::random_device{}()};

public:
    /**
     * @param w the positive weights; index i must be picked with probability w[i] / sum(w)
     */
    RandomPickWithWeight(const std::vector<int>& w) {
        prefixSum.resize(w.size());
        int acc = 0;

        for (int i = 0; i < (int)w.size(); i++) {
            acc += w[i];
            prefixSum[i] = acc;
        }
        totalSum = acc;
    }

    /**
     * @return a random index i with probability proportional to w[i]
     */
    int pickIndex() {
        std::uniform_int_distribution<int> dist(0, totalSum - 1);
        int r = dist(gen);                       // [0, totalSum)
        int start = 0, end = (int)prefixSum.size();

        while (start < end) {
            int mid = start + (end - start) / 2;
            if (prefixSum[mid] > r) end = mid;
            else start = mid + 1;
        }

        return start;
    }
};
```

```python
import random

class RandomPickWithWeight:
    """
    @param w: the positive weights; index i must be picked with probability w[i] / sum(w)
    """
    def __init__(self, w: list[int]) -> None:
        self.prefix_sum: list[int] = []
        acc = 0

        for weight in w:
            acc += weight
            self.prefix_sum.append(acc)
        self.total = acc

    """
    @return: a random index i with probability proportional to w[i]
    """
    def pick_index(self) -> int:
        r = random.randrange(self.total)          # [0, total)
        start, end = 0, len(self.prefix_sum)

        while start < end:
            mid = start + (end - start) // 2
            if self.prefix_sum[mid] > r:
                end = mid
            else:
                start = mid + 1

        return start
```

```rust
use rand::Rng;

struct Solution {
    prefix_sum: Vec<i32>,
    total: i32,
}

impl Solution {
    /// @param w the positive weights; index i must be picked with probability w[i] / sum(w)
    fn new(w: Vec<i32>) -> Self {
        let prefix_sum: Vec<i32> = w
            .into_iter()
            .scan(0, |acc, weight| {
                *acc += weight;
                Some(*acc)
            })
            .collect();
        let total = prefix_sum.last().map_or(0, |&v| v);
        Self { prefix_sum, total }
    }

    /// @return a random index i with probability proportional to w[i]
    fn pick_index(&self) -> i32 {
        let r = rand::thread_rng().gen_range(0..self.total); // [0, total)
        let (mut start, mut end) = (0usize, self.prefix_sum.len());

        while start < end {
            let mid = start + (end - start) / 2;
            if self.prefix_sum[mid] > r {
                end = mid;
            } else {
                start = mid + 1;
            }
        }
        start as i32
    }
}
```

> **Rust note:** This implementation requires the `rand` crate. Calling `gen_range(0..self.total)` matches the exclusive upper bound semantics of `nextInt(total)`.

## Dry Run

**Input:** `w = [1, 3]`, yielding `prefixSum = [1, 4]` and `total = 4`.

Suppose the random number generator draws `r = 2`:

```
start=0  end=2  mid=1  prefix[1]=4 > 2 -> end=1
start=0  end=1  mid=0  prefix[0]=1 > 2? NO -> start=1
start=1  end=1  -> return 1 ✓   (segment 1, which spans [1, 4))
```

Enumerating all four possible draws confirms the exact distribution:

| `r` | `prefix[0] = 1 > r`? | First prefix `> r` | Returned index |
|---|---|---|---|
| 0 | yes | 1 | 0 |
| 1 | no | 4 | 1 |
| 2 | no | 4 | 1 |
| 3 | no | 4 | 1 |

Index `0` is returned for 1 of the 4 equiprobable draws, and index `1` for 3 of the 4 draws, matching the target weights exactly.

## Complexity

**Construction:** A single linear pass builds the prefix-sum array in $O(n)$ time and $O(n)$ space.

**`pickIndex`:** Each query performs one binary search over $n$ prefix entries:

$$
T_{\text{pick}} = O(\log n), \qquad S = O(n)
$$

## Variants and Follow-Ups

- **Random Pick Index (streaming version):** Uses reservoir sampling when the input stream is too large to materialize a prefix-sum array (see [`src/main/kotlin/probability/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/probability/)).
- **Interview follow-up:** "Why use `nextInt(total)` rather than `nextInt(total + 1)`?" The exclusive upper bound restricts `r` to `[0, total)`, aligning with the half-open intervals `[prefix[i - 1], prefix[i])`. An inclusive bound would introduce an extra boundary case when `r == total`.
- **Interview follow-up:** "What if the weights are large enough for their sum to overflow a 32-bit integer?" Store prefix sums in 64-bit integers (`Long`, `i64`, `long long`). The binary search logic remains identical, since overflow occurs during construction rather than during lookup.
