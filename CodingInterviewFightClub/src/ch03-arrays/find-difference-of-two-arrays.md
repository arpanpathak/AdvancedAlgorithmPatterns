# 3.44 Find Difference Of Two Arrays

> **Source:** [`src/main/kotlin/array/hashtable/FindDifferenceOfTwoArrays.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/FindDifferenceOfTwoArrays.kt)
> **Pattern:** set subtraction · **Core page**

## The Problem

Given two 0-indexed integer arrays `nums1` and `nums2`, return a two-element list `[onlyInNums1, onlyInNums2]` where the first list contains all distinct integers present in `nums1` but absent from `nums2`, and the second list contains all distinct integers present in `nums2` but absent from `nums1`.

- Constraints: $1 \le n, m \le 1000$.

## Examples

```
Example 1
Input:  nums1 = [1, 2, 3], nums2 = [2, 4, 6]
Output: [[1, 3], [4, 6]]
Explanation: Value 2 is shared by both arrays and excluded. Distinct integers in
  nums1 absent from nums2 are [1, 3]; distinct integers in nums2 absent from nums1 are [4, 6].

Example 2
Input:  nums1 = [1, 2, 3, 3], nums2 = [1, 1, 2, 2]
Output: [[3], []]
Explanation: Values 1 and 2 appear in both arrays. Value 3 appears twice in nums1
  and is absent from nums2, so the first list contains [3] once (deduplicated).
  Every value in nums2 appears in nums1, so the second list is empty [].
```

<figure>
<img src="../figures/ch03_find_difference_of_two_arrays.svg" alt="Find Difference Of Two Arrays diagram"/>
</figure>

## Intuition: Bidirectional Set Difference

On the example `nums1 = [1, 2, 3]` and `nums2 = [2, 4, 6]`, the shared value `2` belongs to both arrays and is omitted from both output lists, leaving `[1, 3]` exclusively in `nums1` and `[4, 6]` exclusively in `nums2`, so the result is `[[1, 3], [4, 6]]`. Even if an input array repeats an exclusive value (such as `3` appearing twice in `[1, 2, 3, 3]`), the output must list each qualifying integer once.

Let $n = |\text{nums1}|$ and $m = |\text{nums2}|$ denote the lengths of the two input arrays. A brute-force baseline iterates over each element of `nums1`, linearly scans `nums2` to test membership, and checks whether the value was already added to the output list, repeating the same nested scan in reverse for `nums2`. That strategy requires $O(n \cdot m)$ time and entangles membership queries with manual deduplication.

Formally, let $S_1 = \{x \mid x \in \text{nums1}\}$ and $S_2 = \{y \mid y \in \text{nums2}\}$ denote the sets of distinct integers in `nums1` and `nums2` (with sizes $|S_1| \le n$ and $|S_2| \le m$). The specification asks for the ordered pair of asymmetric set differences $(S_1 \setminus S_2,\; S_2 \setminus S_1)$. In the algorithm, inserting all elements of `nums1` and `nums2` into hash sets `set1` and `set2` collapses all duplicates upfront in $O(n + m)$ expected time and supports $O(1)$ expected-time membership checks. Scanning the distinct keys of `set1` and retaining those absent from `set2` produces $S_1 \setminus S_2$ in $O(|S_1|)$ expected time without duplicates, and the symmetric scan of `set2` against `set1` produces $S_2 \setminus S_1$ in $O(|S_2|)$ expected time.

<div class="callout keyidea">
<span class="label">Key idea</span> Converting both arrays into hash sets $S_1$ and $S_2$ enforces deduplication upfront and reduces membership testing to $O(1)$ expected time, allowing both asymmetric differences $S_1 \setminus S_2$ and $S_2 \setminus S_1$ to be computed in $O(n + m)$ expected time.
</div>

```kotlin
val set1 = nums1.toSet()
val set2 = nums2.toSet()

return listOf(
    set1.subtract(set2).toList(),
    set2.subtract(set1).toList()
)
```

<div class="callout warn">
<span class="label">Boundary Condition</span> Iterating over the raw input array <code>nums1</code> while checking membership in <code>set2</code> (without deduplicating <code>nums1</code> first) emits duplicate values whenever an element appears multiple times in <code>nums1</code> and zero times in <code>nums2</code> (for instance, <code>nums1 = [1, 2, 3, 3]</code> and <code>nums2 = [1, 1, 2, 2]</code> must return <code>[[3], []]</code> rather than <code>[[3, 3], []]</code>). Converting both inputs to sets before subtracting prevents duplicates and handles disjoint or identical inputs cleanly.
</div>

Tracing `nums1 = [1, 2, 3, 3]` and `nums2 = [2, 4, 6, 4]` illustrates how set construction collapses duplicates before each asymmetric difference is evaluated:

| Stage | Operation | Input / Elements Inspected | Resulting Collection |
|---|---|---|---|
| 1 | Build `set1` | `[1, 2, 3, 3]` | `{1, 2, 3}` |
| 2 | Build `set2` | `[2, 4, 6, 4]` | `{2, 4, 6}` |
| 3 | Compute `set1 - set2` | `1` (absent), `2` (in `set2`), `3` (absent) | `[1, 3]` |
| 4 | Compute `set2 - set1` | `2` (in `set1`), `4` (absent), `6` (absent) | `[4, 6]` |
| 5 | Combine output | `listOf([1, 3], [4, 6])` | `[[1, 3], [4, 6]]` |

## Approach 1: Set Subtraction (Reference Implementation, Optimal)

```kotlin
class FindDifferenceOfTwoArrays {
    /**
     * @param nums1 first array
     * @param nums2 second array
     * @return      [only in 1, only in 2]
     */
    fun findDifference(nums1: IntArray, nums2: IntArray): List<List<Int>> {
        val set1 = nums1.toSet()
        val set2 = nums2.toSet()

        return listOf(set1.subtract(set2).toList(), set2.subtract(set1).toList())
    }
}
```

```java
import java.util.*;

public class FindDifferenceOfTwoArrays {
    /**
     * @param nums1 first array
     * @param nums2 second array
     * @return      [only in 1, only in 2]
     */
    public List<List<Integer>> findDifference(int[] nums1, int[] nums2) {
        Set<Integer> s1 = new HashSet<>();
        Set<Integer> s2 = new HashSet<>();

        for (int n : nums1) s1.add(n);
        for (int n : nums2) s2.add(n);

        List<List<Integer>> result = new ArrayList<>();
        result.add(new ArrayList<>(s1));
        result.add(new ArrayList<>(s2));
        result.get(0).removeAll(s2);
        result.get(1).removeAll(s1);
        return result;
    }
}
```

```cpp
#include <vector>
#include <unordered_set>

class FindDifferenceOfTwoArrays {
public:
    /**
     * @param nums1 first array
     * @param nums2 second array
     * @return      [only in 1, only in 2]
     */
    std::vector<std::vector<int>> findDifference(std::vector<int>& nums1, std::vector<int>& nums2) {
        std::unordered_set<int> s1(nums1.begin(), nums1.end());
        std::unordered_set<int> s2(nums2.begin(), nums2.end());

        std::vector<std::vector<int>> result(2);

        for (int n : s1) if (!s2.count(n)) result[0].push_back(n);
        for (int n : s2) if (!s1.count(n)) result[1].push_back(n);
        return result;
    }
};
```

```python
def find_difference(nums1: list[int], nums2: list[int]) -> list[list[int]]:
    """
    @param nums1: first array
    @param nums2: second array
    @return:      [only in 1, only in 2]
    """
    s1, s2 = set(nums1), set(nums2)
    return [list(s1 - s2), list(s2 - s1)]
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param nums1 first array
    /// @param nums2 second array
    /// @return      [only in 1, only in 2]
    pub fn find_difference(nums1: Vec<i32>, nums2: Vec<i32>) -> Vec<Vec<i32>> {
        let s1: HashSet<i32> = nums1.into_iter().collect();
        let s2: HashSet<i32> = nums2.into_iter().collect();

        vec![
            s1.difference(&s2).map(|&x| x).collect(),
            s2.difference(&s1).map(|&x| x).collect(),
        ]
    }
}
```

## Detailed Code Analysis

```kotlin
val set1 = nums1.toSet()
val set2 = nums2.toSet()
return listOf(set1.subtract(set2).toList(), set2.subtract(set1).toList())
```

The specification requests two collections: distinct integers present exclusively in `nums1`, and distinct integers present exclusively in `nums2`. Formally, if $S_1$ and $S_2$ denote the underlying sets of `nums1` and `nums2`, the required output is the ordered pair $(S_1 \setminus S_2, S_2 \setminus S_1)$.

Converting both arrays via `nums1.toSet()` and `nums2.toSet()` serves two purposes simultaneously. First, it collapses duplicate occurrences (ensuring that an input such as `[1, 1, 2]` contributes `1` at most once), which prevents duplicate entries from leaking into the output lists. Second, it enables constant expected-time membership testing for each subtraction. Computing `set1.subtract(set2)` retains every element of $S_1$ absent from $S_2$ in $O(|S_1|)$ expected time, while `set2.subtract(set1)` independently computes the symmetric counterpart in $O(|S_2|)$ expected time.

By contrast, scanning the raw arrays with nested loops requires $O(n \cdot m)$ time and still demands additional deduplication logic to suppress repeated values. Materializing hash sets resolves both membership testing and deduplication in $O(n + m)$ expected time.

For `nums1 = [1,2,3]` and `nums2 = [2,4,6]`, the differences evaluate to $S_1 \setminus S_2 = \{1, 3\}$ and $S_2 \setminus S_1 = \{4, 6\}$, producing `[[1,3],[4,6]]`.

## Dry Run

**Input:** `nums1 = [1,2,3], nums2 = [2,4,6]`.

```
s1 = {1,2,3}, s2 = {2,4,6}.
only1 = {1,3}, only2 = {4,6}.
Output: [[1,3],[4,6]]
```

## Complexity

**Time.** Constructing both hash sets and performing two linear-time set subtractions takes $O(n + m)$ expected time:

$$
T(n, m) = O(n + m)
$$

**Space.** Storing the two hash sets requires memory proportional to the total number of distinct elements:

$$
S(n, m) = O(n + m)
$$

## Variants and Follow-Ups

- **Intersection Of Two Arrays** ([10.29](../ch10-hash-tables/intersection-of-two-arrays.md)): computes the set intersection $S_1 \cap S_2$ instead of the asymmetric differences.
- **Interview follow-up:** "Why convert both arrays to sets before computing the difference?" Raw arrays may contain repeated elements that would appear multiple times in the difference if scanned directly; converting to sets enforces the distinctness requirement prior to subtraction.
