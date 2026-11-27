# 10.13 Unique Number Of Occurrences

> **Source:** [`src/main/kotlin/array/hashtable/UniqueNumberOfOccurences.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/UniqueNumberOfOccurences.kt)
> **Pattern:** frequency map + set-size check · **Core page**

## The Problem

Given an integer array `arr`, return `true` if the **number of occurrences** of each distinct value in `arr` is unique (no two distinct values appear the same number of times), and `false` otherwise.

- Constraints: $1 \le n \le 1000$; values fit in a 32-bit signed integer.

## Examples

```
Example 1
Input:  arr = [1, 2, 2, 1, 1, 3]
Output: true
Explanation:
  Occurrence counts are {1: 3, 2: 2, 3: 1}.
  There are 3 distinct values and 3 distinct counts {3, 2, 1}, so no two
  values share the same frequency, returning true.

Example 2
Input:  arr = [1, 2]
Output: false
Explanation:
  Occurrence counts are {1: 1, 2: 1}.
  Both 1 and 2 appear once, so the frequency set {1} has size 1 < 2,
  returning false.
```

<figure>
<img src="../figures/ch10_unique_number_of_occurrences.svg" alt="Unique Number Of Occurrences diagram"/>
</figure>

## Intuition: Frequency Counting and Set-Cardinality Comparison

Compare `arr = [1, 2, 2, 1, 1, 3]` with `arr = [1, 2]`. Counting occurrences in `[1, 2, 2, 1, 1, 3]` gives `{1: 3, 2: 2, 3: 1}`: there are `3` distinct keys and `3` distinct counts `{3, 2, 1}`, so the counts are unique (`true`). By contrast, `[1, 2]` gives `{1: 1, 2: 1}`: there are `2` distinct keys, but collapsing the counts into a set `{1}` shrinks the count size to `1 < 2`, immediately revealing a collision (`false`).

For an array of length $n$, counting the multiplicity of each element by rescanning the input array for every index requires $\Theta(n^2)$ time. Sorting the array groups equal values in $O(n \log n)$ time, after which sorting the resulting frequency list detects duplicate counts in $O(k \log k)$ time (where $k$ is the number of distinct values), still exceeding the linear $O(n)$ bound achievable with hashing.

Formalizing uniqueness in set-theoretic terms motivates the one-line check. Let $D$ denote the finite set of distinct values in `arr`, let $f : D \to \mathbb{Z}^+$ map each value $v \in D$ to its positive occurrence count, and let $f(D)$ denote the set of all resulting counts (the image of $D$). The problem asks whether $f$ is injective (one-to-one). For any finite domain $D$, $f$ is injective if and only if the cardinality of its image equals the cardinality of its domain:

$$|f(D)| = |D|$$

In the algorithm, this cardinality criterion means populating a hash map yields $|D| = \text{map.size}$ and inserting the map's values into a hash set yields $|f(D)|$, deciding uniqueness via `map.values.toSet().size == map.size` in $O(n)$ expected time.

<div class="callout keyidea">
<span class="label">Key idea</span>

On a finite set $D$ of distinct array elements, the frequency mapping $f : D \to \mathbb{Z}^+$ is injective if and only if $|f(D)| = |D|$. Building a frequency map followed by a set-cardinality comparison (`map.values.toSet().size == map.size`) decides uniqueness in $O(n)$ expected time without sorting.

</div>

<div class="callout warn">
<span class="label">Constant offset invariance in Kotlin</span>

In the Kotlin implementation below, `map.getOrPut(num) { 1 } + 1` initializes each entry with an additive shift of $+1$, storing $\text{count} + 1$ rather than $\text{count}$. Because the translation $c \mapsto c + 1$ is a bijection on $\mathbb{Z}$, injectivity is preserved and the cardinality test `map.values.toSet().size == map.size` produces the exact same Boolean result.

</div>

Comparing the positive example `arr = [1, 2, 2, 1, 1, 3]` with the collision example `arr = [1, 2]` shows how cardinality contraction detects duplicate counts:

| Input `arr` | Frequency map `map` | Domain size $|D|$ | Frequency set $f(D)$ | Image size $|f(D)|$ | Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `[1, 2, 2, 1, 1, 3]` | `{1: 3, 2: 2, 3: 1}` | `3` | `{3, 2, 1}` | `3` | `true` ($3 = 3$) |
| `[1, 2]` | `{1: 1, 2: 1}` | `2` | `{1}` | `1` | `false` ($1 < 2$) |

The solution decomposes into two steps:

1. **Count occurrences:** Build a frequency map `value -> count`, as in the counting pattern from [10.12](rank-transform-of-an-array.md).
2. **Verify distinctness:** Insert all frequency values into a set and test `map.values.toSet().size == map.size`.

**Why comparing set size to map size suffices.** The map contains one frequency entry per distinct value in `arr`. Converting those frequencies to a `Set` deduplicates any repeated counts. The set cardinality equals the map size if and only if every frequency is distinct; any collision reduces the set size strictly below the map size.

## Approach 1: Frequency Map and Set (Optimal)

```kotlin
class UniqueNumberOfOccurences {
    /**
     * @param arr input array
     * @return    true iff every frequency occurs exactly once
     */
    fun uniqueOccurrences(arr: IntArray): Boolean {
        val map = mutableMapOf<Int, Int>()

        for (num in arr) {
            map[num] = map.getOrPut(num) { 1 } + 1     // count with a one-liner
        }

        return map.values.toSet().size == map.size     // all counts distinct?
    }
}
```

```java
import java.util.*;

public class UniqueNumberOfOccurrences {
    /**
     * @param arr input array
     * @return    true iff every frequency occurs exactly once
     */
    public boolean uniqueOccurrences(int[] arr) {
        Map<Integer, Integer> count = new HashMap<>();

        for (int num : arr) count.merge(num, 1, Integer::sum);

        return count.values().stream().distinct().count() == count.size();
    }
}
```

```cpp
#include <unordered_map>
#include <unordered_set>
#include <vector>

class UniqueNumberOfOccurrences {
public:
    /**
     * @param arr input array
     * @return    true iff every frequency occurs exactly once
     */
    bool uniqueOccurrences(std::vector<int>& arr) {
        std::unordered_map<int, int> count;

        for (int num : arr) count[num]++;

        std::unordered_set<int> freq;

        for (auto& [_, c] : count) freq.insert(c);
        return freq.size() == count.size();
    }
};
```

```python
def unique_occurrences(arr: list[int]) -> bool:
    """
    @param arr: input array
    @return:    true iff every frequency occurs exactly once
    """
    from collections import Counter
    counts = Counter(arr)
    return len(set(counts.values())) == len(counts)
```

```rust
use std::collections::{HashMap, HashSet};

impl Solution {
    /// @param arr input array
    /// @return    true iff every frequency occurs exactly once
    pub fn unique_occurrences(arr: Vec<i32>) -> bool {
        let mut count = HashMap::new();

        for num in arr {
            *count.entry(num).or_insert(0) += 1;
        }

        let freq: HashSet<i32> = count.values().map(|&v| v).collect();
        freq.len() == count.len()
    }
}
```

## Dry Run

**Input:** `arr = [1,2,2,1,1,3]`.

```
counts: 1 -> 3, 2 -> 2, 3 -> 1.
values = [3,2,1].  toSet() = {3,2,1} (size 3).  map size = 3.

3 == 3 -> true ✓

Input: arr = [1,2]: counts 1 -> 1, 2 -> 1.  values = [1,1].  toSet() = {1} (size 1).
1 != 2 -> false ✓
```

When all counts are distinct, deduplication preserves the cardinality; when two values share a count, the set contracts and the equality test returns `false`.

## Complexity

**Time.** One pass to build the frequency map and one pass over its values to populate the set:

$$
T(n) = O(n)
$$

**Space.** The frequency map and the frequency set:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Rank Transform Of An Array** ([10.12](rank-transform-of-an-array.md)): belongs to the same value-mapping family, assigning shared ranks instead of checking count uniqueness.
- **Degree Of An Array** (`array/hashtable/DegreeOfAnArray.kt`): augments the frequency map with first and last occurrence indices.
- **Interview follow-up:** "Why compare set size to map size instead of writing an explicit duplicate-check loop?" A set's cardinality equals the length of its source collection if and only if no elements repeat, making `values.toSet().size == map.size` a direct declarative test for uniqueness.
