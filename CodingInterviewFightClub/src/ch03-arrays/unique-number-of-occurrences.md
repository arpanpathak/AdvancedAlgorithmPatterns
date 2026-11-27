# 3.46 Unique Number Of Occurrences

> **Source:** [`src/main/kotlin/array/hashtable/UniqueNumberOfOccurences.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/UniqueNumberOfOccurences.kt)
> **Pattern:** frequency-set distinctness · **Core page**

## The Problem

Given an integer array `arr`, determine whether the number of occurrences of each distinct value in the array is unique. Return `true` if no two distinct values share the same frequency, and `false` otherwise.

- Constraints: $1 \le n \le 1000$.

## Examples

```
Example 1
Input:  arr = [1, 2, 2, 1, 1, 3]
Output: true
Explanation: Value frequencies are {1: 3, 2: 2, 3: 1}. Because the counts 3, 2, and 1
  are all distinct, no two values share a frequency.

Example 2
Input:  arr = [1, 2]
Output: false
Explanation: Value frequencies are {1: 1, 2: 1}. Both 1 and 2 appear once, so the
  occurrence counts are not unique.
```

<figure>
<img src="../figures/ch03_unique_number_of_occurrences.svg" alt="Unique Number of Occurrences diagram"/>
</figure>

## Intuition: Distinctness of the Frequency Multiset

Consider `arr = [1, 2, 2, 1, 1, 3]`: tallying each distinct value yields three counts (`1` occurs `3` times, `2` occurs `2` times, and `3` occurs `1` time). Inserting those three counts `[3, 2, 1]` into a set preserves all `3` entries (`{3, 2, 1}`), matching the `3` distinct keys and confirming that every frequency is unique. By contrast, on `arr = [1, 2]`, both `1` and `2` occur `1` time; inserting the two counts `[1, 1]` into a set collapses them into `{1}` of size `1`, which is strictly smaller than the `2` distinct keys and immediately exposes a repeated frequency.

For an array of length $n$, a sorting-based baseline sorts `arr` in $O(n \log n)$ time so that equal elements form contiguous runs, collects the run lengths into a list, and sorts that list to detect adjacent equal frequencies. Although sorting avoids hash tables, it pays an unnecessary $O(n \log n)$ factor because the predicate depends only on frequency equality, not on numerical ordering.

Formally, let $V$ be the set of distinct values occurring in `arr`, with cardinality $k = |V|$, and let $f: V \to \mathbb{Z}^+$ map each distinct value $v \in V$ to its occurrence count. Let $\text{Im}(f) = \{f(v) : v \in V\}$ denote the image of $f$, namely the set of distinct occurrence counts. The problem asks whether $f$ is **injective** (one-to-one). For a finite domain $V$, a mapping $f$ is injective if and only if the cardinality of its image equals the cardinality of its domain:

$$
|\{f(v) : v \in V\}| = |V|
$$

In the algorithm, this equality reduces the problem to two linear-time hash passes: first, a single scan over `arr` populates a frequency map `map` representing $f$ with domain size $|V| = k$ in $O(n)$ expected time; second, inserting all $k$ map values into a hash set computes $|\text{Im}(f)|$ in $O(k) \le O(n)$ expected time. Comparing `set.size == map.size` then decides injectivity directly, because any duplicate frequency causes at least two map values to collide in the set and makes `set.size` strictly smaller than $k$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Frequency uniqueness is equivalent to injectivity of the value-to-count map f: V -> Z+. Counting occurrences in a hash map and verifying that the set of map values has the same cardinality as the map decides injectivity in O(n) expected time.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Notice that in the repository Kotlin snippet below, <code>map.getOrPut(num) { 1 } + 1</code> initializes each first-seen key with <code>1</code> and then adds <code>1</code>, storing <code>trueCount + 1</code> for every key. Because adding a constant offset (+1) is a bijection, <code>f(a) == f(b)</code> holds if and only if <code>f(a) + 1 == f(b) + 1</code>, so distinctness is preserved; however, if exact occurrence counts are needed elsewhere, initialize with <code>0</code> (as in the Java, C++, Python, and Rust listings). Negative values in <code>arr</code> and single-element arrays (k = 1, always <code>true</code>) require no special handling.

</div>

```kotlin
val map = mutableMapOf<Int, Int>()
for (num in arr) {
    map[num] = map.getOrPut(num) { 1 } + 1
}
return map.values.toSet().size == map.size
```

### State Progression

Tracing `arr = [1, 2, 2, 1, 1, 3]` shows how the frequency map accumulates counts and how the cardinality check resolves the predicate:

| Step | Element `num` | True Frequency Map | Distinct Keys (`map.size`) |
| :--- | :--- | :--- | :--- |
| 1 | `1` | `{1: 1}` | `1` |
| 2 | `2` | `{1: 1, 2: 1}` | `2` |
| 3 | `2` | `{1: 1, 2: 2}` | `2` |
| 4 | `1` | `{1: 2, 2: 2}` | `2` |
| 5 | `1` | `{1: 3, 2: 2}` | `2` |
| 6 | `3` | `{1: 3, 2: 2, 3: 1}` | `3` |

Extracting the value multiset `[3, 2, 1]` into a hash set yields `{3, 2, 1}` with size `3 == map.size`, returning `true`. On `arr = [1, 2]`, the map `{1: 1, 2: 1}` has size `2`, whereas the value set `{1}` has size `1 != 2`, returning `false`.

## Approach 1: Frequency-Set Distinctness Check (Reference Implementation, Optimal)

```kotlin
class UniqueNumberOfOccurences {
    /**
     * @param arr input array
     * @return    true iff all frequencies are distinct
     */
    fun uniqueOccurrences(arr: IntArray): Boolean {
        val map = mutableMapOf<Int, Int>()

        for (num in arr) {
            map[num] = map.getOrPut(num) { 1 } + 1
        }
        return map.values.toSet().size == map.size
    }
}
```

```java
import java.util.*;

public class UniqueNumberOfOccurrences {
    /**
     * @param arr input array
     * @return    true iff all frequencies are distinct
     */
    public boolean uniqueOccurrences(int[] arr) {
        Map<Integer, Integer> count = new HashMap<>();

        for (int num : arr) count.put(num, count.getOrDefault(num, 0) + 1);

        return new HashSet<>(count.values()).size() == count.size();
    }
}
```

```cpp
#include <vector>
#include <unordered_map>
#include <unordered_set>

class UniqueNumberOfOccurrences {
public:
    /**
     * @param arr input array
     * @return    true iff all frequencies are distinct
     */
    bool uniqueOccurrences(std::vector<int>& arr) {
        std::unordered_map<int, int> count;

        for (int num : arr) count[num]++;

        std::unordered_set<int> freqs;

        for (auto& [_, f] : count) freqs.insert(f);
        return freqs.size() == count.size();
    }
};
```

```python
def unique_occurrences(arr: list[int]) -> bool:
    """
    @param arr: input array
    @return:    true iff all frequencies are distinct
    """
    from collections import Counter
    freq = Counter(arr)
    return len(set(freq.values())) == len(freq)
```

```rust
use std::collections::{HashMap, HashSet};

impl Solution {
    /// @param arr input array
    /// @return    true iff all frequencies are distinct
    pub fn unique_occurrences(arr: Vec<i32>) -> bool {
        let mut count: HashMap<i32, i32> = HashMap::new();

        for num in arr { *count.entry(num).or_insert(0) += 1; }

        let freqs: HashSet<i32> = count.values().map(|&v| v).collect();
        freqs.len() == count.len()
    }
}
```

## Dry Run

**Input:** `arr = [1,2,2,1,1,3]`.

```
counts: 1→3, 2→2, 3→1.  values {3,2,1} size 3 == 3 -> true ✓
Input: [1,2]: counts {1,1}.  set size 1 != 2 -> false ✓
```

## Complexity

**Time.** Counting occurrences takes one linear pass over `arr`, and building the frequency set takes at most $O(n)$ insertions:

$$
T(n) = O(n)
$$

**Space.** Both the frequency map and the distinctness set store at most $n$ entries:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why does comparing the frequency set size to the map size decide the predicate?" Let $k$ be the number of distinct elements in `arr`. The frequency map produces $k$ frequency values (one per distinct key). Because a set retains only unique elements, its cardinality equals $k$ if and only if all $k$ frequencies are pairwise distinct; any repeated frequency causes at least two map entries to collapse into a single set element, making the set strictly smaller than $k$.
