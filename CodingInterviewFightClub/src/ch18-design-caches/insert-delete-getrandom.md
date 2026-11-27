# 18.7 Insert Delete GetRandom O(1)

> **Source:** [`src/main/kotlin/probability/InsertDeleteGetRandom.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/probability/InsertDeleteGetRandom.kt)
> **Pattern:** map + list swap-remove · **Core page**

## The Problem

Design a `RandomizedSet` storing unique integers that supports three operations in average $O(1)$ time each:

- `insert(val)`: inserts `val` into the set if absent and returns `true`; returns `false` if `val` is already present.
- `remove(val)`: removes `val` from the set if present and returns `true`; returns `false` if `val` is absent.
- `getRandom()`: returns a uniformly random element from the current set, where every stored element has probability $1 / \text{size}$ of being chosen (guaranteed to be called only when the set is non-empty).

- Constraints: up to $2 \times 10^5$ total calls; $-2^{31} \le \text{val} \le 2^{31} - 1$; all stored values are unique.

## Examples

### Example 1

- **Input:**
  ```
  ["RandomizedSet", "insert", "remove", "insert", "getRandom", "remove", "insert", "getRandom"]
  [[], [1], [2], [2], [], [1], [2], []]
  ```
- **Output:** `[null, true, false, true, 1 (or 2), true, false, 2]`
- **Explanation:**
  1. `insert(1)` adds `1` -> set `{1}`, returns `true`.
  2. `remove(2)` fails because `2` is absent -> returns `false`.
  3. `insert(2)` adds `2` -> set `{1, 2}`, returns `true`.
  4. `getRandom()` returns `1` or `2`, each with probability `1/2`.
  5. `remove(1)` removes `1` -> set `{2}`, returns `true`.
  6. `insert(2)` fails because `2` is already present -> returns `false`.
  7. `getRandom()` returns `2` with probability `1` because `2` is the sole remaining element.

### Example 2 (Removing Tail and Reinserting)

- **Input:**
  ```
  ["RandomizedSet", "insert", "insert", "remove", "remove", "insert", "getRandom"]
  [[], [10], [20], [20], [10], [10], []]
  ```
- **Output:** `[null, true, true, true, true, true, 10]`
- **Explanation:** `insert(10)` and `insert(20)` populate `{10, 20}` (both `true`). `remove(20)` pops the tail element directly (`true`), and `remove(10)` empties the set (`true`). Because `10` is no longer present, the subsequent `insert(10)` succeeds (`true`), and `getRandom()` returns `10`.

<figure>
<img src="../figures/ch18_insert_delete_getrandom.svg" alt="Insert Delete GetRandom O(1) diagram"/>
</figure>

## Intuition: Combining a Dense Dynamic Array with an Index Hash Map

Suppose the set currently stores `[10, 20, 30, 40]` in a dense array while a hash map records each value's slot (`{10: 0, 20: 1, 30: 2, 40: 3}`). To delete `20` without shifting `30` and `40` left, copy the last element `40` directly into slot `1`, update `40`'s map index to `1`, pop the duplicate tail, and erase `20` from the map. The array becomes `[10, 40, 30]` with zero gaps, so drawing a random index from `0..2` remains strictly uniform.

The API imposes two conflicting structural requirements that no single primitive structure satisfies for a set of $n$ elements:

- A hash set supports $O(1)$ `insert` and `remove`, but its internal bucket table contains empty slots and collision chains, so selecting a uniformly random element requires $O(n)$ iteration or unbounded rejection sampling.
- A dynamic array supports $O(1)$ uniform random access via `list[rand(0..n-1)]`, but finding a value for `remove` or shifting trailing elements after an interior deletion costs $O(n)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Let $k$ denote the current number of active elements in the set. Maintain a dense dynamic array `elements[0..k-1]` paired with an inverse hash map `elementIndices[value] = index`. Because set semantics impose no ordering constraint, `remove(val)` replaces `elements[index]` with the final element `last`, updates `elementIndices[last] = index`, pops the tail, and erases `val`. This **swap-remove** preserves the compact prefix $[0, k-1]$ in $O(1)$ time, keeping every random index draw strictly uniform with probability $1/k$.

</div>

<figure>
<img src="../figures/ch18_insert_delete_getrandom_trace.svg" alt="RandomizedSet swap-remove bijection preservation trace"/>
</figure>

The state progression below traces `insert` and `remove` on a four-element set:

| Operation | `elements` Array | `elementIndices` Map | Invariant Check |
|---|---|---|---|
| After inserts `10, 20, 30, 40` | `[10, 20, 30, 40]` | `{10:0, 20:1, 30:2, 40:3}` | Dense $[0..3]$ |
| `remove(20)` step 1 (locate & copy tail) | `[10, 40, 30, 40]` | `{10:0, 20:1, 30:2, 40:1}` | `40` moved to slot `1` |
| `remove(20)` step 2 (pop & erase) | `[10, 40, 30]` | `{10:0, 40:1, 30:2}` | Dense $[0..2]$, $P = 1/3$ |
| `remove(30)` (removing tail element) | `[10, 40]` | `{10:0, 40:1}` | Guard skips self-overwrite |

```
remove(val):
    index = map[val]                 # O(1) locate
    last = list.removeLast()
    if index < list.size:            # val was not already last
        list[index] = last           # the last element moves into the hole
        map[last] = index            # ...and its index follows
    map.remove(val)                  # drop val's entry
```

<div class="callout warn">
<span class="label">Boundary trap</span>

When `val` is already the last element in the array (`pos == list.size - 1`), executing `map.remove(val)` *before* `map.put(last, pos)` re-inserts the deleted value back into `map` as a ghost entry. Either remove `val` *after* updating `map[last]`, or guard the overwrite with `if (index < list.size)` after popping the tail.

</div>

**Uniqueness enforcement in `insert(val)`.** Checking key existence in the hash map provides an $O(1)$ duplicate filter before appending, preserving the one-to-one correspondence between values and array indices.

## Approach 1: Hash Set Plus Linear Array Removal ($O(n)$ Remove)

Pairing a `HashSet` with a dynamic array that deletes via linear search and shifting (`list.remove(value)`) satisfies $O(1)$ `insert` and `getRandom`, but degrades `remove` to $O(n)$ time.

## Approach 2: Hash Map with Swap-Remove (Optimal)

```kotlin
class InsertDeleteGetRandom {
    private val elements = mutableListOf<Int>()
    private val elementIndices = mutableMapOf<Int, Int>()

    /**
     * @param value candidate
     * @return      true if newly inserted, false if already present
     */
    fun insert(value: Int): Boolean {
        elementIndices[value]?.let { return false }          // already present
        elementIndices[value] = elements.size.also { elements.add(value) }
        return true
    }

    /**
     * @param value candidate
     * @return      true if removed, false if absent
     */
    fun remove(value: Int): Boolean {
        val index = elementIndices[value] ?: return false    // absent
        val lastElement = elements.removeLast()

        if (index < elements.size) {                         // value wasn't the last element
            elements[index] = lastElement                    // last element fills the hole
            elementIndices[lastElement] = index              // ...and its index follows
        }
        elementIndices.remove(value)
        return true
    }

    /** @return a uniformly random existing value */
    fun getRandom(): Int = elements.random()
}
```

```java
import java.util.*;

public class RandomizedSet {
    private final List<Integer> list = new ArrayList<>();
    private final Map<Integer, Integer> index = new HashMap<>();
    private final Random random = new Random();

    /**
     * @param val candidate
     * @return    true if newly inserted, false if already present
     */
    public boolean insert(int val) {
        if (index.containsKey(val)) return false;            // already present
        index.put(val, list.size());
        list.add(val);
        return true;
    }

    /**
     * @param val candidate
     * @return    true if removed, false if absent
     */
    public boolean remove(int val) {
        Integer pos = index.get(val);
        if (pos == null) return false;                       // absent

        int last = list.get(list.size() - 1);
        list.set(pos, last);                                 // last element fills the hole
        index.put(last, pos);                                // ...and its index follows
        list.remove(list.size() - 1);                        // pop the back
        index.remove(val);
        return true;
    }

    /** @return a uniformly random existing value */
    public int getRandom() {
        return list.get(random.nextInt(list.size()));
    }
}
```

```cpp
#include <cstdlib>
#include <unordered_map>
#include <vector>

class RandomizedSet {
    std::vector<int> list;
    std::unordered_map<int, int> index;

public:
    /**
     * @param val candidate
     * @return    true if newly inserted, false if already present
     */
    bool insert(int val) {
        if (index.count(val)) return false;                  // already present
        index[val] = list.size();
        list.push_back(val);
        return true;
    }

    /**
     * @param val candidate
     * @return    true if removed, false if absent
     */
    bool remove(int val) {
        if (!index.count(val)) return false;                 // absent

        int pos = index[val];
        int last = list.back();
        list[pos] = last;                                    // last element fills the hole
        index[last] = pos;                                   // ...and its index follows
        list.pop_back();                                     // pop the back
        index.erase(val);
        return true;
    }

    /** @return a uniformly random existing value */
    int getRandom() {
        return list[rand() % list.size()];
    }
};
```

```python
import random

class RandomizedSet:
    def __init__(self):
        self.list = []
        self.index = {}

    def insert(self, val: int) -> bool:
        """@return: true if newly inserted, false if already present"""
        if val in self.index:
            return False                     # already present
        self.index[val] = len(self.list)
        self.list.append(val)
        return True

    def remove(self, val: int) -> bool:
        """@return: true if removed, false if absent"""
        if val not in self.index:
            return False                     # absent
        pos = self.index[val]
        last = self.list[-1]
        self.list[pos] = last                # last element fills the hole
        self.index[last] = pos               # ...and its index follows
        self.list.pop()                      # pop the back
        del self.index[val]
        return True

    def get_random(self) -> int:
        """@return: a uniformly random existing value"""
        return random.choice(self.list)
```

```rust
use rand::Rng;
use std::collections::HashMap;

struct RandomizedSet {
    list: Vec<i32>,
    index: HashMap<i32, usize>,
}

impl RandomizedSet {
    fn new() -> Self { RandomizedSet { list: Vec::new(), index: HashMap::new() } }

    /// @return true if newly inserted, false if already present
    fn insert(&mut self, val: i32) -> bool {
        if self.index.contains_key(&val) { return false; }     // already present
        self.index.insert(val, self.list.len());
        self.list.push(val);
        true
    }

    /// @return true if removed, false if absent
    fn remove(&mut self, val: i32) -> bool {
        let Some(pos) = self.index.remove(&val) else { return false; };  // absent
        let last = *self.list.last().unwrap();
        self.list[pos] = last;                // last element fills the hole
        self.index.insert(last, pos);         // ...and its index follows
        self.list.pop();                      // pop the back
        true
    }

    /// @return a uniformly random existing value
    fn get_random(&self) -> i32 {
        let i = rand::thread_rng().gen_range(0..self.list.len());
        self.list[i]
    }
}
```

## Dry run

**Input:** the example sequence.

```
insert(1): index={1:0}, list=[1].
insert(2): index={1:0, 2:1}, list=[1,2].
getRandom(): random index in {0,1} -> 1 or 2, uniform.  (say 1)
remove(1): pos=0.  last=2.  list[0]=2 -> list=[2,2].  index[2]=0 -> index={2:0}.
           list.pop() -> list=[2].  index.remove(1).  -> true ✓
getRandom(): -> 2 (only element).
remove(1): 1 not in index -> false ✓
```

The defining step occurs during `remove(1)` on `[1, 2]`: the final element `2` is copied into slot `0`, overwriting the removed value, and its index entry in the map is updated to `0` before the tail is popped. The array remains compact (`[2]` rather than leaving an empty slot), which keeps `getRandom()` strictly uniform and ensures that subsequent insertions append at `list.size`.

## Complexity

**Time.** Every operation performs a constant number of hash-table lookups/updates and array-end accesses:

$$
T(n) = O(1) \text{ per operation}
$$

**Space.** Both the dense array and the value-to-index map store one entry per active element:

$$
S(n) = O(n)
$$

## Variants & follow-ups

- **Insert Delete GetRandom O(1) - Duplicates Allowed:** Generalizes the index map to store a set of indices per value (`value -> Set<Int>`), allowing swap-remove to handle duplicate occurrences in $O(1)$ average time.
- **Random Pick with Blacklist:** Applies a similar dense-range remapping technique to sample uniformly over valid values without allocating the entire domain.
- **LRU Cache** ([18.1](lru-cache.md)): a sibling composite design pairing a hash map with an ordered backing structure (a doubly-linked list rather than a dense array).
- **Interview follow-up (why density is mandatory):** Because `getRandom()` samples a uniform integer index in $[0, \text{size} - 1]$, uniformity holds if and only if every index stores one live element. Swap-remove enforces this invariant in $O(1)$ time, whereas leaving tombstones breaks uniformity or forces costly retries.
