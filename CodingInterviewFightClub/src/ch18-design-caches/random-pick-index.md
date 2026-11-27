# 18.23 Random Pick Index

> **Source**: [`src/main/kotlin/array/random/RandomPickIndex.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/random/RandomPickIndex.kt)
> **Pattern**: index buckets / reservoir · **Core page**

## The Problem

Given an integer array `nums` that may contain duplicate values, design a class `RandomPickIndex` supporting uniform index sampling by value:

- `RandomPickIndex(nums)`: initializes the structure with the integer array `nums`.
- `pick(target)`: returns a **uniformly random** 0-based index `i` such that `nums[i] == target`. If `target` appears $c$ times in `nums`, each matching index must be returned with exact probability $1 / c$.

- Constraints: $1 \le \text{nums.length} \le 2 \times 10^4$; $-2^{31} \le \text{nums}[i] \le 2^{31} - 1$; `target` is guaranteed to exist in `nums`; at most $10^4$ calls to `pick`.

## Examples

### Example 1 (Duplicates and Unique Values in the Same Array)

- **Input:**
  ```
  ["RandomPickIndex", "pick", "pick", "pick"]
  [[[1, 2, 3, 3, 3]], [3], [1], [3]]
  ```
- **Output:** `[null, 4, 0, 2]` (any index in `{2, 3, 4}` is valid for `pick(3)`, each with probability $1/3$)
- **Explanation:** Construction builds the inverted index `{1: [0], 2: [1], 3: [2, 3, 4]}`. The first `pick(3)` retrieves bucket `[2, 3, 4]` and draws a uniform offset in `{0, 1, 2}`, returning `2`, `3`, or `4` with probability $1/3$ each (for instance, `4`). `pick(1)` retrieves bucket `[0]` of size `1` and deterministically returns `0`. The second `pick(3)` independently draws from `[2, 3, 4]` with probability $1/3$ each (for instance, `2`).

### Example 2 (All Elements Identical)

- **Input:**
  ```
  ["RandomPickIndex", "pick", "pick"]
  [[[7, 7, 7, 7]], [7], [7]]
  ```
- **Output:** `[null, 1, 3]` (each index in `{0, 1, 2, 3}` has probability $1/4$)
- **Explanation:** Construction maps value `7` to a single bucket `{7: [0, 1, 2, 3]}` of multiplicity `4`. Every `pick(7)` call draws a uniform integer $r \in \{0, 1, 2, 3\}$ and returns `bucket[r]` in $O(1)$ time, giving each of the four indices exact selection probability $1/4$.

<figure>
<img src="../figures/ch18_random_pick_index.svg" alt="Random Pick Index diagram"/>
</figure>

## Intuition: Pre-Indexed Value Buckets Versus Streaming Reservoir Sampling

Trace `nums = [1, 2, 3, 3, 3]`. Grouping positions once during initialization maps value `3` to the compact list `[2, 3, 4]` (multiplicity $c = 3$). Every subsequent `pick(3)` then draws a uniform integer from `{0, 1, 2}` and returns `indices[r]` in $O(1)$ time, selecting `2`, `3`, or `4` with exact probability $1/3$ each without ever scanning `nums` again.

For an array of length $n$ serving $q$ queries, scanning `nums` linearly on every `pick(target)` call to collect matching indices (or to run reservoir sampling) requires $O(n)$ time per query, which degrades to $O(qn)$ overall. Conversely, if `nums` is read-only and fits in memory, pre-indexing every value's positions once during construction eliminates repeated scans entirely.

<div class="callout keyidea">
<span class="label">Key idea</span>

Build an inverted index `targetIndices: value -> List<index>` in one $O(n)$ constructor pass. Because every occurrence of `target` is stored contiguously in a dense random-access list of length $c$, `pick(target)` executes in $O(1)$ time by drawing a uniform integer in $[0, c - 1]$ and returning `indices[r]`. When memory is strictly bounded to $O(1)$, streaming reservoir sampling ([18.22](linked-list-random-node.md)) offers the dual $O(1)$-space, $O(n)$-query tradeoff.

</div>

The table below shows the inverted index built for `nums = [1, 2, 3, 3, 3]` and how queries resolve in $O(1)$:

| Value Key | Index Bucket `targetIndices[key]` | Multiplicity $c$ | Uniform Probability per Index |
|---|---|---|---|
| `1` | `[0]` | `1` | `1.0` |
| `2` | `[1]` | `1` | `1.0` |
| `3` | `[2, 3, 4]` | `3` | `1/3` each (`2`, `3`, or `4`) |

<div class="callout warn">
<span class="label">Design tradeoff</span>

When choosing between the two strategies in an interview, compare query count $q$ against array size $n$: the inverted index costs $O(n + q)$ total time and $O(n)$ extra space (optimal for high query volume), whereas reservoir sampling costs $O(qn)$ time and $O(1)$ extra space (mandatory when the input array cannot be duplicated in RAM).

</div>

```kotlin
class RandomPickIndex(nums: IntArray) {
    private val targetIndices = mutableMapOf<Int, MutableList<Int>>()

    init {
        for (i in nums.indices) {
            val num = nums[i]
            targetIndices.getOrPut(num) { mutableListOf() }.add(i)
        }
    }

    fun pick(target: Int): Int {
        val indices = targetIndices[target]!!
        return indices[Random.nextInt(indices.size)]
    }
}
```

**Why pre-group into buckets?** Because every occurrence of a target value is already collected into a contiguous random-access list, `pick(target)` executes in $O(1)$ time with a single hash lookup and one uniform index draw. This design trades $O(n)$ preprocessing time and $O(n)$ auxiliary space for constant-time queries, whereas reservoir sampling ([18.22](linked-list-random-node.md)) makes the opposite tradeoff of $O(1)$ auxiliary space and $O(n)$ query time.

## Approach 1: Hash Map of Index Buckets (Optimal for Repeated Queries)

During initialization, a single pass over `nums` maps each distinct value to the list of indices where it appears. Each subsequent `pick(target)` retrieves that list in $O(1)$ expected time and selects an element uniformly at random.

## Approach 2: Reservoir Sampling (Streaming Alternative)

Without auxiliary index storage, `pick(target)` can scan `nums` sequentially, incrementing a match counter `count` whenever `nums[i] == target` and replacing the current candidate with `i` with probability $1 / \text{count}$. By induction, every matching index is retained with exact probability $1 / c$ in $O(1)$ extra space and $O(n)$ time per call. The implementations below realize Approach 1.

```kotlin
import java.util.*

class RandomPickIndex(nums: IntArray) {
    private val targetIndices = mutableMapOf<Int, MutableList<Int>>()

    init {
        for (i in nums.indices) {
            val num = nums[i]
            if (!targetIndices.containsKey(num)) {
                targetIndices[num] = mutableListOf()
            }
            targetIndices[num]?.add(i)
        }
    }

    /**
     * @param target search value
     * @return       a uniformly random matching index
     */
    fun pick(target: Int): Int {
        val indices = targetIndices[target]!!
        return indices[Random.nextInt(indices.size)]
    }
}
```

```java
import java.util.*;

public class RandomPickIndex {
    private final Map<Integer, List<Integer>> map = new HashMap<>();

    public RandomPickIndex(int[] nums) {
        for (int i = 0; i < nums.length; i++) {
            map.computeIfAbsent(nums[i], k -> new ArrayList<>()).add(i);
        }
    }

    /**
     * @param target search value
     * @return       a uniformly random matching index
     */
    public int pick(int target) {
        List<Integer> indices = map.get(target);
        return indices.get(new Random().nextInt(indices.size()));
    }
}
```

```cpp
#include <vector>
#include <unordered_map>
#include <cstdlib>

class RandomPickIndex {
    std::unordered_map<int, std::vector<int>> map;

public:
    RandomPickIndex(std::vector<int>& nums) {
        for (int i = 0; i < (int)nums.size(); i++) map[nums[i]].push_back(i);
    }

    /**
     * @param target search value
     * @return       a uniformly random matching index
     */
    int pick(int target) {
        auto& indices = map[target];
        return indices[rand() % indices.size()];
    }
};
```

```python
import random

class Solution:
    def __init__(self, nums: list[int]):
        self.map = {}

        for i, num in enumerate(nums):
            self.map.setdefault(num, []).append(i)

    def pick(self, target: int) -> int:
        indices = self.map[target]
        return random.choice(indices)
```

```rust
use std::collections::HashMap;
use rand::Rng;

struct Solution {
    map: HashMap<i32, Vec<i32>>,
}

impl Solution {
    fn new(nums: Vec<i32>) -> Self {
        let mut map: HashMap<i32, Vec<i32>> = HashMap::new();

        for (i, num) in nums.into_iter().enumerate() {
            map.entry(num).or_default().push(i as i32);
        }
        Self { map }
    }

    /// @param target search value
    /// @return       a uniformly random matching index
    fn pick(&self, target: i32) -> i32 {
        let indices = &self.map[&target];
        indices[rand::thread_rng().gen_range(0..indices.len())]
    }
}
```

## Dry run

**Input:** `nums = [1, 2, 3, 3, 3]`, calls `pick(3)`, `pick(1)`, `pick(3)`.

```
init([1, 2, 3, 3, 3]):
  i=0 (val=1) -> map = {1: [0]}
  i=1 (val=2) -> map = {1: [0], 2: [1]}
  i=2 (val=3) -> map = {1: [0], 2: [1], 3: [2]}
  i=3 (val=3) -> map = {1: [0], 2: [1], 3: [2, 3]}
  i=4 (val=3) -> map = {1: [0], 2: [1], 3: [2, 3, 4]}

pick(3): bucket = [2, 3, 4], draw r in [0, 2] -> returns 2, 3, or 4 (prob 1/3 each)
pick(1): bucket = [0],       draw r in [0, 0] -> returns 0          (prob 1.0)
pick(3): bucket = [2, 3, 4], draw r in [0, 2] -> returns 2, 3, or 4 (prob 1/3 each)
```

## Complexity

**Time.** Construction runs in $O(n)$ time, and each `pick` call executes in $O(1)$ expected time under the bucketed hash map (compared to $O(n)$ per call for reservoir sampling):

$$
T = O(1)
$$

**Space.** The hash map stores every index of `nums` exactly once across all buckets:

$$
S = O(n)
$$

## Variants & follow-ups

- **Random Pick With Weight ([18.24](random-pick-with-weight.md)):** Generalizes uniform index selection to non-uniform probability distributions using prefix sums and binary search.
- **Linked List Random Node ([18.22](linked-list-random-node.md)):** Applies single-pass reservoir sampling when random access or $O(n)$ auxiliary storage is unavailable.
- **Interview follow-up:** When comparing index buckets against reservoir sampling, the optimal choice depends on the query-to-memory ratio. Index buckets deliver $O(1)$ `pick` latency at the cost of $O(n)$ preprocessing space, making them superior for read-heavy workloads with repeated queries. Reservoir sampling requires $O(1)$ auxiliary space and handles streams of unknown length, making it preferable when memory is tightly bounded or only a handful of queries are issued.
