# 10.29 Intersection Of Two Arrays

> **Source:** [`src/main/kotlin/hashtable/IntersectionOfTwoArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/hashtable/IntersectionOfTwoArray.kt)
> **Pattern:** set intersection · **Core page**

## The Problem

Given two integer arrays `nums1` of length $n$ and `nums2` of length $m$, return an array containing their **set intersection**: every integer that appears in both `nums1` and `nums2`, with each common value included **exactly once** (duplicates removed). The elements of the returned array may appear in any order. If the two arrays share no common elements, return an empty array `[]`.

- Constraints: $0 \le n, m \le 1000$; $0 \le \text{nums1}[i], \text{nums2}[j] \le 1000$.

## Examples

```
Example 1
Input:  nums1 = [1, 2, 2, 1], nums2 = [2, 2]
Output: [2]
Explanation:
  Distinct elements of nums1 are {1, 2}; distinct elements of nums2 are {2}.
  Their intersection is {1, 2} intersect {2} = {2}, returned once as [2].

Example 2
Input:  nums1 = [4, 9, 5], nums2 = [9, 4, 9, 8, 4]
Output: [9, 4]
Explanation:
  Distinct elements of nums1 are {4, 5, 9}; distinct elements of nums2 are {4, 8, 9}.
  The common elements are 4 and 9 (either [9, 4] or [4, 9] is valid).
```

<figure>
<img src="../figures/ch10_intersection_of_two_arrays.svg" alt="Intersection Of Two Arrays diagram"/>
</figure>

## Intuition: Index the First Array, Filter the Second, and Deduplicate

Consider `nums1 = [4, 9, 5]` and `nums2 = [9, 4, 9, 8, 4]`. Storing the distinct elements of `nums1` in a hash set yields `first = {4, 9, 5}`. Scanning `nums2` left to right then tests each element in $O(1)$ time: `9` and `4` match `first` and enter the result set `{9, 4}`, the repeated `9` leaves `{9, 4}` unchanged, `8` misses `first`, and the repeated `4` leaves `{9, 4}` unchanged, producing `[9, 4]` without sorting or nested scans.

For input arrays of lengths $n$ (`nums1`) and $m$ (`nums2`), testing every element of `nums2` by scanning `nums1` linearly requires $O(n \cdot m)$ time and still requires an explicit deduplication pass to eliminate repeated matches. Sorting both arrays and advancing two merge pointers lowers the time complexity to $O(n \log n + m \log m)$, but pays comparison-sorting overhead even though the output specification imposes no ordering constraint.

Let $A$ and $B$ denote the sets of distinct values in `nums1` and `nums2`, respectively. The set-theoretic intersection $A \cap B = \{x \in B \mid x \in A\}$ (every value $x$ appearing in both $B$ and $A$) depends strictly on membership and is invariant to element multiplicity and input order. In the algorithm, materializing $A$ as a hash set $S_1$ (`first`) collapses internal duplicates in `nums1` and reduces every membership test $x \in S_1$ to $O(1)$ expected time; accumulating matches into a second hash set $S_{\cap}$ (`intersectionSet`) exploits set idempotence ($S_{\cap} \cup \{x\} = S_{\cap}$ whenever $x \in S_{\cap}$) so that repeated common values in `nums2` are emitted once.

<div class="callout keyidea">
<span class="label">Key idea</span>

Materializing `nums1` as a hash set turns each membership test during the linear scan of `nums2` into an $O(1)$ expected-time lookup, while accumulating matches in a second set enforces output uniqueness in $O(n + m)$ expected total time.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Appending matches directly to a dynamic array instead of a result set fails whenever a common element appears multiple times in `nums2` (for example, `nums2 = [2, 2]` would emit `[2, 2]`). When one input array is substantially larger than the other, building the lookup set from the shorter array reduces auxiliary space from $O(n)$ to $O(\min(n, m))$.

</div>

Tracing `nums1 = [4, 9, 5]` and `nums2 = [9, 4, 9, 8, 4]` after constructing `first = {4, 9, 5}` demonstrates membership filtering and idempotent deduplication:

| Step | `num` in `nums2` | `num in first` | Action | `intersectionSet` |
| :--- | :--- | :--- | :--- | :--- |
| 0 | *(init)* | `n/a` | Index `nums1` into `first = {4, 9, 5}` | `{}` |
| 1 | `9` | `true` | Insert `9` | `{9}` |
| 2 | `4` | `true` | Insert `4` | `{9, 4}` |
| 3 | `9` | `true` | Already present (no change) | `{9, 4}` |
| 4 | `8` | `false` | Skip | `{9, 4}` |
| 5 | `4` | `true` | Already present (no change) | `{9, 4}` |

```kotlin
val first = nums1.toMutableSet()
val intersectionSet = mutableSetOf<Int>()

for (num in nums2) {
    if (first.contains(num)) {
        intersectionSet.add(num)
    }
}
return intersectionSet.toIntArray()
```

Inserting every element of `nums1` into a hash set supports $O(1)$ expected-time membership queries while scanning `nums2`. Collecting matches into a second set eliminates duplicate values that appear multiple times in `nums2` (such as `2` appearing twice in `[2, 2]`).

## Approach 1: Set Intersection (Reference Implementation, Optimal)

## Approach 2: Sort and Two Pointers ($O(n \log n + m \log m)$ Time, $O(1)$ Auxiliary Space)

Sort both arrays and advance two pointers in merge order, appending each common value once while skipping adjacent duplicates.

```kotlin
class IntersectionOfTwoArray {
    /**
     * @param nums1 first array
     * @param nums2 second array
     * @return      distinct common values
     */
    fun intersection(nums1: IntArray, nums2: IntArray): IntArray {
        val first = nums1.toMutableSet()
        val intersectionSet = mutableSetOf<Int>()

        for (num in nums2) {
            if (first.contains(num)) {
                intersectionSet.add(num)
            }
        }
        return intersectionSet.toIntArray()
    }
}
```

```java
import java.util.*;

public class IntersectionOfTwoArrays {
    /**
     * @param nums1 first array
     * @param nums2 second array
     * @return      distinct common values
     */
    public int[] intersection(int[] nums1, int[] nums2) {
        Set<Integer> first = new HashSet<>();

        for (int num : nums1) first.add(num);

        Set<Integer> result = new HashSet<>();

        for (int num : nums2) {
            if (first.contains(num)) result.add(num);
        }

        int[] out = new int[result.size()];
        int i = 0;

        for (int num : result) out[i++] = num;
        return out;
    }
}
```

```cpp
#include <vector>
#include <unordered_set>

class IntersectionOfTwoArrays {
public:
    /**
     * @param nums1 first array
     * @param nums2 second array
     * @return      distinct common values
     */
    std::vector<int> intersection(std::vector<int>& nums1, std::vector<int>& nums2) {
        std::unordered_set<int> first(nums1.begin(), nums1.end());
        std::unordered_set<int> result;

        for (int num : nums2) {
            if (first.count(num)) result.insert(num);
        }

        return std::vector<int>(result.begin(), result.end());
    }
};
```

```python
def intersection(nums1: list[int], nums2: list[int]) -> list[int]:
    """
    @param nums1: first array
    @param nums2: second array
    @return:      distinct common values
    """
    return list(set(nums1) & set(nums2))
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param nums1 first array
    /// @param nums2 second array
    /// @return      distinct common values
    pub fn intersection(nums1: Vec<i32>, nums2: Vec<i32>) -> Vec<i32> {
        let first: HashSet<i32> = nums1.into_iter().collect();
        let second: HashSet<i32> = nums2.into_iter().collect();
        first.intersection(&second).map(|&x| x).collect()
    }
}
```

## Code Walkthrough

```kotlin
val first = nums1.toMutableSet()
val intersectionSet = mutableSetOf<Int>()
for (num in nums2) {
    if (first.contains(num)) {
        intersectionSet.add(num)
    }
}
return intersectionSet.toIntArray()
```

The algorithm proceeds in three stages:

- **`nums1.toMutableSet()` builds the membership table.** Answering whether an element of `nums2` appears in `nums1` takes $O(1)$ expected time per lookup. Converting `nums1` to a set also collapses its internal duplicates (`[1, 2, 2, 1]` becomes `{1, 2}`).
- **The loop filters `nums2` against `first`.** Each element of `nums2` is tested once with `first.contains(num)`, avoiding any repeated scans of `nums1`.
- **`intersectionSet.add(num)` enforces uniqueness.** Because `nums2` may contain repeated values (such as `[2, 2]`), storing matches in a set guarantees idempotence: inserting `2` twice retains a single copy.
- **Time-space tradeoff.** Building the lookup set and scanning `nums2` achieves $O(n + m)$ expected time at the cost of $O(n)$ extra space. By contrast, Approach 2 sorts both arrays in $O(n \log n + m \log m)$ time using $O(1)$ extra space (ignoring the output array and sort stack).

For `nums1 = [1, 2, 2, 1]` and `nums2 = [2, 2]`, `first` equals `{1, 2}`. The first `2` in `nums2` is present in `first` and inserted into `intersectionSet`; the second `2` is already present in `intersectionSet` and leaves the set unchanged, yielding `[2]`.

## Dry Run

**Input:** `nums1 = [1,2,2,1], nums2 = [2,2]`.

```
first = {1,2}.  nums2: 2 in first -> add.  2 again -> already there.
Output: [2] ✓
```

## Complexity

**Time.** One pass over `nums1` to populate the set and one pass over `nums2` to query membership:

$$
T(n, m) = O(n + m)
$$

**Space.** The hash set storing the distinct elements of `nums1` (plus at most $\min(n, m)$ elements in the intersection set):

$$
S(n, m) = O(n)
$$

## Variants and Follow-Ups

- **Intersection Of Two Arrays II**: the multiset variant, where each common element appears in the output as many times as the minimum of its frequencies in `nums1` and `nums2`.
- **Interview follow-up:** "Why are matches collected into a result set rather than a list?" Because `nums2` can contain duplicates while the specification requires distinct output elements, collecting into a set deduplicates matches before converting to an array.
