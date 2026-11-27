# 3.47 Divide Array Into Equal Pairs

> **Source:** [`src/main/kotlin/array/hashtable/DivideArrayIntoEqualPairs.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/DivideArrayIntoEqualPairs.kt)
> **Pattern:** even-frequency test · **Core page**

## The Problem

Given an integer array `nums` containing $2n$ elements, determine whether `nums` can be partitioned into $n$ pairs such that each element belongs to exactly one pair and the two elements in every pair are equal.

- Constraints: the array length is even ($2n$).

## Examples

```
Example 1
Input:  nums = [3, 2, 3, 2, 2, 2]
Output: true
Explanation: Value 3 appears 2 times and value 2 appears 4 times. Because every
  frequency is even, nums partitions cleanly into 3 equal pairs: (3, 3), (2, 2), and (2, 2).

Example 2
Input:  nums = [1, 2, 3, 4]
Output: false
Explanation: Each distinct value appears once (odd frequency), so no pair of equal
  elements can be formed.
```

<figure>
<img src="../figures/ch03_divide_array_into_equal_pairs.svg" alt="Divide Array Into Equal Pairs diagram"/>
</figure>

## Intuition: Frequency Parity Condition

In the example `nums = [3, 2, 3, 2, 2, 2]`, collecting identical elements yields two copies of `3` (forming one pair `(3, 3)`) and four copies of `2` (forming two pairs `(2, 2)`), leaving no element unmatched, so the output is `true`. In `nums = [1, 2, 3, 4]`, every distinct value appears once, so no equal pair can be formed and the output is `false`. Pairability depends on neither relative magnitude nor element positions; it depends exclusively on whether every distinct value appears an even number of times.

A sorting baseline orders `nums` in $O(n \log n)$ time (where $2n$ is the array length) and checks whether every adjacent pair at indices `(2k, 2k + 1)` for pair index $k \in \{0, \dots, n - 1\}$ holds equal values. Sorting performs unnecessary work because global order is irrelevant once per-value counts are known.

Formally, let $x$ denote any distinct value in `nums` and let $c_x$ denote its frequency (occurrence count). Because each pair requires two equal elements and every element must belong to exactly one pair, the copies of $x$ can be partitioned cleanly if and only if $c_x \equiv 0 \pmod 2$. If every distinct value satisfies $c_x = 2k_x$ for a positive integer $k_x$, partitioning each value's copies into $k_x$ identical pairs accounts for all $\sum_x 2k_x = 2n$ elements. Conversely, if any value has an odd count $c_x = 2k_x + 1$, at least one copy of $x$ remains unpaired regardless of how the remaining elements are grouped. Operationally, a single linear pass evaluates this parity invariant in $O(n)$ expected time by either incrementing `freqMap[x]` and testing `count % 2 == 0` for every recorded key, or toggling membership of `x` in an `unpaired` hash set (inserting on odd occurrences and removing on even occurrences) so that an empty set at termination confirms every value paired off completely.

<div class="callout keyidea">
<span class="label">Key idea</span> An array of length $2n$ can be partitioned into $n$ equal pairs if and only if every distinct element has even frequency ($c_x \bmod 2 = 0$). A single linear pass with a frequency map or a parity-toggling hash set decides pairability in $O(n)$ expected time.
</div>

In the Kotlin reference implementation, a single pass accumulates `freqMap[num]` for each value, after which `freqMap.values.all { it % 2 == 0 }` verifies that no key has an odd count:

```kotlin
val freqMap = mutableMapOf<Int, Int>()
for (num in nums) {
    freqMap[num] = freqMap.getOrDefault(num, 0) + 1
}
return freqMap.values.all { it % 2 == 0 }
```

<div class="callout warn">
<span class="label">Boundary Condition</span> Computing the bitwise XOR of all elements in <code>nums</code> is insufficient as a parity check. Although any pairable array has total XOR equal to <code>0</code>, non-pairable arrays such as <code>[1, 2, 3, 0]</code> also XOR to <code>0</code> because distinct values cancel across bit positions. Exact per-value frequency tracking (via a hash map, toggling hash set, or fixed-size frequency array when the value range is bounded) is required for correctness.
</div>

Tracing `nums = [3, 2, 3, 2, 2, 2]` compares the frequency-map state with the equivalent toggling-set state at every step:

| Step | `num` | `freqMap` After Step | Toggling `unpaired` Set After Step | Parity Status |
|---|---|---|---|---|
| 1 | `3` | `{3: 1}` | `{3}` | `3` is odd |
| 2 | `2` | `{3: 1, 2: 1}` | `{3, 2}` | `3, 2` are odd |
| 3 | `3` | `{3: 2, 2: 1}` | `{2}` | `3` is even, `2` is odd |
| 4 | `2` | `{3: 2, 2: 2}` | `{}` | all even |
| 5 | `2` | `{3: 2, 2: 3}` | `{2}` | `2` is odd |
| 6 | `2` | `{3: 2, 2: 4}` | `{}` | all even (`true`) |

## Approach 1: Even-Frequency Test (Reference Implementation, Optimal)

```kotlin
class DivideArrayIntoEqualPairs {
    /**
     * @param nums input array (even length)
     * @return     true iff pairable
     */
    fun divideArray(nums: IntArray): Boolean {
        val freqMap = mutableMapOf<Int, Int>()

        for (num in nums) {
            freqMap[num] = freqMap.getOrDefault(num, 0) + 1
        }
        return freqMap.values.all { it % 2 == 0 }
    }
}
```

```java
import java.util.*;

public class DivideArrayIntoEqualPairs {
    /**
     * @param nums input array (even length)
     * @return     true iff pairable
     */
    public boolean divideArray(int[] nums) {
        Set<Integer> unpaired = new HashSet<>();

        for (int num : nums) {
            if (!unpaired.add(num)) unpaired.remove(num);
        }

        return unpaired.isEmpty();
    }
}
```

```cpp
#include <vector>
#include <unordered_set>

class DivideArrayIntoEqualPairs {
public:
    /**
     * @param nums input array (even length)
     * @return     true iff pairable
     */
    bool divideArray(std::vector<int>& nums) {
        std::unordered_set<int> unpaired;

        for (int num : nums) {
            if (!unpaired.insert(num).second) unpaired.erase(num);
        }

        return unpaired.empty();
    }
};
```

```python
def divide_array(nums: list[int]) -> bool:
    """
    @param nums: input array (even length)
    @return:     true iff pairable
    """
    from collections import Counter
    return all(freq % 2 == 0 for freq in Counter(nums).values())
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param nums input array (even length)
    /// @return     true iff pairable
    pub fn divide_array(nums: Vec<i32>) -> bool {
        let mut unpaired: HashSet<i32> = HashSet::new();

        for num in nums {
            if !unpaired.insert(num) { unpaired.remove(&num); }
        }

        unpaired.is_empty()
    }
}
```

## Detailed Code Analysis

```kotlin
val freqMap = mutableMapOf<Int, Int>()
for (num in nums) {
    freqMap[num] = freqMap.getOrDefault(num, 0) + 1
}
return freqMap.values.all { it % 2 == 0 }
```

Partitioning an array into equal pairs imposes a strict parity invariant: every distinct value must appear an even number of times. If any value appears with odd multiplicity (for example, three copies of `2` and one copy of `3`), at least one copy remains unmatched after all identical pairs are formed. Consequently, the existence of a valid pairing is mathematically equivalent to every frequency being congruent to $0 \pmod 2$.

In the Kotlin reference implementation, the `for` loop constructs a frequency table `freqMap` mapping each distinct value to its occurrence count via `getOrDefault(num, 0) + 1`. Once the single linear pass completes, `freqMap.values.all { it % 2 == 0 }` evaluates the parity predicate across all recorded multiplicities, short-circuiting to `false` upon encountering the first odd count. Because every even count $2k$ (for a non-negative integer $k$) decomposes directly into $k$ equal pairs, this check is both necessary and sufficient.

The Java, C++, and Rust implementations encode the same parity invariant using a toggling hash set rather than an explicit frequency map. On each occurrence of a value `num`, the algorithm inserts `num` if absent and removes it if already present. Each appearance flips membership modulo $2$, so at termination the set contains precisely those values with odd multiplicity. The array is pairable if and only if the set is empty, avoiding integer counter storage altogether.

For `nums = [3,2,3,2,2,2]`, the recorded counts are `3 -> 2` and `2 -> 4`, both of which are even, yielding `true`. For `nums = [1,2,3,4]`, every distinct value has count `1`, which is odd, yielding `false`.

## Dry Run

**Input:** `nums = [3,2,3,2,2,2]`.

```
freqs: 3 -> 2, 2 -> 4. Both even -> true
Input: [1,2,3,4]: all counts equal 1 (odd) -> false
```

## Complexity

**Time.** Constructing the frequency map or toggling set requires one linear pass over the input with $O(1)$ expected hash-table operations per element:

$$
T(n) = O(n)
$$

**Space.** Storing counts or unpaired values for up to $n$ distinct elements requires linear auxiliary memory:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why does the toggling set correctly decide pairability without storing counts?" Each occurrence of a value toggles its membership in the set, maintaining the invariant that a value resides in the set if and only if it has been observed an odd number of times. An empty set after the pass proves that every value occurred an even number of times.
