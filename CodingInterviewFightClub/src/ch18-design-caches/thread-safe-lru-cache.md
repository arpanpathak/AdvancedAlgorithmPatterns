# 18.3 Thread-Safe Sharded LRU Cache

> **Source:** [`src/main/kotlin/cache/ThreadSafeLruCache.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/cache/ThreadSafeLruCache.kt)
> **Pattern:** sharding + locks · **Core page**

## The Problem

Extend the fixed-capacity [LRU cache](lru-cache.md) into a thread-safe concurrent cache `ShardedLruCache<K, V>` partitioned across multiple independently locked shards:

- `ShardedLruCache(totalCapacity, shardCount)`: initializes a cache of total capacity `totalCapacity` split across `shardCount` shards (`shardCount` must be a positive power of 2). Each shard receives capacity $\lfloor \text{totalCapacity} / \text{shardCount} \rfloor$, with the first $\text{totalCapacity} \bmod \text{shardCount}$ shards receiving one additional slot.
- `get(key)`: routes `key` to its deterministic shard, acquires only that shard's lock, refreshes recency if present, and returns the stored value (or `null` / `-1` if absent).
- `put(key, value)`: routes `key` to its shard, updates or inserts `(key, value)` as most recently used within that shard, and evicts that shard's least recently used entry if the shard exceeds its local capacity.
- `remove(key)`, `clear()`, `size()`: remove a single key, clear all shards, or return the sum of current shard sizes.

- Constraints: generic `K, V`; `totalCapacity > 0`; `shardCount > 0` and `(shardCount & (shardCount - 1)) == 0`; all per-key operations execute in $O(1)$ time under per-shard locking.

## Examples

### Example 1 (Per-Shard Capacity Split and Local Eviction)

- **Input:**
  ```
  ShardedLruCache(totalCapacity = 4, shardCount = 2)
  put("a", 1)   // routes to shard 0
  put("b", 2)   // routes to shard 1
  put("c", 3)   // routes to shard 0
  get("a")      // refreshes "a" in shard 0
  put("e", 5)   // routes to shard 0 (full: capacity 2)
  get("c")
  get("b")
  ```
- **Output:** `get("a") -> 1`, `get("c") -> null`, `get("b") -> 2`
- **Explanation:** `totalCapacity = 4` across `2` shards assigns capacity `2` to Shard 0 and capacity `2` to Shard 1. After `put("a", 1)` and `put("c", 3)` fill Shard 0 (`[c, a]` from MRU to LRU) and `put("b", 2)` enters Shard 1, `get("a")` acquires only Lock 0, returns `1`, and promotes `"a"` ahead of `"c"` (`[a, c]`). When `put("e", 5)` hashes to Shard 0, Shard 0 overflows its local capacity of `2` and evicts its local LRU key `"c"`, leaving Shard 0 as `[e, a]` while Shard 1 remains untouched. Thus `get("c")` returns `null` and `get("b")` returns `2`.

### Example 2 (Remainder Distribution and Explicit Removal)

- **Input:**
  ```
  ShardedLruCache(totalCapacity = 5, shardCount = 4)
  // Shard capacities: shard 0 -> 2, shard 1 -> 1, shard 2 -> 1, shard 3 -> 1
  put("x", 10)  // routes to shard 1 (cap 1)
  put("y", 20)  // routes to shard 1 (cap 1) -> evicts "x"
  get("x")
  remove("y")
  get("y")
  size()
  ```
- **Output:** `get("x") -> null`, `remove("y") -> 20`, `get("y") -> null`, `size() -> 0`
- **Explanation:** With `totalCapacity = 5` and `shardCount = 4`, `base = 1` and `remainder = 1`, so Shard 0 receives capacity `2` while Shards 1, 2, and 3 each receive capacity `1`. Inserting `"x"` then `"y"` into Shard 1 triggers eviction of `"x"` because Shard 1 has capacity `1`, so `get("x")` returns `null`. Calling `remove("y")` acquires Lock 1, deletes `"y"`, and returns `20`, after which `get("y")` returns `null` and `size()` sums `[0, 0, 0, 0]` to return `0`.

<figure>
<img src="../figures/ch18_thread_safe_lru_cache.svg" alt="Thread-Safe Sharded LRU Cache diagram"/>
</figure>

## Intuition: Sharding Eliminates Global Lock Contention

Consider a concurrent cache with total capacity $C = 8$ partitioned across $S = 4$ independent shards (each holding $2$ entries behind its own lock). When Thread 1 calls `get("a")` (routed to Shard 0) at the same instant Thread 2 calls `put("b", 2)` (routed to Shard 2), both threads acquire different locks and complete their LRU pointer updates in parallel without blocking each other.

Wrapping a single LRU cache in one global mutex guarantees thread safety, but serializes every concurrent reader and writer behind one critical section. Even a `ReadWriteLock` fails to help LRU caches, because every `get(key)` mutates the doubly-linked list to refresh recency and therefore requires exclusive write-lock acquisition. Under $T$ concurrent hardware threads, a single global lock collapses throughput to one thread at a time due to cache-line bouncing on the lock word.

<div class="callout keyidea">
<span class="label">Key idea</span>

Lock striping (sharding) partitions the key space into $S = 2^k$ independent LRU shards (for a non-negative integer exponent $k$), each owning a private `ReentrantLock`. Distributing total capacity $C$ evenly assigns each shard a base capacity of $\lfloor C / S \rfloor$, with the first $C \bmod S$ shards receiving one extra slot so the per-shard capacities sum to $C$. Deterministic hash routing maps every key to exactly one shard, reducing lock contention probability by a factor of $S$ while keeping each shard's internal LRU invariants strictly isolated.

</div>

<figure>
<img src="../figures/ch18_thread_safe_lru_cache_trace.svg" alt="Thread-Safe Sharded LRU Cache lock-striped request routing diagram"/>
</figure>

The execution table below illustrates four concurrent threads issuing operations against a 4-shard cache (`totalCapacity = 8`, capacity 2 per shard):

| Thread | Operation | Spread Hash Mask (`& 3`) | Target Lock | Concurrency Outcome |
|---|---|---|---|---|
| `T1` | `get("a")` | `0` | `Lock 0` | Acquires `Lock 0`, refreshes `"a"` |
| `T2` | `put("b", 2)` | `2` | `Lock 2` | Executes in parallel with `T1` |
| `T3` | `put("e", 5)` | `0` | `Lock 0` | Waits for `T1`, then updates Shard 0 |
| `T4` | `get("d")` | `3` | `Lock 3` | Executes in parallel with `T1` and `T2` |

**Hash routing (`shardOf`):** The key's hash code is spread via `h xor (h ushr 16)` and masked with `shardCount - 1`. Bitwise masking is valid because `shardCount` is constrained to a power of two, and the right-shift XOR mixes high-order bits into low-order bits to mitigate clustering from weak hash functions.

<div class="callout warn">
<span class="label">Boundary trap</span>

Two subtle constraints govern sharded caches: first, if `totalCapacity < shardCount`, integer division assigns `cap = 0` to the trailing shards, causing keys routed there to be immediately evicted; production configurations therefore require `totalCapacity >= shardCount`. Second, `size()` sums per-shard sizes sequentially without acquiring all locks simultaneously, so it returns a weakly consistent snapshot rather than a linearizable global count.

</div>

**Automatic eviction with `removeEldestEntry`:** In the JVM implementation, each shard delegates recency tracking and eviction to an access-ordered `LinkedHashMap` overriding `removeEldestEntry(size > maxCapacity)`, protected by a `ReentrantLock`.

## Approach 1: Single Global Lock (Correct, Serialized)

Guarding all operations with a single mutex preserves strict global LRU order, but throughput degrades rapidly under multi-threaded contention.

## Approach 2: Sharded Cache with Per-Shard Locks (Optimal for Contention)

```kotlin
import java.util.concurrent.locks.ReentrantLock
import kotlin.concurrent.withLock

class ShardedLruCache<K, V>(
    private val totalCapacity: Int,
    private val shardCount: Int = 16
) {
    private val shards: Array<LruShard<K, V>>

    init {
        require(totalCapacity > 0) { "Capacity must be positive" }
        require(shardCount > 0 && (shardCount and (shardCount - 1)) == 0) { "Shard count must be a power of 2" }

        val base = totalCapacity / shardCount
        var remainder = totalCapacity % shardCount

        shards = Array(shardCount) {
            val cap = base + if (remainder-- > 0) 1 else 0
            LruShard<K, V>(cap)
        }
    }

    fun get(key: K): V? = shardOf(key).get(key)
    fun put(key: K, value: V) = shardOf(key).put(key, value)
    fun remove(key: K): V? = shardOf(key).remove(key)
    fun clear() = shards.forEach { it.clear() }
    fun size(): Int = shards.sumOf { it.size() }

    // Route a key to one shard by a spread hash
    private fun shardOf(key: K): LruShard<K, V> {
        val h = key?.hashCode() ?: 0
        val hash = h xor (h ushr 16)            // spread: prevents poor hash-code clustering
        return shards[hash and (shardCount - 1)]  // mask works because shardCount is a power of 2
    }

    private class LruShard<K, V>(private val maxCapacity: Int) {
        private val lock = ReentrantLock()

        // Access-ordered LinkedHashMap: get() refreshes recency; auto-evict past capacity
        private val map = object : LinkedHashMap<K, V>(maxCapacity, 0.75f, true) {
            override fun removeEldestEntry(eldest: MutableMap.MutableEntry<K, V>): Boolean {
                return size > maxCapacity
            }
        }

        fun get(key: K): V? = lock.withLock { map[key] }
        fun put(key: K, value: V) { lock.withLock { map[key] = value } }
        fun remove(key: K): V? = lock.withLock { map.remove(key) }
        fun clear() = lock.withLock { map.clear() }
        fun size(): Int = lock.withLock { map.size }
    }
}
```

```java
import java.util.*;
import java.util.concurrent.locks.ReentrantLock;

public class ShardedLruCache<K, V> {
    private final LruShard<K, V>[] shards;

    /** @param totalCapacity total entries @param shardCount power of 2 */
    @SuppressWarnings("unchecked")
    public ShardedLruCache(int totalCapacity, int shardCount) {
        if ((shardCount & (shardCount - 1)) != 0) throw new IllegalArgumentException();

        int base = totalCapacity / shardCount, rem = totalCapacity % shardCount;
        shards = new LruShard[shardCount];

        for (int i = 0; i < shardCount; i++) shards[i] = new LruShard<>(base + (rem-- > 0 ? 1 : 0));
    }

    public V get(K key) { return shardOf(key).get(key); }
    public void put(K key, V value) { shardOf(key).put(key, value); }
    public V remove(K key) { return shardOf(key).remove(key); }

    private LruShard<K, V> shardOf(K key) {
        int h = key.hashCode();
        int hash = h ^ (h >>> 16);                        // spread
        return shards[hash & (shards.length - 1)];        // power-of-2 mask
    }

    private static class LruShard<K, V> {
        private final ReentrantLock lock = new ReentrantLock();
        private final LinkedHashMap<K, V> map;

        LruShard(int cap) {
            map = new LinkedHashMap<>(cap, 0.75f, true) { // access-ordered
                @Override protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {
                    return size() > cap;                  // auto-evict past capacity
                }
            };
        }

        V get(K key) { lock.lock(); try { return map.get(key); } finally { lock.unlock(); } }
        void put(K key, V value) { lock.lock(); try { map.put(key, value); } finally { lock.unlock(); } }
        V remove(K key) { lock.lock(); try { return map.remove(key); } finally { lock.unlock(); } }
    }
}
```

```cpp
#include <list>
#include <mutex>
#include <unordered_map>
#include <vector>

template <typename K, typename V>
class ShardedLruCache {
    struct Shard {
        std::mutex mtx;
        int cap;
        std::list<std::pair<K, V>> order;                       // recency (head = LRU)
        std::unordered_map<K, typename std::list<std::pair<K, V>>::iterator> map;

        explicit Shard(int c) : cap(c) {}

        void touch(typename std::unordered_map<K, typename std::list<std::pair<K, V>>::iterator>::iterator it) {
            order.splice(order.end(), order, it->second);
        }

        V get(const K& key) {
            std::lock_guard<std::mutex> lock(mtx);
            auto it = map.find(key);
            if (it == map.end()) return V{};
            touch(it);                                          // refresh recency
            return it->second->second;
        }

        void put(const K& key, const V& value) {
            std::lock_guard<std::mutex> lock(mtx);
            auto it = map.find(key);
            if (it != map.end()) { it->second->second = value; touch(it); return; }
            if (static_cast<int>(map.size()) == cap) {          // evict the LRU (head)
                map.erase(order.front().first);
                order.pop_front();
            }
            order.emplace_back(key, value);
            map[key] = std::prev(order.end());
        }
    };

    std::vector<Shard> shards;

    Shard& shardOf(const K& key) {
        size_t h = std::hash<K>{}(key);
        size_t hash = h ^ (h >> 16);                            // spread
        return shards[hash & (shards.size() - 1)];              // power-of-2 mask
    }

public:
    /** @param totalCapacity total entries @param shardCount power of 2 */
    ShardedLruCache(int totalCapacity, int shardCount)
        : shards([&] {
              std::vector<Shard> v;
              int base = totalCapacity / shardCount, rem = totalCapacity % shardCount;

              for (int i = 0; i < shardCount; i++) v.emplace_back(base + (rem-- > 0 ? 1 : 0));
              return v;
          }()) {}

    V get(const K& key) { return shardOf(key).get(key); }
    void put(const K& key, const V& value) { shardOf(key).put(key, value); }
};
```

```python
import threading
from collections import OrderedDict

class ShardedLruCache:
    """@param total_capacity: total entries  @param shard_count: power of 2"""

    def __init__(self, total_capacity: int, shard_count: int = 16):
        assert shard_count > 0 and (shard_count & (shard_count - 1)) == 0
        self.shard_count = shard_count
        base, rem = divmod(total_capacity, shard_count)
        self.shards = [_Shard(base + (1 if i < rem else 0)) for i in range(shard_count)]

    def _shard_of(self, key):
        h = hash(key)                        # Python ints hash to themselves
        h ^= h >> 16                         # spread
        return self.shards[h & (self.shard_count - 1)]   # power-of-2 mask

    def get(self, key): return self._shard_of(key).get(key)
    def put(self, key, value): self._shard_of(key).put(key, value)
    def remove(self, key): return self._shard_of(key).remove(key)

class _Shard:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.lock = threading.Lock()
        self.cache = OrderedDict()           # access-order by move_to_end

    def get(self, key):
        with self.lock:
            if key not in self.cache:
                return None
            self.cache.move_to_end(key)      # refresh recency
            return self.cache[key]

    def put(self, key, value):
        with self.lock:
            if key in self.cache:
                self.cache.move_to_end(key)  # refresh recency on update
            self.cache[key] = value

            while len(self.cache) > self.capacity:
                self.cache.popitem(last=False)   # auto-evict the LRU (head)

    def remove(self, key):
        with self.lock:
            return self.cache.pop(key, None)
```

```rust
// Idiomatic Rust (Arena / Simplified)
use std::collections::{hash_map::DefaultHasher, HashMap};
use std::hash::{Hash, Hasher};
use std::sync::Mutex;

type NodeIndex = usize;

struct Node<Key, Value> {
    key: Key,
    value: Value,
    prev: Option<NodeIndex>,
    next: Option<NodeIndex>,
}

struct LruShard<Key, Value> {
    map: HashMap<Key, NodeIndex>,
    nodes: Vec<Node<Key, Value>>,
    head: Option<NodeIndex>,
    tail: Option<NodeIndex>,
    capacity: usize,
}

impl<Key, Value> LruShard<Key, Value>
where
    Key: Hash + Eq + Clone,
    Value: Clone,
{
    fn with_capacity(capacity: usize) -> Self {
        Self {
            map: HashMap::with_capacity(capacity),
            nodes: Vec::with_capacity(capacity),
            head: None,
            tail: None,
            capacity,
        }
    }

    fn get(&mut self, key: &Key) -> Option<Value> {
        let index = *self.map.get(key)?;
        self.detach(index);
        self.push_front(index);
        Some(self.nodes[index].value.clone())
    }

    fn put(&mut self, key: Key, value: Value) {
        if self.capacity == 0 {
            return;
        }
        if let Some(&index) = self.map.get(&key) {
            self.nodes[index].value = value;
            self.detach(index);
            self.push_front(index);
            return;
        }

        let node = Node { key: key.clone(), value, prev: None, next: None };
        let index = if self.nodes.len() < self.capacity {
            self.nodes.push(node);
            self.nodes.len() - 1
        } else {
            let Some(tail) = self.tail else { return };
            self.detach(tail);
            self.map.remove(&self.nodes[tail].key);
            self.nodes[tail] = node;
            tail
        };

        self.map.insert(key, index);
        self.push_front(index);
    }

    fn detach(&mut self, index: NodeIndex) {
        let Node { prev, next, .. } = self.nodes[index];
        match prev {
            Some(p) => self.nodes[p].next = next,
            None => self.head = next,
        }
        match next {
            Some(n) => self.nodes[n].prev = prev,
            None => self.tail = prev,
        }
    }

    fn push_front(&mut self, index: NodeIndex) {
        self.nodes[index].prev = None;
        self.nodes[index].next = self.head;
        if let Some(old_head) = self.head {
            self.nodes[old_head].prev = Some(index);
        }
        self.head = Some(index);
        self.tail.get_or_insert(index);
    }
}

struct ShardedLruCache<Key, Value> {
    shards: Vec<Mutex<LruShard<Key, Value>>>,
}

impl<Key, Value> ShardedLruCache<Key, Value>
where
    Key: Hash + Eq + Clone,
    Value: Clone,
{
    fn new(total_capacity: usize, shard_count: usize) -> Self {
        assert!(shard_count > 0 && shard_count.is_power_of_two(), "Shard count must be a power of 2");
        let base = total_capacity / shard_count;
        let rem = total_capacity % shard_count;
        let shards = (0..shard_count)
            .map(|i| Mutex::new(LruShard::with_capacity(base + usize::from(i < rem))))
            .collect();
        Self { shards }
    }

    fn shard_of(&self, key: &Key) -> usize {
        let mut hasher = DefaultHasher::new();
        key.hash(&mut hasher);
        let h = hasher.finish();
        ((h ^ (h >> 16)) as usize) & (self.shards.len() - 1)
    }

    fn get(&self, key: &Key) -> Option<Value> {
        self.shards[self.shard_of(key)].lock().ok()?.get(key)
    }

    fn put(&self, key: Key, value: Value) {
        if let Ok(mut shard) = self.shards[self.shard_of(&key)].lock() {
            shard.put(key, value);
        }
    }
}
```

```rust
// LeetCode Rust Signature
use std::collections::{hash_map::DefaultHasher, HashMap};
use std::hash::{Hash, Hasher};
use std::sync::Mutex;

type NodeIndex = usize;

struct Node {
    key: i32,
    value: i32,
    prev: Option<NodeIndex>,
    next: Option<NodeIndex>,
}

struct Shard {
    map: HashMap<i32, NodeIndex>,
    nodes: Vec<Node>,
    head: Option<NodeIndex>,
    tail: Option<NodeIndex>,
    capacity: usize,
}

impl Shard {
    fn new(capacity: usize) -> Self {
        Self { map: HashMap::with_capacity(capacity), nodes: Vec::with_capacity(capacity), head: None, tail: None, capacity }
    }

    fn get(&mut self, key: i32) -> i32 {
        let Some(&i) = self.map.get(&key) else { return -1 };
        self.detach(i);
        self.push_front(i);
        self.nodes[i].value
    }

    fn put(&mut self, key: i32, value: i32) {
        if self.capacity == 0 { return; }
        if let Some(&i) = self.map.get(&key) {
            self.nodes[i].value = value;
            self.detach(i);
            self.push_front(i);
            return;
        }
        let node = Node { key, value, prev: None, next: None };
        let i = if self.nodes.len() < self.capacity {
            self.nodes.push(node);
            self.nodes.len() - 1
        } else {
            let Some(t) = self.tail else { return };
            self.detach(t);
            self.map.remove(&self.nodes[t].key);
            self.nodes[t] = node;
            t
        };
        self.map.insert(key, i);
        self.push_front(i);
    }

    fn detach(&mut self, i: NodeIndex) {
        let Node { prev, next, .. } = self.nodes[i];
        match prev { Some(p) => self.nodes[p].next = next, None => self.head = next }
        match next { Some(n) => self.nodes[n].prev = prev, None => self.tail = prev }
    }

    fn push_front(&mut self, i: NodeIndex) {
        self.nodes[i].prev = None;
        self.nodes[i].next = self.head;
        if let Some(h) = self.head { self.nodes[h].prev = Some(i); }
        self.head = Some(i);
        self.tail.get_or_insert(i);
    }
}

struct ThreadSafeLruCache {
    shards: Vec<Mutex<Shard>>,
}

impl ThreadSafeLruCache {
    fn new(total_capacity: i32, shard_count: i32) -> Self {
        let total = total_capacity.max(0) as usize;
        let count = shard_count.max(1) as usize;
        let (base, rem) = (total / count, total % count);
        let shards = (0..count).map(|i| Mutex::new(Shard::new(base + usize::from(i < rem)))).collect();
        Self { shards }
    }

    fn shard_of(&self, key: i32) -> usize {
        let mut h = DefaultHasher::new();
        key.hash(&mut h);
        let v = h.finish();
        ((v ^ (v >> 16)) as usize) & (self.shards.len() - 1)
    }

    fn get(&self, key: i32) -> i32 {
        self.shards[self.shard_of(key)].lock().map(|mut s| s.get(key)).unwrap_or(-1)
    }

    fn put(&self, key: i32, value: i32) {
        if let Ok(mut s) = self.shards[self.shard_of(key)].lock() {
            s.put(key, value);
        }
    }
}
```

## Dry Run

**Input:** `ShardedLruCache(4, 2)` (two shards, capacity 2 each).

```
capacity split: base = 2, rem = 0 -> shard 0: cap 2, shard 1: cap 2.

put("a",1): shardOf("a") = hash-spread & 1.  Say shard 0.  shard0 = {a:1}
put("b",2): shard 1 (say).  shard1 = {b:2}
put("c",3): shard 0 (say).  shard0 = {a:1, c:3}
put("d",4): shard 1.  shard1 = {b:2, d:4}
get("a"):   shard 0: move a to tail.  shard0 order = {c, a}.  -> 1
put("e",5): shard 0 -> at cap (2) -> evict the LRU = c.  shard0 = {a:1, e:5}
get("c"):   -1 (evicted from its shard)
```

Concurrency follows from structural partitioning: `get("a")` and `get("b")` address distinct shards (0 and 1), so their locks never contend and two threads serve both requests concurrently. Only keys hashing to the same shard serialize. Each shard enforces exact local LRU, while the combined cache approximates global LRU.

## Complexity

**Time.** Constant work per operation (hash computation, lock acquisition, and $O(1)$ map/list update):

$$
T(n) = O(1) \text{ per operation}
$$

**Space.** Total capacity distributed across all shards:

$$
S = O(\text{capacity})
$$

## Variants and Follow-Ups

- **LRU Cache** ([18.1](lru-cache.md)): The single-threaded structure partitioned by this design.
- **ConcurrentHashMap-based LRU**: An alternative relying on per-bucket striping inside a concurrent map, paired with approximate eviction (such as Caffeine's Window-TinyLFU).
- **Interview follow-up:** *Why must `shardCount` be a power of two?* Routing computes `hash & (shardCount - 1)`, which produces a uniform bitmask index only when `shardCount - 1` consists of contiguous low-order 1-bits. General modulo arithmetic works for arbitrary counts but requires an integer division instruction.
