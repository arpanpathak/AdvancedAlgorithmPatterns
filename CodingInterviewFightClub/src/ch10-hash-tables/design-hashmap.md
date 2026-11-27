# 10.16 Design HashMap

> **Source:** [`src/main/kotlin/hashtable/DesignHashMap.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/hashtable/DesignHashMap.kt)
> **Pattern:** direct-indexed table and open addressing · **Core page**

## The Problem

Implement a hash map class `MyHashMap` without relying on built-in hash-map containers, supporting the following operations:

- `MyHashMap()`: initializes an empty map.
- `put(key, value)`: inserts `(key, value)` into the map, or updates the existing value if `key` is already present.
- `get(key)`: returns the value mapped to `key`, or `-1` if `key` is not stored.
- `remove(key)`: deletes `key` and its mapped value if present; otherwise leaves the map unchanged.

- Constraints: $0 \le \text{key}, \text{value} \le 10^6$; at most $10^4$ calls in total.

## Examples

```
Example 1
Input:  ["MyHashMap", "put", "put", "get", "get", "put", "get", "remove", "get"]
        [[], [1, 1], [2, 2], [1], [3], [2, 1], [2], [2], [2]]
Output: [null, null, null, 1, -1, null, 1, null, -1]
Explanation:
  put(1, 1) and put(2, 2) store {1: 1, 2: 2}.
  get(1) returns 1; get(3) returns -1 because key 3 is absent.
  put(2, 1) overwrites key 2's value from 2 to 1, so get(2) returns 1.
  remove(2) deletes key 2, so the final get(2) returns -1.

Example 2
Input:  ["MyHashMap", "put", "get", "remove", "remove", "get"]
        [[], [100, 42], [100], [100], [100], [100]]
Output: [null, null, 42, null, null, -1]
Explanation:
  put(100, 42) inserts key 100, and get(100) returns 42.
  The first remove(100) deletes the entry; the second remove(100) is a no-op.
  The final get(100) returns -1 because key 100 is no longer present.
```

<figure>
<img src="../figures/ch10_design_hashmap.svg" alt="Design HashMap diagram"/>
</figure>

## Intuition: Fixed Array Indexed by Key

Consider the example sequence `put(1, 1)`, `put(2, 2)`, `get(1)`, `get(3)`, `remove(2)`. Because every key is a small non-negative integer, using the key itself as an array index lets `put(2, 2)` write directly to `table[2]`, `get(1)` read directly from `table[1]`, and `remove(2)` clear `table[2]` in a single memory operation with no search loop and no bucket collisions.

Let $n$ denote the number of stored entries and $U$ denote the maximum possible key value. Storing key-value pairs in an unsorted list forces `put`, `get`, and `remove` to execute a linear scan of $\Theta(n)$ time per call, while a balanced binary search tree incurs $O(\log n)$ time per operation and pointer-chasing overhead. Neither matches the $O(1)$ target when the key domain is small and contiguous.

When every integer key $k$ lies in $[0, U]$ with $U = 10^6$, the identity function $h(k) = k$ acts as a **perfect hash function** with zero collisions. In the algorithm, indexing directly into a fixed array of length $U + 1$ maps each key $k$ to its dedicated slot `table[k]`, delivering strict $O(1)$ worst-case latency for `put`, `get`, and `remove`. When the backing array size $M$ is smaller than $U + 1$ (or when using modular indexing `key % map.size`), distinct keys can alias to the same slot; storing `(key, value)` pairs and checking `slot.first == key` enforces key identity on lookup and deletion.

<div class="callout keyidea">
<span class="label">Key idea</span>

Over a bounded integer key universe $[0, 10^6]$, direct addressing uses the identity mapping `index = key` to eliminate hash collisions entirely, achieving $O(1)$ worst-case time per operation at the cost of $\Theta(U)$ static space. For arbitrary or unbounded keys, general hashing with separate chaining or open addressing (as in [Section 10.0](pattern-primer.md)) replaces direct addressing.

</div>

<div class="callout warn">
<span class="label">Off-by-one universe bound and sentinel values</span>

The constraint $[0, 10^6]$ is inclusive of both endpoints and therefore contains $1\,000\,001$ distinct keys. Allocating `1_000_000` slots with `key % map.size` causes key `1_000_000` to wrap around to slot `0` and collide with key `0`; allocating `1_000_001` slots (as in the Java, C++, Python, and Rust implementations) avoids this wraparound. In addition, if values themselves could be `-1`, a separate presence flag or `Option`/`null` wrapper is required rather than using `-1` as the empty sentinel.

</div>

**State progression on `put(1, 1)`, `put(2, 2)`, `get(1)`, `get(3)`, `put(2, 1)`, `remove(2)`, `get(2)`:**

| Operation | Slot `index` | Pre-state at `table[index]` | Post-state at `table[index]` | Return value |
| :--- | :---: | :--- | :--- | :---: |
| `put(1, 1)` | `1` | `null` | `(1, 1)` | N/A |
| `put(2, 2)` | `2` | `null` | `(2, 2)` | N/A |
| `get(1)` | `1` | `(1, 1)` (`key == 1`) | `(1, 1)` | `1` |
| `get(3)` | `3` | `null` | `null` | `-1` |
| `put(2, 1)` | `2` | `(2, 2)` | `(2, 1)` | N/A |
| `remove(2)` | `2` | `(2, 1)` (`key == 2`) | `null` | N/A |
| `get(2)` | `2` | `null` | `null` | `-1` |

```kotlin
class MyHashMap() {
    private val map = Array<Pair<Int, Int>?>(1000000) { null }

    fun put(key: Int, value: Int) {
        val index = key % map.size
        map[index] = Pair(key, value)
    }

    fun get(key: Int): Int {
        val index = key % map.size
        return if (map[index] != null && map[index]?.first == key) {
            map[index]?.second ?: -1
        } else -1
    }
}
```

## Approach 1: Bucket Chaining (General Purpose)

Maintain an `Array<MutableList<Pair<Int, Int>>>` indexed by `hash(key) % capacity` with dynamic resizing when the load factor exceeds a threshold. This handles arbitrary key universes robustly.

## Approach 2: Fixed-Size Direct Table (Bounded Key Range)

```kotlin
class MyHashMap() {
    private val map = Array<Pair<Int, Int>?>(1000000) { null }

    /**
     * @param key   hash key
     * @param value value to store
     */
    fun put(key: Int, value: Int) {
        val index = key % map.size
        map[index] = Pair(key, value)
    }

    /**
     * @param key hash key
     * @return    stored value or -1
     */
    fun get(key: Int): Int {
        val index = key % map.size

        return if (map[index] != null && map[index]?.first == key) {
            map[index]?.second ?: -1
        } else {
            -1
        }
    }

    /**
     * @param key hash key to remove
     */
    fun remove(key: Int) {
        val index = key % map.size
        if (map[index]?.first == key) {
            map[index] = null
        }
    }
}
```

```java
public class MyHashMap {
    private final int[] keys;
    private final int[] values;

    public MyHashMap() {
        keys = new int[1_000_001];          // key bounds
        values = new int[1_000_001];
    }

    /**
     * @param key   hash key
     * @param value value to store
     */
    public void put(int key, int value) {
        keys[key] = 1;                      // mark present
        values[key] = value;
    }

    /**
     * @param key hash key
     * @return    stored value or -1
     */
    public int get(int key) {
        return keys[key] == 1 ? values[key] : -1;
    }

    /**
     * @param key hash key to remove
     */
    public void remove(int key) {
        keys[key] = 0;
    }
}
```

```cpp
#include <vector>

class MyHashMap {
    std::vector<int> keys;
    std::vector<int> values;

public:
    MyHashMap() : keys(1000001, 0), values(1000001, 0) {}

    /**
     * @param key   hash key
     * @param value value to store
     */
    void put(int key, int value) {
        keys[key] = 1;                      // mark present
        values[key] = value;
    }

    /**
     * @param key hash key
     * @return    stored value or -1
     */
    int get(int key) {
        return keys[key] ? values[key] : -1;
    }

    /**
     * @param key hash key to remove
     */
    void remove(int key) {
        keys[key] = 0;
    }
};
```

```python
class MyHashMap:
    """open addressing over a fixed array"""

    def __init__(self):
        self.table = [None] * 1000001       # key bounds

    def put(self, key: int, value: int) -> None:
        self.table[key] = value             # direct index

    def get(self, key: int) -> int:
        v = self.table[key]
        return v if v is not None else -1

    def remove(self, key: int) -> None:
        self.table[key] = None
```

```rust
struct MyHashMap {
    table: Vec<i32>,
}

impl MyHashMap {
    fn new() -> Self {
        Self { table: vec![-1; 1_000_001] }
    }

    /// @param key   hash key
    /// @param value value to store
    fn put(&mut self, key: i32, value: i32) {
        self.table[key as usize] = value;
    }

    /// @param key hash key
    /// @return    stored value or -1
    fn get(&self, key: i32) -> i32 {
        self.table[key as usize]
    }

    /// @param key hash key to remove
    fn remove(&mut self, key: i32) {
        self.table[key as usize] = -1;
    }
}
```

## Dry Run

**Input:** `put(1,1); put(2,2); get(1); get(3); put(2,1); get(2); remove(2); get(2)`.

```
put(1,1): table[1 % size] = (1,1).
put(2,2): table[2] = (2,2).
get(1):   table[1].first == 1 ✓ -> 1 ✓
get(3):   table[3] null -> -1 ✓
put(2,1): table[2] = (2,1).
get(2):   table[2].first == 2 -> 1 ✓
remove(2): table[2].first == 2 -> table[2] = null.
get(2):   null -> -1 ✓
```

Key-identity verification governs correctness: `get(2)` after `put(2, 1)` checks `first == key` before returning `1`, ensuring that a collided slot cannot return the wrong key's value. In the direct-indexed Java, C++, Python, and Rust implementations, allocating `1_000_001` slots eliminates collisions across the constrained key domain.

## Complexity

**Time.** Constant time per operation:

$$
T = O(1)
$$

**Space.** Fixed table proportional to the key universe upper bound:

$$
S = O(1\,000\,000) = O(1)
$$

## Variants and Follow-Ups

- **Insert Delete GetRandom O(1)** ([18.8](../ch18-design-caches/insert-delete-getrandom.md)): Pairs a hash map with a dense array to support $O(1)$ uniform random sampling.
- **Design a Stack with Increment Operation** ([18.7](../ch18-design-caches/design-a-stack-with-increment-operations.md)): A related data-structure design problem using lazy propagation.
- **Direct indexing versus general hashing:** When keys lie in a small bounded integer range such as $[0, 10^6]$, a direct-indexed table achieves $O(1)$ worst-case time without collision resolution. When keys are arbitrary integers or strings, hashing with separate chaining or open addressing and load-factor resizing is necessary.
