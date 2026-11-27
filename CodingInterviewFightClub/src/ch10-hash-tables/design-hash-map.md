# 10.6 Design HashMap

> **Source:** [`src/main/kotlin/hashtable/DesignHashMap.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/hashtable/DesignHashMap.kt)
> **Pattern:** open addressing and separate chaining · **Core page**

## The Problem

Design a hash map class `MyHashMap` without using any built-in hash-table libraries, supporting three operations in $O(1)$ average time:

- `put(key, value)`: inserts the `(key, value)` pair into the map; if `key` already exists, overwrites its stored value with `value`.
- `get(key)`: returns the integer value mapped to `key`, or `-1` if `key` is not present.
- `remove(key)`: removes the entry for `key` if it exists; does nothing if `key` is absent.

- Constraints: keys and values are non-negative integers in $[0, 10^6]$; at most $10^4$ calls.

## Examples

```
Example 1
Input:  ["MyHashMap", "put", "put", "get", "get", "put", "get", "remove", "get"]
        [[], [1, 1], [2, 2], [1], [3], [2, 1], [2], [2], [2]]
Output: [null, null, null, 1, -1, null, 1, null, -1]
Explanation:
  put(1, 1), put(2, 2) -> map contains {1: 1, 2: 2}.
  get(1) -> 1; get(3) -> -1 (key 3 is absent).
  put(2, 1) -> updates key 2 to value 1; map is now {1: 1, 2: 1}.
  get(2) -> 1.
  remove(2) -> deletes key 2; map is now {1: 1}.
  get(2) -> -1 (key 2 was removed).

Example 2
Input:  ["MyHashMap", "remove", "put", "get", "remove", "get"]
        [[], [5], [0, 0], [0], [0], [0]]
Output: [null, null, null, 0, null, -1]
Explanation:
  remove(5) on an empty map is a safe no-op.
  put(0, 0) stores value 0 at boundary key 0; get(0) returns 0 (not -1).
  remove(0) clears key 0, so the subsequent get(0) returns -1.
```

<figure>
<img src="../figures/ch10_design_hash_map.svg" alt="Design HashMap diagram"/>
</figure>

## Intuition: Array Indexing Coupled with Collision Resolution

Imagine a compact backing array with `5` slots (`0` through `4`) that maps each integer key `k` to slot `k % 5`. Calling `put(1, 10)` places `(1, 10)` into slot `1`. Calling `put(6, 60)` also computes `6 % 5 = 1`, colliding with key `1` at the same slot. To return the right value on `get(6)` without overwriting `(1, 10)`, the table must store each key alongside its value and follow a deterministic rule to place colliding entries either in a per-slot list or in the next available array slot.

Let $n$ denote the number of stored entries and $U$ denote the size of the key universe. Maintaining `(key, value)` entries in an unsorted list or dynamic array forces `get`, `put`, and `remove` to scan up to $n$ entries linearly, costing $\Theta(n)$ per operation and $\Theta(n^2)$ across $n$ calls. Conversely, allocating a direct-address array indexed by the raw key $k$ achieves $O(1)$ worst-case access, but demands $\Theta(U)$ memory. While $U = 10^6 + 1$ fits in memory for bounded integer keys, direct addressing fails for 64-bit integers, strings, or sparse key domains where $U \gg n$.

A general hash table bridges this gap by compressing the key universe $U$ into $M$ array slots via a hash function $h(k) = k \bmod M$, where the bucket count $M$ is chosen to be a prime number to mitigate modular clustering on patterned keys. By the pigeonhole principle, whenever $U > M$, distinct keys $k_1 \ne k_2$ can map to the same slot ($h(k_1) = h(k_2)$). In the algorithm, preserving $O(1)$ expected time depends on two coupled invariants: **collision resolution** (storing `(key, value)` pairs and checking `entry.key == key` during lookup and deletion) and a **bounded load factor** $\alpha = n / M$ (the average number of stored entries per slot, kept $O(1)$ so every lookup visits only a constant expected number of entries):

1. **Separate chaining:** Each slot $h(k)$ holds a bucket (linked list or dynamic array) of `(key, value)` pairs. Under simple uniform hashing, the expected bucket length is $\alpha = n / M$, so scanning the single bucket at index $h(k)$ executes `put`, `get`, and `remove` in $O(1 + \alpha)$ expected time.
2. **Open addressing:** All entries reside directly inside the backing array. When slot $h(k)$ is occupied, insertion probes a deterministic sequence of slots $(h(k) + f(i)) \bmod M$ indexed by probe step $i = 0, 1, 2, \dots$ (for example, linear probing $f(i) = i$) until locating a matching key or an empty slot. Lookups replay the exact same probe sequence.

<div class="callout keyidea">
<span class="label">Key idea</span>

Hashing decouples table memory from the key universe $U$ by mapping keys into $M$ buckets via $h(k) = k \bmod M$. Storing explicit `(key, value)` pairs resolves slot ambiguity on collision, while keeping the load factor $\alpha = n / M = O(1)$ (via a sufficiently large prime $M$ or dynamic rehashing) guarantees $O(1)$ expected time per operation.

</div>

<div class="callout warn">
<span class="label">Tombstones in open addressing and key verification</span>

Two structural hazards arise in hash-table implementations. First, under open addressing, overwriting a deleted slot with `EMPTY` breaks the probe chain for keys that were displaced past that slot during insertion; deletions must instead write a `TOMBSTONE` sentinel that `get` skips and `put` may reclaim. Second, whenever $M < U$, slot equality does not imply key equality: `get(key)` and `remove(key)` must always verify `entry.key == key` before returning or mutating a slot.

</div>

**State progression on a compact table ($M = 5$, $h(k) = k \bmod 5$) comparing Separate Chaining and Linear-Probing Open Addressing:**

| Operation | Hash `h(k)` | Separate Chaining (`buckets[0..4]`) | Open Addressing (`slots[0..4]`) | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `put(1, 10)` | `1` | `1:[(1,10)]` | `[_, (1,10), _, _, _]` | Direct placement at slot `1` |
| `put(6, 60)` | `1` | `1:[(1,10),(6,60)]` | `[_, (1,10), (6,60), _, _]` | Collision at `1`: chain appends; linear probe takes slot `2` |
| `put(11, 110)` | `1` | `1:[(1,10),(6,60),(11,110)]` | `[_, (1,10), (6,60), (11,110), _]` | Second collision at `1`: linear probe advances to slot `3` |
| `remove(6)` | `1` | `1:[(1,10),(11,110)]` | `[_, (1,10), TOMB, (11,110), _]` | Chaining deletes node; open addressing writes `TOMB` |
| `get(11)` | `1` | Scan bucket `1` -> `110` | Probe `1` -> skip `TOMB` at `2` -> hit `3` (`110`) | `TOMB` preserves reachability of key `11` |

<figure>
<img src="../figures/ch10_design_hash_map_trace.svg" alt="Hash Table Collision Resolution: Separate Chaining vs. Open Addressing"/>
</figure>

When keys are known to be non-negative and bounded by $10^6$, a direct-indexed array of size $10^6 + 1$ represents the degenerate case where $M = U$ and collisions never occur. Approach 1 illustrates this bounded-universe design, while Approach 2 implements general separate chaining with prime bucket count $M = 10007$.

## Approach 1: Direct-Indexed Array (Bounded Key Universe)

```kotlin
class MyHashMap() {
    private val map = Array<Pair<Int, Int>?>(1000000) { null }   // slot per possible key

    /**
     * @param key   non-negative key
     * @param value value to store
     */
    fun put(key: Int, value: Int) {
        val index = key % map.size          // identity hash: key <= 10^6 < 10^6+1... (see note)
        map[index] = Pair(key, value)
    }

    /**
     * @param key non-negative key
     * @return    stored value, or -1 if absent
     */
    fun get(key: Int): Int {
        val index = key % map.size

        return if (map[index] != null && map[index]?.first == key) {   // verify the key, not just the slot
            map[index]?.second ?: -1
        } else {
            -1
        }
    }

    /**
     * @param key non-negative key
     */
    fun remove(key: Int) {
        val index = key % map.size
        if (map[index]?.first == key) {
            map[index] = null
        }
    }
}
```

> **Sizing note:** The reference implementation allocates `Array(1000000)`, covering keys `0..999999` directly while using `key % map.size` to keep indices in bounds. Allocating `10^6 + 1` slots makes the hash a strict identity over `[0, 10^6]`. Approach 2 below provides a general hash table with explicit collision handling.

## Approach 2: Separate Chaining with Buckets (General Design)

```java
import java.util.*;

class MyHashMapGeneral {
    private static final int SIZE = 10007;              // prime: spreads keys evenly
    private List<int[]>[] buckets = new List[SIZE];

    private int hash(int key) { return key % SIZE; }

    /** @param key non-negative key */
    public void put(int key, int value) {
        int h = hash(key);
        if (buckets[h] == null) buckets[h] = new ArrayList<>();
        for (int[] pair : buckets[h]) {
            if (pair[0] == key) { pair[1] = value; return; }   // update existing
        }
        buckets[h].add(new int[]{key, value});                  // append new
    }

    /** @param key non-negative key */
    public int get(int key) {
        int h = hash(key);
        if (buckets[h] == null) return -1;
        for (int[] pair : buckets[h]) {
            if (pair[0] == key) return pair[1];
        }

        return -1;
    }

    /** @param key non-negative key */
    public void remove(int key) {
        int h = hash(key);
        if (buckets[h] == null) return;
        buckets[h].removeIf(pair -> pair[0] == key);
    }
}
```

```cpp
#include <list>
#include <vector>

class MyHashMap {
    static constexpr int SIZE = 10007;                  // prime: spreads keys evenly
    std::vector<std::list<std::pair<int, int>>> buckets{SIZE};

    int hash(int key) { return key % SIZE; }

public:
    /** @param key non-negative key */
    void put(int key, int value) {
        int h = hash(key);

        for (auto& [k, v] : buckets[h]) {
            if (k == key) { v = value; return; }        // update existing
        }
        buckets[h].push_back({key, value});             // append new
    }

    /** @param key non-negative key */
    int get(int key) {
        int h = hash(key);

        for (auto& [k, v] : buckets[h]) {
            if (k == key) return v;
        }

        return -1;
    }

    /** @param key non-negative key */
    void remove(int key) {
        int h = hash(key);
        buckets[h].remove_if([&](const auto& p) { return p.first == key; });
    }
};
```

```python
class MyHashMap:
    """@param key: non-negative key"""

    def __init__(self):
        self.size = 10007                       # prime: spreads keys evenly
        self.buckets = [[] for _ in range(self.size)]   # chaining

    def _hash(self, key: int) -> int:
        return key % self.size

    def put(self, key: int, value: int) -> None:
        bucket = self.buckets[self._hash(key)]

        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)        # update existing
                return
        bucket.append((key, value))             # append new

    def get(self, key: int) -> int:
        for k, v in self.buckets[self._hash(key)]:
            if k == key:
                return v

        return -1

    def remove(self, key: int) -> None:
        bucket = self.buckets[self._hash(key)]

        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                return
