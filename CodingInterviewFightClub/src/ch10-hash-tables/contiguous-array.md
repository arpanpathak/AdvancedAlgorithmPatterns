# 10.24 Contiguous Array

> **Source:** [`src/main/kotlin/array/prefixsum/ContiguousArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/prefixsum/ContiguousArray.kt)
> **Pattern:** prefix-sum map with first occurrence · **Core page**

## The Problem

Given a $0$-indexed binary array `nums` of length $n$ where every element is either `0` or `1`, return the maximum length of a **contiguous subarray** `nums[l..r]` ($0 \le l \le r < n$) that contains an equal number of `0`s and `1`s. If no non-empty subarray has equal counts of `0`s and `1`s, return `0`.

- Constraints: $1 \le n \le 10^5$; $\text{nums}[i] \in \{0, 1\}$.

## Examples

```
Example 1
Input:  nums = [0, 1]
Output: 2
Explanation:
  The entire array [0, 1] is a contiguous subarray containing one 0 and one 1.
  Its length is 2, which is the maximum possible.

Example 2
Input:  nums = [0, 1, 0]
Output: 2
Explanation:
  The balanced contiguous subarrays are nums[0..1] = [0, 1] (one 0, one 1)
  and nums[1..2] = [1, 0] (one 1, one 0), each of length 2.
  The full array [0, 1, 0] has two 0s and one 1, so it is unbalanced.

Example 3
Input:  nums = [0, 1, 0, 0, 1, 1]
Output: 6
Explanation:
  The full array contains three 0s (at indices 0, 2, 3) and three 1s
  (at indices 1, 4, 5), giving a balanced subarray of length 6.
```

<figure>
<img src="../figures/ch10_contiguous_array.svg" alt="Contiguous Array diagram"/>
</figure>

## Intuition: Map `0` to `-1` and Track First Prefix-Sum Occurrences

Consider `nums = [0, 1, 0, 0, 1, 1]`. Replace every `0` with a step down (`-1`) and every `1` with a step up (`+1`). Starting from height `0` before index `0`, the running height traces `0 -> -1 -> 0 -> -1 -> -2 -> -1 -> 0`. Whenever the walk returns to a height it has visited before, the steps in between must contain equally many `-1`s and `+1`s: returning to height `-1` at index `4` after first visiting `-1` at index `0` proves that the subarray `nums[1..4] = [1, 0, 0, 1]` is balanced with length `4 - 0 = 4`.

Testing all $\binom{n}{2}$ subarrays by maintaining running counts of `0`s and `1`s requires $\Theta(n^2)$ time, which fails to scale when $n = 10^5$. A standard two-pointer sliding window also breaks down because the balance predicate (`count(0) == count(1)`) is non-monotonic under window expansion and contraction: adding an element can move the count difference either toward or away from zero, leaving no greedy rule for advancing the left boundary.

Formalizing the height walk converts the two-variable balance condition into a single-variable zero-sum identity. Define the transformed value $a_t = -1$ when `nums[t] == 0` and $a_t = +1$ when `nums[t] == 1`, and let $P(k) = \sum_{t=0}^{k} a_t$ denote the running prefix sum through index $k$, with the empty prefix before index `0` defined as $P(-1) = 0$. For any earlier index $i$ and later index $j$ satisfying $-1 \le i < j < n$, the subarray `nums[i+1..j]` contains an equal number of `0`s and `1`s if and only if its transformed sum is zero:

$$
P(j) - P(i) = 0 \iff P(j) = P(i)
$$

In the algorithm, this equality means that whenever the running sum at index $j$ matches a value already stored in the hash map at index $i$, the slice `nums[i+1..j]` is balanced with length $j - i$. Because maximizing $j - i$ for a fixed right endpoint $j$ requires minimizing the left endpoint $i$, storing only the **earliest** index at which each prefix sum appears guarantees that the first lookup for $P(j)$ yields the longest possible balanced span ending at $j$. This adapts the prefix-sum frequency map from [Section 10.8](subarray-sum-equals-k.md) to track the minimum index rather than an occurrence count.

<div class="callout keyidea">
<span class="label">Key idea</span>

Re-encoding `0` as `-1` turns equal-count subarrays into zero-sum subarrays. Under this transformation, `nums[i+1..j]` is balanced if and only if $P(i) = P(j)$. Recording only the earliest index $i$ for each prefix sum $P(i)$ in a hash map ensures that every subsequent match at index $j$ maximizes $j - i$ in $O(1)$ expected time.

</div>

<div class="callout warn">
<span class="label">Sentinel initialization and immutability</span>

Two subtle errors break correctness. First, omitting the empty-prefix sentinel `map[0] = -1` causes the algorithm to miss every balanced subarray that starts at index `0` (for example, `nums = [0, 1]`, where $P(1) = 0$ must match $P(-1) = 0$ to yield length $1 - (-1) = 2$). Second, overwriting `map[sum]` when `sum` already exists discards the earliest index and strictly shortens future candidate spans; the map must insert `sum -> i` only on the first occurrence.

</div>

**State progression on `nums = [0, 1, 0, 0, 1, 1]`:**

| Index `i` | `nums[i]` | Delta | Prefix sum `P(i)` | In `map`? | Candidate length `i - map[P(i)]` | `maxLen` | `map` update |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `-1` | N/A | `0` | `0` | init | N/A | `0` | `{0: -1}` |
| `0` | `0` | `-1` | `-1` | no | N/A | `0` | insert `-1 -> 0` |
| `1` | `1` | `+1` | `0` | yes (`-1`) | `1 - (-1) = 2` | `2` | unchanged |
| `2` | `0` | `-1` | `-1` | yes (`0`) | `2 - 0 = 2` | `2` | unchanged |
| `3` | `0` | `-1` | `-2` | no | N/A | `2` | insert `-2 -> 3` |
| `4` | `1` | `+1` | `-1` | yes (`0`) | `4 - 0 = 4` | `4` | unchanged |
| `5` | `1` | `+1` | `0` | yes (`-1`) | `5 - (-1) = 6` | `6` | unchanged |

```kotlin
val map = mutableMapOf<Int, Int>()
var sum = 0
var maxLen = 0
map[0] = -1        // the empty prefix: sum 0 at index -1

for (i in nums.indices) {
    sum += if (nums[i] == 0) -1 else 1

    if (map.containsKey(sum)) {
        maxLen = maxOf(maxLen, i - map[sum]!!)   // balanced window between the two
    } else {
        map[sum] = i                              // first occurrence
    }
}
return maxLen
```

## Approach 1: Exhaustive Subarray Scan

Inspect every subarray and count `0`s and `1`s. This requires $O(n^2)$ time and does not scale to $n = 10^5$.

## Approach 2: Prefix-Sum First-Occurrence Map (Optimal)

```kotlin
class ContiguousArray {
    /**
     * @param nums binary array
     * @return     longest balanced subarray length
     */
    fun findMaxLength(nums: IntArray): Int {
        val map = mutableMapOf<Int, Int>()
        var sum = 0
        var maxLen = 0
        map[0] = -1

        for (i in nums.indices) {
            sum += if (nums[i] == 0) -1 else 1

            if (map.containsKey(sum)) {
                maxLen = maxOf(maxLen, i - map[sum]!!)
            } else {
                map[sum] = i
            }
        }
        return maxLen
    }
}
```

```java
import java.util.*;

public class ContiguousArray {
    /**
     * @param nums binary array
     * @return     longest balanced subarray length
     */
    public int findMaxLength(int[] nums) {
        Map<Integer, Integer> map = new HashMap<>();
        map.put(0, -1);
        int sum = 0, best = 0;

        for (int i = 0; i < nums.length; i++) {
            sum += nums[i] == 0 ? -1 : 1;

            if (map.containsKey(sum)) {
                best = Math.max(best, i - map.get(sum));
            } else {
                map.put(sum, i);
            }
        }

        return best;
    }
}
```

```cpp
#include <vector>
#include <unordered_map>

class ContiguousArray {
public:
    /**
     * @param nums binary array
     * @return     longest balanced subarray length
     */
    int findMaxLength(std::vector<int>& nums) {
        std::unordered_map<int, int> map;
        map[0] = -1;
        int sum = 0, best = 0;

        for (int i = 0; i < (int)nums.size(); i++) {
            sum += nums[i] == 0 ? -1 : 1;

            if (map.count(sum)) best = std::max(best, i - map[sum]);
            else map[sum] = i;
        }

        return best;
    }
};
```

```python
def find_max_length(nums: list[int]) -> int:
    """
    @param nums: binary array
    @return:     longest balanced subarray length
    """
    first = {0: -1}
    total = best = 0

    for i, num in enumerate(nums):
        total += -1 if num == 0 else 1

        if total in first:
            best = max(best, i - first[total])
        else:
            first[total] = i

    return best
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param nums binary array
    /// @return     longest balanced subarray length
    pub fn find_max_length(nums: Vec<i32>) -> i32 {
        let mut first = HashMap::from([(0, -1)]);
        let (mut sum, mut best) = (0, 0);

        for (i, &num) in nums.iter().enumerate() {
            sum += if num == 0 { -1 } else { 1 };

            if let Some(&j) = first.get(&sum) {
                best = best.max(i as i32 - j);
            } else {
                first.insert(sum, i as i32);
            }
        }

        best
    }
}
```

## Dry Run

**Input:** `nums = [0,1,0]`.

```
sum=0, map {0:-1}
i=0 (0): sum=-1.  not in map -> map[-1]=0.
i=1 (1): sum=0.  in map at -1 -> best = 1-(-1) = 2.
i=2 (0): sum=-1.  in map at 0 -> best = max(2, 2-0) = 2.

Output: 2 ✓
```

The repeated sum `-1` at indices `0` and `2` brackets the balanced subarray `[1, 0]`. The sentinel entry `map[0] = -1` ensures that balanced prefixes starting at index `0` (such as `[0, 1]`) are measured accurately.

## Complexity

**Time.** One linear pass over the array:

$$
T(n) = O(n)
$$

**Space.** The prefix-sum hash map stores at most $n + 1$ distinct sums:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Subarray Sum Equals K** ([10.8](subarray-sum-equals-k.md)): The frequency-map counterpart that counts subarrays with a target sum rather than maximizing length.
- **Encoding rationale:** Mapping `0` to `-1` and `1` to `+1` equates equal counts to a zero subarray sum, reducing the problem to finding the longest zero-sum subarray via prefix-sum repetition in a single pass.
