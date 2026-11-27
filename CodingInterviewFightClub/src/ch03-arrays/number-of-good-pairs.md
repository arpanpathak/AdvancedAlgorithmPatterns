# 3.45 Number Of Good Pairs

> **Source:** [`src/main/kotlin/array/hashtable/NumberOfGoodPairs.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/NumberOfGoodPairs.kt)
> **Pattern:** running-frequency sum · **Core page**

## The Problem

Given an integer array `nums` of length $n$, a pair of indices `(i, j)` is called a **good pair** if `i < j` and `nums[i] == nums[j]`. Return the total number of good pairs in `nums`. Because the condition requires `i < j`, each pair of distinct positions holding the same value is counted once.

- Constraints: $1 \le n \le 100$; $1 \le \text{nums}[i] \le 100$.

## Examples

```
Example 1
Input:  nums = [1, 2, 3, 1, 1, 3]
Output: 4
Explanation: Value 1 occurs at indices {0, 3, 4}, producing 3 good pairs:
  (0, 3), (0, 4), and (3, 4). Value 3 occurs at indices {2, 5}, producing 1 good pair: (2, 5).
  Total good pairs: 3 + 1 = 4.

Example 2
Input:  nums = [1, 1, 1, 1]
Output: 6
Explanation: Every pair of distinct indices (i, j) with i < j matches,
  giving C(4, 2) = 4 * 3 / 2 = 6 good pairs.
```

<figure>
<img src="../figures/ch03_number_of_good_pairs.svg" alt="Number of Good Pairs diagram"/>
</figure>

## Intuition: Accumulating Pairs Incrementally

Consider `nums = [1, 2, 3, 1, 1, 3]`. Imagine scanning from left to right and asking, at each element, how many identical values have already appeared to its left. The first `1`, `2`, and `3` have zero earlier matches. When the second `1` arrives at index `3`, one earlier `1` exists, forming `1` new pair `(0, 3)`. When the third `1` arrives at index `4`, two earlier `1`s exist, forming `2` new pairs `(0, 4)` and `(3, 4)`. Finally, the second `3` at index `5` matches one earlier `3`, forming `1` new pair `(2, 5)`, for a total of `1 + 2 + 1 = 4` good pairs.

By contrast, for an array of length $n$, a brute-force enumeration checks every ordered pair of indices $(i, j)$ with $0 \le i < j < n$ and increments a counter whenever `nums[i] == nums[j]`. That nested loop examines $\binom{n}{2} = \frac{n(n - 1)}{2}$ pairs, resulting in $O(n^2)$ time.

The quadratic bound is unnecessary because the exact position of an earlier index $i$ does not matter once its value $v = \text{nums}[i]$ is known. If a distinct value $v$ occurs $f_v$ times across the entire array, those $f_v$ occurrences form exactly $\binom{f_v}{2} = \frac{f_v(f_v - 1)}{2}$ valid pairs $(i, j)$ with $i < j$. Indexing the occurrences of $v$ by the count $k$ of earlier occurrences already seen ($0 \le k \le f_v - 1$), the triangular-number identity decomposes this pair count into an incremental sum:

$$
\binom{f_v}{2} = \sum_{k = 0}^{f_v - 1} k = 0 + 1 + 2 + \dots + (f_v - 1).
$$

In the algorithm, each term $k$ in this sum is added directly to `goodPairs` when the $(k + 1)$-th occurrence of $v$ is visited, right before incrementing `counts[v]` from $k$ to $k + 1$.

This decomposition converts the two-pass frequency formula into a single left-to-right pass. When the scan arrives at index $j$ with value $v = \text{nums}[j]$, the frequency table `counts[v]` holds the exact number of prior indices $i < j$ that satisfy `nums[i] == v`. Every such prior index forms one new valid pair with $j$. Adding `counts[v]` to `goodPairs` and then incrementing `counts[v]` by one accumulates the exact sum $\sum_{k=0}^{f_v - 1} k$ for every distinct value $v$ simultaneously in $O(n)$ expected time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Before processing <code>nums[j]</code>, <code>counts[v]</code> equals the number of prior indices <code>i &lt; j</code> with <code>nums[i] == v</code>. Adding <code>counts[nums[j]]</code> to the running total before incrementing <code>counts[nums[j]]</code> counts every valid pair <code>(i, j)</code> exactly once at its right endpoint <code>j</code>.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

The order of the two updates inside the loop is strict: <code>goodPairs += count</code> must precede <code>counts[num] = count + 1</code>. Reversing those two statements would pair each element with itself, overcounting the result by <code>n</code>. For inputs with all distinct elements (or length 1), <code>count</code> is always <code>0</code> before each update and the function returns <code>0</code>.

</div>

The table below traces `nums = [1, 2, 3, 1, 1, 3]` step by step:

| Index `j` | `num = nums[j]` | Prior `counts[num]` | New Pairs Formed | `goodPairs` (after) | `counts` Map (after) |
| :---: | :---: | :---: | :---: | :---: | :--- |
| `0` | `1` | `0` | none | `0` | `{1: 1}` |
| `1` | `2` | `0` | none | `0` | `{1: 1, 2: 1}` |
| `2` | `3` | `0` | none | `0` | `{1: 1, 2: 1, 3: 1}` |
| `3` | `1` | `1` | `(0, 3)` | `1` | `{1: 2, 2: 1, 3: 1}` |
| `4` | `1` | `2` | `(0, 4), (3, 4)` | `3` | `{1: 3, 2: 1, 3: 1}` |
| `5` | `3` | `1` | `(2, 5)` | `4` | `{1: 3, 2: 1, 3: 2}` |

The single-pass accumulation implements this recurrence directly:

```kotlin
var goodPairs = 0
val counts = mutableMapOf<Int, Int>()

for (num in nums) {
    val count = counts.getOrDefault(num, 0)
    goodPairs += count
    counts[num] = count + 1
}
```

## Approach 1: Running-Frequency Sum (Optimal)

```kotlin
class NumberOfGoodPairs {
    /**
     * @param nums input array
     * @return     number of equal pairs
     */
    fun numIdenticalPairs(nums: IntArray): Int {
        var goodPairs = 0
        val counts = mutableMapOf<Int, Int>()

        for (num in nums) {
            val count = counts.getOrDefault(num, 0)
            goodPairs += count
            counts[num] = count + 1
        }
        return goodPairs
    }
}
```

```java
import java.util.*;

public class NumberOfGoodPairs {
    /**
     * @param nums input array
     * @return     number of equal pairs
     */
    public int numIdenticalPairs(int[] nums) {
        int pairs = 0;
        Map<Integer, Integer> counts = new HashMap<>();

        for (int num : nums) {
            int count = counts.getOrDefault(num, 0);
            pairs += count;
            counts.put(num, count + 1);
        }

        return pairs;
    }
}
```

```cpp
#include <vector>
#include <unordered_map>

class NumberOfGoodPairs {
public:
    /**
     * @param nums input array
     * @return     number of equal pairs
     */
    int numIdenticalPairs(std::vector<int>& nums) {
        int pairs = 0;
        std::unordered_map<int, int> counts;

        for (int num : nums) {
            pairs += counts[num];
            counts[num]++;
        }

        return pairs;
    }
};
```

```python
def num_identical_pairs(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     number of equal pairs
    """
    pairs = 0
    counts = {}

    for num in nums:
        pairs += counts.get(num, 0)
        counts[num] = counts.get(num, 0) + 1

    return pairs
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param nums input array
    /// @return     number of equal pairs
    pub fn num_identical_pairs(nums: Vec<i32>) -> i32 {
        let mut counts: HashMap<i32, i32> = HashMap::new();
        let mut pairs = 0;

        for num in nums {
            let c = counts.entry(num).or_insert(0);
            pairs += *c;
            *c += 1;
        }

        pairs
    }
}
```

## Dry Run

**Input:** `nums = [1,2,3,1,1,3]`.

```
1: 0 pairs, count 1.  2: 0.  3: 0.
1: 1 pair, count 2.  1: 2 pairs, count 3.  3: 1 pair, count 2.
Output: 1+2+1 = 4 ✓
```

## Complexity

**Time.** Letting $n$ denote the length of `nums`, the algorithm makes one linear pass with $O(1)$ expected hash table operations per element:

$$
T(n) = O(n)
$$

Each array element triggers one frequency lookup, one integer addition to `goodPairs`, and one frequency increment.

**Space.** The hash table stores at most $n$ distinct keys:

$$
S(n) = O(n)
$$

In the worst case where all $n$ elements are distinct, `counts` holds one entry per element.

## Variants and Follow-Ups

- **Interview follow-up:** "Why does the running sum produce the exact pair count?" If a value $v$ appears $f$ times, the $k$-th occurrence ($0$-indexed) adds $k$ to the total. Summing $0 + 1 + \dots + (f - 1)$ yields $\binom{f}{2} = \frac{f(f - 1)}{2}$ in a single pass without a separate combinatorial step.