```

```rust
struct MyHashMap {
    buckets: Vec<Vec<(i32, i32)>>, // separate chaining
}

impl MyHashMap {
    fn new() -> Self {
        Self { buckets: vec![Vec::new(); 10007] } // prime bucket count
    }

    fn hash(&self, key: i32) -> usize {
        key as usize % self.buckets.len()
    }

    /// @param key non-negative key
    fn put(&mut self, key: i32, value: i32) {
        let h = self.hash(key);
        if let Some(pair) = self.buckets[h].iter_mut().find(|p| p.0 == key) {
            pair.1 = value;
        } else {
            self.buckets[h].push((key, value));
        }
    }

    /// @param key non-negative key
    fn get(&self, key: i32) -> i32 {
        self.buckets[self.hash(key)]
            .iter()
            .find_map(|&(k, v)| (k == key).then_some(v))
            .unwrap_or(-1)
    }

    /// @param key non-negative key
    fn remove(&mut self, key: i32) {
        let h = self.hash(key);
        self.buckets[h].retain(|&(k, _)| k != key);
    }
}
```

## Dry Run

**Input (chaining version):** `put(1,1)`, `put(2,2)`, `get(1)`, `put(2,1)`, `get(2)`, `remove(2)`, `get(2)`.

```
hash(1) = 1 % 10007 = 1;  hash(2) = 2
put(1,1): bucket[1] empty -> append (1,1).        buckets[1]=[(1,1)]
put(2,2): bucket[2] empty -> append (2,2).        buckets[2]=[(2,2)]
get(1):  scan bucket[1]: (1,1) matches -> 1 ✓
put(2,1): bucket[2] has (2,2) -> update to (2,1). buckets[2]=[(2,1)]
get(2):  -> 1 ✓
remove(2): bucket[2] -> remove (2,1).             buckets[2]=[]
get(2):  bucket[2] empty -> -1 ✓
```

Under collisions, keys `10007` and `0` both hash to bucket `0`. The bucket list stores both pairs, and `get` scans the bucket comparing keys. Comparing `pair.first == key` distinguishes an exact match from a colliding entry; omitting this check would cause `get(10007)` to return the value stored for key `0`.

## Complexity

**Time.** $O(1)$ average time per operation because the prime bucket count keeps bucket lists short:

$$
T_{\text{avg}} = O(1), \qquad T_{\text{worst}} = O(n) \text{ (all keys collide)}
$$

**Space.** Proportional to the fixed bucket array plus the number of stored entries:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Design HashSet:** Uses the same bucket architecture storing keys alone, simplifying insertion and deletion.
- **LRU Cache and LFU Cache** ([`src/main/kotlin/cache/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/cache/)): Combine a hash map for $O(1)$ lookup with a doubly linked list or frequency buckets to maintain eviction order.
- **Maximum Frequency Stack** ([`src/main/kotlin/hashtable/MaximumFrequencyStack.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/hashtable/MaximumFrequencyStack.kt)): Uses a map from frequency to stack to support $O(1)$ frequency-ordered pops.
- **Open addressing versus separate chaining:** Separate chaining tolerates arbitrary load factors without tombstone management, whereas open addressing offers superior spatial locality at the cost of load-factor resizing and tombstone handling during deletion. A direct-indexed array is viable only when the key universe is small and bounded.
