# 3.43 Degree Of An Array

> **Source:** [`src/main/kotlin/array/hashtable/DegreeOfAnArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/DegreeOfAnArray.kt)
> **Pattern:** first-occurrence and frequency maps · **Core page**

## The Problem

The *degree* of a non-empty integer array `nums` is the maximum frequency of any of its elements. Return the smallest possible length of a contiguous subarray of `nums` that has the same degree as `nums`.

- Constraints: $n \le 5 \times 10^4$.

## Examples

```
Example 1
Input:  nums = [1, 2, 2, 3, 1]
Output: 2
Explanation: Element frequencies are {1: 2, 2: 2, 3: 1}, so the degree of nums is 2.
  Covering both occurrences of 1 requires [1, 2, 2, 3, 1] (length 5), while covering
  both occurrences of 2 requires [2, 2] (length 2). The minimum length is min(5, 2) = 2.

Example 2
Input:  nums = [1, 2, 2, 3, 1, 4, 2]
Output: 6
Explanation: Element frequencies are {1: 2, 2: 3, 3: 1, 4: 1}, so the degree is 3,
  attained uniquely by value 2. Its first index is 1 and its last index is 6, giving
  the shortest subarray [2, 2, 3, 1, 4, 2] of length 6 - 1 + 1 = 6.
```

<figure>
<img src="../figures/ch03_degree_of_an_array.svg" alt="Degree Of An Array diagram"/>
</figure>

## Intuition: Minimal Span of a Maximum-Frequency Value

Consider `nums = [1, 2, 2, 3, 1]`. Both `1` and `2` appear twice, so the array has degree `2`. Any contiguous subarray preserving degree `2` must contain both occurrences of `1` (spanning indices `0` through `4`, length `5`) or both occurrences of `2` (spanning indices `1` through `2`, length `2`); choosing `[2, 2]` yields the shortest valid length of `2`. Extending the input to `[1, 2, 2, 3, 1, 4, 2]` adds a third `2` at index `6`, raising the degree to `3`. Now `2` is the sole value achieving maximum frequency, so the shortest valid subarray must stretch from the first `2` at index `1` to the last `2` at index `6`, giving length `6 - 1 + 1 = 6`.

A direct baseline enumerates every contiguous subarray `nums[l..r]` with endpoints $0 \le l \le r < n$ in an array of length $n$, computes its maximum element frequency, and keeps the shortest subarray whose degree matches the global degree $d$ of `nums`. Evaluating all $O(n^2)$ subarrays requires $O(n^2)$ or $O(n^3)$ time, which is infeasible when $n = 5 \times 10^4$.

The structural observation that collapses the search space to linear time is that a subarray achieves the global degree $d$ if and only if it contains all $d$ occurrences of at least one value $x$ whose global frequency equals $d$. Any shorter subarray omits at least one occurrence of every degree-$d$ value, reducing its maximum frequency below $d$. Conversely, for any fixed value $x$ with first occurrence `first[x]` and last occurrence `last[x]`, the minimal contiguous subarray containing all occurrences of $x$ is the exact closed interval `[first[x], last[x]]`, whose length is `last[x] - first[x] + 1`. Rather than testing all endpoint pairs, the algorithm records `first[x]` and updates the running frequency and span of each value $x$ in a single pass.

<div class="callout keyidea">
<span class="label">Key idea</span> The shortest subarray matching the global degree $d$ equals $\min_{x : \text{count}[x] = d} (\text{last}[x] - \text{first}[x] + 1)$. Maintaining <code>first</code>, <code>count</code>, <code>maxFreq</code>, and <code>minLength</code> online updates both the degree and the optimal span in a single left-to-right pass.
</div>

During the single-pass scan at index `index` with value `num`, `first.putIfAbsent(num, index)` records the earliest index where `num` appeared without overwriting it on later visits. Incrementing `count[num]` yields the current frequency `freq`, and `index - first[num] + 1` gives the exact span from the first occurrence of `num` through the current index. Whenever `freq` strictly exceeds `maxFreq`, a new global degree has been discovered, so `minLength` resets unconditionally to this span. Whenever `freq == maxFreq`, `num` ties the current global degree, so `minLength` takes the minimum of its existing value and the new span.

```kotlin
val first = HashMap<Int, Int>()
val count = HashMap<Int, Int>()
var maxFreq = 0
var minLength = 0

for ((index, num) in nums.withIndex()) {
    first.putIfAbsent(num, index)
    val freq = (count[num] ?: 0) + 1
    count[num] = freq

    if (freq > maxFreq) {
        maxFreq = freq
        minLength = index - first[num]!! + 1
    } else if (freq == maxFreq) {
        minLength = minOf(minLength, index - first[num]!! + 1)
    }
}
return minLength
```

<div class="callout warn">
<span class="label">Boundary Condition</span> When <code>freq &gt; maxFreq</code>, <code>minLength</code> must be overwritten rather than compared with <code>minOf</code>, because the previous <code>minLength</code> belonged to a smaller degree and may be shorter than any valid span for the new higher degree. For example, in <code>[1, 2, 2, 3, 1, 4, 2]</code>, when <code>2</code> reaches frequency <code>3</code> at index <code>6</code>, the valid span expands from <code>2</code> (for degree <code>2</code>) to <code>6</code> (for degree <code>3</code>). For a single-element array, <code>maxFreq</code> becomes <code>1</code> and <code>minLength</code> becomes <code>0 - 0 + 1 = 1</code>.
</div>

Tracing `nums = [1, 2, 2, 3, 1, 4, 2]` shows how ties and strict degree increases update `maxFreq` and `minLength`:

| `index` | `num` | `first[num]` | `freq` | Current Span `index - first[num] + 1` | Branch Taken | `maxFreq` | `minLength` |
|---|---|---|---|---|---|---|---|
| `0` | `1` | `0` | `1` | `1` | `freq > maxFreq` | `1` | `1` |
| `1` | `2` | `1` | `1` | `1` | `freq == maxFreq` | `1` | `1` |
| `2` | `2` | `1` | `2` | `2` | `freq > maxFreq` | `2` | `2` |
| `3` | `3` | `3` | `1` | `1` | ignored | `2` | `2` |
| `4` | `1` | `0` | `2` | `5` | `freq == maxFreq` | `2` | `min(2, 5) = 2` |
| `5` | `4` | `5` | `1` | `1` | ignored | `2` | `2` |
| `6` | `2` | `1` | `3` | `6` | `freq > maxFreq` | `3` | `6` |

## Approach 1: Single-Pass First-Index and Frequency Maps (Reference Implementation, Optimal)

```kotlin
class DegreeOfAnArray {
    /**
     * @param nums input array
     * @return     smallest subarray with the array's degree
     */
    fun findShortestSubArray(nums: IntArray): Int {
        val first = HashMap<Int, Int>()
        val count = HashMap<Int, Int>()
        var maxFreq = 0
        var minLength = 0

        for ((index, num) in nums.withIndex()) {
            first.putIfAbsent(num, index)
            val freq = (count[num] ?: 0) + 1
            count[num] = freq

            if (freq > maxFreq) {
                maxFreq = freq
                minLength = index - first[num]!! + 1
            } else if (freq == maxFreq) {
                minLength = minOf(minLength, index - first[num]!! + 1)
            }
        }
        return minLength
    }
}
```

```java
import java.util.*;

public class DegreeOfAnArray {
    /**
     * @param nums input array
     * @return     smallest subarray with the array's degree
     */
    public int findShortestSubArray(int[] nums) {
        Map<Integer, Integer> first = new HashMap<>();
        Map<Integer, Integer> count = new HashMap<>();
        int degree = 0, length = 0;

        for (int i = 0; i < nums.length; i++) {
            first.putIfAbsent(nums[i], i);
            int freq = count.getOrDefault(nums[i], 0) + 1;
            count.put(nums[i], freq);

            if (freq > degree) {
                degree = freq;
                length = i - first.get(nums[i]) + 1;
            } else if (freq == degree) {
                length = Math.min(length, i - first.get(nums[i]) + 1);
            }
        }

        return length;
    }
}
```

```cpp
#include <vector>
#include <unordered_map>
#include <algorithm>

class DegreeOfAnArray {
public:
    /**
     * @param nums input array
     * @return     smallest subarray with the array's degree
     */
    int findShortestSubArray(std::vector<int>& nums) {
        std::unordered_map<int, int> first, count;
        int degree = 0, length = 0;

        for (int i = 0; i < (int)nums.size(); i++) {
            if (!first.count(nums[i])) first[nums[i]] = i;
            int freq = ++count[nums[i]];

            if (freq > degree) {
                degree = freq;
                length = i - first[nums[i]] + 1;
            } else if (freq == degree) {
                length = std::min(length, i - first[nums[i]] + 1);
            }
        }

        return length;
    }
};
```

```python
def find_shortest_sub_array(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     smallest subarray with the array's degree
    """
    first, count = {}, {}
    degree = 0
    length = 0

    for i, num in enumerate(nums):
        first.setdefault(num, i)
        freq = count.get(num, 0) + 1
        count[num] = freq

        if freq > degree:
            degree = freq
            length = i - first[num] + 1
        elif freq == degree:
            length = min(length, i - first[num] + 1)

    return length
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param nums input array
    /// @return     smallest subarray with the array's degree
    pub fn find_shortest_sub_array(nums: Vec<i32>) -> i32 {
        let mut first = HashMap::new();
        let mut count = HashMap::new();
        let (mut degree, mut length) = (0, 0);

        for (i, &num) in nums.iter().enumerate() {
            let start = *first.entry(num).or_insert(i);
            let freq = *count.entry(num).and_modify(|c| *c += 1).or_insert(1);
            let span = i - start + 1;

            if freq > degree {
                degree = freq;
                length = span;
            } else if freq == degree {
                length = length.min(span);
            }
        }
        length as i32
    }
}
```

## Dry Run

**Input:** `nums = [1,2,2,3,1]`.

```
i=0 (1): first 0, freq 1.  degree=1, len=1.
i=1 (2): first 1, freq 1.  len=min(1, 1)=1.
i=2 (2): freq 2 > 1 -> degree=2, len = 2-1+1 = 2.
i=3 (3): freq 1.
i=4 (1): freq 2 == degree -> len = min(2, 4-0+1=5) = 2.
Output: 2
```

## Complexity

**Time.** One linear pass with $O(1)$ expected hash table operations per element:

$$
T(n) = O(n)
$$

**Space.** Two hash maps storing at most $n$ distinct keys:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why must the `freq == degree` branch take the minimum span?" Multiple distinct values can tie for the maximum frequency; the optimal subarray corresponds to the tied value with the smallest distance between its first and last occurrences.
