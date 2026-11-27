# 10.31 Design Number Container System

> **Source:** [`src/main/kotlin/hashtable/DesignANumberContainerSystem.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/hashtable/DesignANumberContainerSystem.kt)
> **Pattern:** dual map (index-to-number and number-to-sorted-indices) · **Core page**

## The Problem

Design a number container system initialized with all indices empty, supporting two operations over positive integer indices and values:

- `change(index, number)`: stores `number` at `index`. If `index` already holds a previous number, that previous number is replaced.
- `find(number)`: returns the **smallest** index that currently stores `number`, or `-1` if no index currently holds `number`.

- Constraints: $1 \le \text{index}, \text{number} \le 10^9$; at most $2 \times 10^5$ total calls to `change` and `find`.

## Examples

```
Example 1
Input:  ["NumberContainers", "change", "find", "change", "find"]
        [[], [1, 10], [10], [1, 20], [10]]
Output: [null, null, 1, null, -1]
Explanation:
  change(1, 10) assigns index 1 -> 10.
  find(10) returns 1 because index 1 holds 10.
  change(1, 20) overwrites index 1 -> 20, removing 1 from 10's index set.
  find(10) returns -1 because no index stores 10 anymore.

Example 2
Input:  ["NumberContainers", "find", "change", "change", "change", "find", "change", "find"]
        [[], [10], [2, 10], [1, 10], [3, 10], [10], [1, 20], [10]]
Output: [null, -1, null, null, null, 1, null, 2]
Explanation:
  Initially find(10) returns -1.
  After assigning 10 to indices 2, 1, and 3, the set of indices for 10 is {1, 2, 3},
  so find(10) returns the minimum index 1.
  change(1, 20) removes 1 from {1, 2, 3}, leaving {2, 3}, so find(10) returns 2.
```

<figure>
<img src="../figures/ch10_design_number_container_system.svg" alt="Design Number Container System diagram"/>
</figure>

## Intuition: Dual Maps with Ordered Index Sets

Trace the sequence `change(2, 10)`, `change(1, 10)`, `find(10)`, `change(1, 20)`, `find(10)`. After the first two writes, value `10` lives at indices `{1, 2}`, so `find(10)` returns the smallest index `1`. When `change(1, 20)` overwrites index `1`, the structure must immediately know that index `1` previously held `10` so it can remove `1` from `10`'s index set and expose `2` as the new minimum on the next `find(10)` call.

Let $n$ denote the number of populated indices. Using a single map `indexToNumber` makes `change(index, number)` run in $O(1)$ time, but forces `find(number)` to scan every populated index to locate the minimum matching position, costing $\Theta(n)$ per query and $\Theta(n^2)$ across $2 \times 10^5$ operations. Conversely, maintaining only an inverted map `numberToIndices` (mapping each number to an ordered set of indices) answers `find(number)` in $O(1)$ or $O(\log n)$ time, but cannot efficiently execute an overwrite `change(index, newNumber)` because the previous number stored at `index` is unknown without scanning every bucket in `numberToIndices`.

Efficiently supporting both operations requires a **bidirectional index** composed of two synchronized structures maintaining the bijection invariant `indexToNumber[i] == v` if and only if `i in numberToIndices[v]`:

1. `indexToNumber: Map<Int, Int>` maps each populated index `i` to its current value `v` in $O(1)$ expected time, allowing `change` to locate the evicted value `previousNumber` immediately.
2. `numberToIndices: Map<Int, SortedSet<Int>>` maps each value `v` to a balanced ordered set of indices currently holding `v`. In the algorithm, each `change` removes `index` from `numberToIndices[previousNumber]` and inserts `index` into `numberToIndices[number]` in $O(\log n)$ time, while `find(number)` reads the smallest index via `first()` in $O(\log n)$ time (or $O(1)$ with a cached minimum pointer).

<div class="callout keyidea">
<span class="label">Key idea</span>

Synchronizing a forward hash map (`index -> number`) with an inverted hash map of balanced ordered sets (`number -> SortedSet<index>`) maintains the exact bijection invariant: `indexToNumber[i] == v` if and only if `i in numberToIndices[v]`. Every `change` removes `i` from its old set and inserts it into its new set in $O(\log n)$ time, while `find(v)` reads the minimum element of `numberToIndices[v]`.

</div>

<div class="callout warn">
<span class="label">Empty-set checks and Python ordered sets</span>

When the last index holding a value `old` is overwritten, `numberToIndices[old]` becomes an empty set unless explicitly deleted from the map. Calling `first()` on an empty ordered set throws an exception; `find(number)` must therefore check both key absence and emptiness (for example, `firstOrNull() ?: -1`). Additionally, Python's standard library lacks a balanced tree set, so using an unordered `set` with `min(s)` degrades `find` to $O(n)$; in production Python, use either `sortedcontainers.SortedSet` or a min-heap paired with lazy deletion verified against `index_to_number`.

</div>

**State progression on `change(2, 10)`, `change(1, 10)`, `find(10)`, `change(1, 20)`, `find(10)`, `find(20)`:**

| Operation | Prior value at `index` | `indexToNumber` | `numberToIndices` | Return |
| :--- | :---: | :--- | :--- | :---: |
| `change(2, 10)` | absent | `{2: 10}` | `{10: {2}}` | N/A |
| `change(1, 10)` | absent | `{1: 10, 2: 10}` | `{10: {1, 2}}` | N/A |
| `find(10)` | N/A | `{1: 10, 2: 10}` | `{10: {1, 2}}` | `1` |
| `change(1, 20)` | `10` | `{1: 20, 2: 10}` | `{10: {2}, 20: {1}}` | N/A |
| `find(10)` | N/A | `{1: 20, 2: 10}` | `{10: {2}, 20: {1}}` | `2` |
| `find(20)` | N/A | `{1: 20, 2: 10}` | `{10: {2}, 20: {1}}` | `1` |

```kotlin
private val numberToIndices: MutableMap<Int, SortedSet<Int>> = mutableMapOf()
private val indexToNumber: MutableMap<Int, Int> = mutableMapOf()

fun change(index: Int, number: Int) {
    indexToNumber[index]?.let { previousNumber ->
        numberToIndices[previousNumber]?.remove(index)
    }

    indexToNumber[index] = number
    numberToIndices.getOrPut(number) { sortedSetOf() }.add(index)
}

fun find(number: Int): Int = numberToIndices[number]?.firstOrNull() ?: -1
```

## Approach 1: Dual Maps with Balanced Ordered Sets (Optimal)

```kotlin
class DesignANumberContainerSystem {
    private val numberToIndices: MutableMap<Int, SortedSet<Int>> = mutableMapOf()
    private val indexToNumber: MutableMap<Int, Int> = mutableMapOf()

    /**
     * @param index  position
     * @param number new value
     */
    fun change(index: Int, number: Int) {
        indexToNumber[index]?.let { previousNumber ->
            numberToIndices[previousNumber]?.remove(index)
        }

        indexToNumber[index] = number
        numberToIndices.getOrPut(number) { sortedSetOf() }.add(index)
    }

    /**
     * @param number search value
     * @return       smallest index holding it or -1
     */
    fun find(number: Int): Int = numberToIndices[number]?.firstOrNull() ?: -1
}
```

```java
import java.util.*;

public class NumberContainers {
    private final Map<Integer, Integer> indexToNumber = new HashMap<>();
    private final Map<Integer, TreeSet<Integer>> numberToIndices = new HashMap<>();

    /**
     * @param index  position
     * @param number new value
     */
    public void change(int index, int number) {
        if (indexToNumber.containsKey(index)) {
            int old = indexToNumber.get(index);
            numberToIndices.get(old).remove(index);
        }

        indexToNumber.put(index, number);
        numberToIndices.computeIfAbsent(number, k -> new TreeSet<>()).add(index);
    }

    /**
     * @param number search value
     * @return       smallest index holding it or -1
     */
    public int find(int number) {
        TreeSet<Integer> set = numberToIndices.get(number);
        return set == null || set.isEmpty() ? -1 : set.first();
    }
}
```

```cpp
#include <unordered_map>
#include <set>

class NumberContainers {
    std::unordered_map<int, int> indexToNumber;
    std::unordered_map<int, std::set<int>> numberToIndices;

public:
    /**
     * @param index  position
     * @param number new value
     */
    void change(int index, int number) {
        if (indexToNumber.count(index)) {
            numberToIndices[indexToNumber[index]].erase(index);
        }

        indexToNumber[index] = number;
        numberToIndices[number].insert(index);
    }

    /**
     * @param number search value
     * @return       smallest index holding it or -1
     */
    int find(int number) {
        auto it = numberToIndices.find(number);
        if (it == numberToIndices.end() || it->second.empty()) return -1;
        return *it->second.begin();
    }
};
```

```python
from sortedcontainers import SortedSet
# or a plain set + heap; the standard solution uses heap + lazy deletion

class NumberContainers:
    def __init__(self):
        self.index_to_number = {}
        self.number_to_indices = {}

    def change(self, index: int, number: int) -> None:
        if index in self.index_to_number:
            old = self.index_to_number[index]
            self.number_to_indices[old].discard(index)

        self.index_to_number[index] = number
        self.number_to_indices.setdefault(number, set()).add(index)

    def find(self, number: int) -> int:
        s = self.number_to_indices.get(number)
        return min(s) if s else -1
```

```rust
use std::collections::{BTreeSet, HashMap};

struct NumberContainers {
    index_to_number: HashMap<i32, i32>,
    number_to_indices: HashMap<i32, BTreeSet<i32>>,
}

impl NumberContainers {
    fn new() -> Self {
        Self {
            index_to_number: HashMap::new(),
            number_to_indices: HashMap::new(),
        }
    }

    /// @param index  position
    /// @param number new value
    fn change(&mut self, index: i32, number: i32) {
        if let Some(old) = self.index_to_number.insert(index, number) {
            if let Some(set) = self.number_to_indices.get_mut(&old) {
                set.remove(&index);
            }
        }
        self.number_to_indices.entry(number).or_default().insert(index);
    }

    /// @param number search value
    /// @return       smallest index holding it or -1
    fn find(&self, number: i32) -> i32 {
        self.number_to_indices
            .get(&number)
            .and_then(|s| s.first().map(|&v| v))
            .unwrap_or(-1)
    }
}
```

## Dry Run

**Input:** the example sequence.

```
change(1,10): index 1 -> 10.  find(10): {1} -> 1 ✓.
change(1,20): remove 1 from 10's set.  find(10): empty -> -1 ✓.
```

## Complexity

**Time.** Logarithmic time per update and lookup in the ordered index set:

$$
T = O(\log n)
$$

**Space.** Proportional to the number of distinct populated indices across both maps:

$$
S = O(n)
$$

## Variants and Follow-Ups

- **Choice of ordered structure:** Because `find` requires the minimum index, an ordered set (`TreeSet`, `std::set`, `BTreeSet`) maintains the smallest element at the front in $O(\log n)$ time per modification without linear scanning. A min-heap with lazy deletion offers an alternative with $O(\log n)$ amortized complexity when standard library ordered sets are unavailable (as in Python's standard library).
