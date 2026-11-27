# 18.2 LFU Cache

> **Source:** [`src/main/kotlin/cache/LFUCache.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/cache/LFUCache.kt)
> **Pattern:** 3 maps + min-frequency · **Core page**

## The Problem

Design an `LFUCache(capacity)` supporting `get(key)` and `put(key, value)` in $O(1)$ average time each. Each stored key maintains an integer usage counter (`freq`), initialized to `1` upon insertion and incremented by `1` whenever `get(key)` hits or `put(key, value)` updates an existing key:

- `get(key)`: returns the stored value if `key` exists (incrementing its frequency and marking it most recent in its new frequency tier), or `-1` if absent.
- `put(key, value)`: if `key` exists, updates its value and increments its frequency and recency. If `key` is absent and the cache is at `capacity`, evicts the **least frequently used** key; if multiple keys share the minimum frequency, evicts the *least recently used* key among them, then inserts `(key, value)` with frequency `1`. When `capacity == 0`, `put` stores nothing and `get` returns `-1`.

- Constraints: $0 \le \text{capacity} \le 10^4$; up to $10^5$ operations; $0 \le \text{key}, \text{value} \le 10^5$.

## Examples

### Example 1 (Frequency Eviction and LRU Tie-Breaking)

- **Input:**
  ```
  ["LFUCache", "put", "put", "get", "put", "get", "get", "put", "get", "get", "get"]
  [[2], [1, 1], [2, 2], [1], [3, 3], [2], [3], [4, 4], [1], [3], [4]]
  ```
- **Output:** `[null, null, null, 1, null, -1, 3, null, -1, 3, 4]`
- **Explanation:**
  1. `put(1, 1)`, `put(2, 2)` -> `{1: (val=1, freq=1), 2: (val=2, freq=1)}`.
  2. `get(1)` returns `1` and promotes key `1` to `freq=2`.
  3. `put(3, 3)` reaches capacity `2`; key `2` has the minimum frequency (`1`), so key `2` is evicted -> `{1: (1, freq=2), 3: (3, freq=1)}`.
  4. `get(2)` returns `-1` (evicted); `get(3)` returns `3` and promotes key `3` to `freq=2` (more recent than key `1`).
  5. `put(4, 4)` reaches capacity `2`; keys `1` and `3` tie at `freq=2`, so the LRU tie-breaker evicts key `1` -> `{3: (3, freq=2), 4: (4, freq=1)}`.
  6. `get(1)` returns `-1`, `get(3)` returns `3`, and `get(4)` returns `4`.

### Example 2 (Zero Capacity)

- **Input:**
  ```
  ["LFUCache", "put", "get"]
  [[0], [1, 10], [1]]
  ```
- **Output:** `[null, null, -1]`
- **Explanation:** Because `capacity` is `0`, `put(1, 10)` cannot store any entry and immediately returns, so `get(1)` misses and returns `-1`.

<figure>
<img src="../figures/ch18_lfu_cache.svg" alt="LFU Cache diagram"/>
</figure>

## Intuition: Three Maps for Single-Step Bucket Promotion

Consider an `LFUCache` of capacity $C = 2$ after `put(1, 1)` and `put(2, 2)`. Both keys start in frequency bucket `1`, ordered `[1, 2]` from oldest to newest. Calling `get(1)` bumps key `1` from frequency `1` to frequency `2`, leaving bucket `1` with `[2]` and bucket `2` with `[1]`. When `put(3, 3)` arrives at full capacity, the lowest non-empty frequency is `min = 1`, so key `2` is evicted immediately from the front of bucket `1`, and key `3` enters bucket `1`.

Generalizing to arbitrary capacity $C$, maintaining a single doubly-linked list ordered by `(frequency, recency)` fails because promoting a key's frequency by $+1$ can skip over an unbounded number of entries in the same frequency tier, degrading `get` to $O(C)$. A binary min-heap keyed by `(frequency, timestamp)` reduces promotion and eviction to $O(\log C)$ but still violates the strict $O(1)$ contract.

<div class="callout keyidea">
<span class="label">Key idea</span>

Stratifying keys into per-frequency ordered buckets collapses both frequency promotion and recency tie-breaking to $O(1)$ time. Because every access increments a key's frequency by exactly $1$, the scalar `min` can increase only by $+1$ (when bucket `min` becomes empty during a promotion) and resets to $1$ on any fresh insertion. No scan over frequency tiers is ever needed.

</div>

The canonical design composes three maps plus the scalar `min`:

1. `vals: key -> value` for $O(1)$ value lookup.
2. `freq: key -> count` for tracking each key's access count.
3. `lists: count -> LinkedHashSet<key>` mapping each frequency tier to its member keys in insertion (recency) order.

**Operations:**

- `get(key)`: increment `freq[key]`; remove `key` from bucket `count`; if `count == min` and bucket `count` becomes empty, increment `min`; insert `key` into bucket `count + 1`.
- `put(key, value)`: if `key` exists, update `vals[key]` and promote it via `get(key)`. Otherwise, if the cache is at capacity, evict `lists[min].first()` (the oldest key in the lowest-frequency bucket), then insert the new key with frequency `1` and set `min = 1`.

<figure>
<img src="../figures/ch18_lfu_cache_trace.svg" alt="LFU Cache frequency-bucket promotion and minFreq transition trace"/>
</figure>

The state table below tracks `LFUCache(2)` across promotions, eviction, and tie-breaking:

| Operation | `lists[1]` (LRU $\to$ MRU) | `lists[2]` (LRU $\to$ MRU) | `min` | Evicted / Return |
|---|---|---|---|---|
| `put(1, 1)` | `[1]` | `[]` | `1` | void |
| `put(2, 2)` | `[1, 2]` | `[]` | `1` | void |
| `get(1)` | `[2]` | `[1]` | `1` | returns `1` |
| `put(3, 3)` | `[3]` | `[1]` | `1` | evicts `2` |
| `get(3)` | `[]` | `[1, 3]` | `2` | returns `3` (`lists[1]` emptied) |
| `put(4, 4)` | `[4]` | `[3]` | `1` | evicts `1` (oldest in `lists[2]`) |

<div class="callout warn">
<span class="label">Boundary trap</span>

Always guard `put` with `if (capacity <= 0) return` before attempting eviction, because a zero-capacity cache has no valid victim in `lists[min]`. In addition, updating an existing key via `put(key, newValue)` must both overwrite the stored value and promote the key's frequency; forgetting the promotion leaves `freq` stale.

</div>

**Why `LinkedHashSet` for each bucket:** A frequency bucket must support both $O(1)$ arbitrary-key removal (during promotion) and $O(1)$ oldest-key removal (during eviction). An ordered hash set satisfies both requirements.

## Approach 1: Min-Heap of `(freq, timestamp, key)` ($O(\log n)$)

Maintaining entries in a binary min-heap ordered by `(freq, timestamp)` identifies the eviction victim correctly, but updating frequency or evicting requires $O(\log n)$ heap operations.

## Approach 2: Three Maps with Minimum-Frequency Tracking (Optimal)

```kotlin
class LFUCache(capacity: Int) {

    private val vals = mutableMapOf<Int, Int>()                 // key -> value
    private val freq = mutableMapOf<Int, Int>()                 // key -> access count
    private val lists = mutableMapOf<Int, LinkedHashSet<Int>>() // count -> keys (LRU order)
    private val MAX_SIZE = capacity
    private var min = -1

    init {
        lists[1] = LinkedHashSet()
    }

    /**
     * @param key lookup key
     * @return    value, or -1 if absent (and bumps the key's frequency)
     */
    fun get(key: Int): Int {
        if (!vals.containsKey(key)) return -1

        val count = freq[key]!!
        freq[key] = count + 1
        lists[count]?.remove(key)                    // leave the old bucket

        if (count == min && lists[count]?.size == 0) {
            min++                                    // the min bucket emptied: raise it
        }

        if (!lists.containsKey(count + 1)) {
            lists[count + 1] = LinkedHashSet()
        }
        lists[count + 1]?.add(key)                   // join the new bucket (tail = newest)
        return vals[key]!!
    }

    /**
     * @param key   key to store
     * @param value value to store
     */
    fun put(key: Int, value: Int) {
        if (MAX_SIZE <= 0) return
        if (vals.containsKey(key)) {
            vals.put(key, value)
            get(key)                                 // update + bump frequency
            return
        }

        if (vals.size >= MAX_SIZE) {                 // evict: LRU of the min-frequency bucket
            val evict = lists[min]?.first()
            lists[min]?.remove(evict)
            vals.remove(evict)
            freq.remove(evict)
        }

        vals[key] = value
        freq[key] = 1
        min = 1
        lists[1]?.add(key)
    }
}
```

```java
import java.util.*;

public class LFUCache {
    private final Map<Integer, Integer> vals = new HashMap<>();      // key -> value
    private final Map<Integer, Integer> freq = new HashMap<>();      // key -> count
    private final Map<Integer, LinkedHashSet<Integer>> lists = new HashMap<>();  // count -> keys
    private final int capacity;
    private int min = -1;

    /** @param capacity max entries before eviction */
    public LFUCache(int capacity) {
        this.capacity = capacity;
        lists.put(1, new LinkedHashSet<>());
    }

    /**
     * @param key lookup key
     * @return    value, or -1 if absent (and bumps the key's frequency)
     */
    public int get(int key) {
        if (!vals.containsKey(key)) return -1;

        int count = freq.get(key);
        freq.put(key, count + 1);
        lists.get(count).remove(key);                    // leave the old bucket
        if (count == min && lists.get(count).isEmpty()) min++;   // min bucket emptied

        lists.computeIfAbsent(count + 1, k -> new LinkedHashSet<>()).add(key);  // new bucket
        return vals.get(key);
    }

    /**
     * @param key   key to store
     * @param value value to store
     */
    public void put(int key, int value) {
        if (capacity <= 0) return;
        if (vals.containsKey(key)) {
            vals.put(key, value);
            get(key);                                    // update + bump frequency
            return;
        }
        if (vals.size() >= capacity) {                   // evict: LRU of the min bucket
            int evict = lists.get(min).iterator().next();
            lists.get(min).remove(evict);
            vals.remove(evict);
            freq.remove(evict);
        }
        vals.put(key, value);
        freq.put(key, 1);
        min = 1;
        lists.get(1).add(key);
    }
}
```

```cpp
#include <list>
#include <unordered_map>

class LFUCache {
    int cap, minFreq;
    std::unordered_map<int, int> vals;                          // key -> value
    std::unordered_map<int, int> freq;                          // key -> count
    std::unordered_map<int, std::list<int>> buckets;            // count -> keys (LRU order)
    std::unordered_map<int, std::list<int>::iterator> iters;    // key -> its bucket position

    void bump(int key) {
        int f = freq[key]++;
        buckets[f].erase(iters[key]);                           // leave the old bucket
        if (buckets[f].empty() && f == minFreq) minFreq++;      // min bucket emptied
        buckets[f + 1].push_back(key);                          // join the new bucket
        iters[key] = std::prev(buckets[f + 1].end());
    }

public:
    /** @param capacity max entries before eviction */
    LFUCache(int capacity) : cap(capacity), minFreq(0) {}

    /**
     * @param key lookup key
     * @return    value, or -1 if absent (and bumps the key's frequency)
     */
    int get(int key) {
        if (!vals.count(key)) return -1;
        bump(key);
        return vals[key];
    }

    /**
     * @param key   key to store
     * @param value value to store
     */
    void put(int key, int value) {
        if (cap <= 0) return;
        if (vals.count(key)) { vals[key] = value; bump(key); return; }
        if (static_cast<int>(vals.size()) >= cap) {             // evict: LRU of the min bucket
            int evict = buckets[minFreq].front();
            buckets[minFreq].pop_front();
            vals.erase(evict); freq.erase(evict); iters.erase(evict);
        }
        vals[key] = value; freq[key] = 1; minFreq = 1;
        buckets[1].push_back(key);
        iters[key] = std::prev(buckets[1].end());
    }
};
```

```python
from collections import OrderedDict

class LFUCache:
    """@param capacity: max entries before eviction"""

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.vals = {}                       # key -> value
        self.freq = {}                       # key -> count
        self.lists = {1: OrderedDict()}      # count -> keys (LRU order)
        self.min = 1

    def _bump(self, key: int) -> None:
        count = self.freq[key]
        self.freq[key] = count + 1
        del self.lists[count][key]           # leave the old bucket
        if count == self.min and not self.lists[count]:
            self.min += 1                    # min bucket emptied: raise it
        self.lists.setdefault(count + 1, OrderedDict())[key] = None   # new bucket

    def get(self, key: int) -> int:
        """@return: value, or -1 if absent (and bumps the key's frequency)"""
        if key not in self.vals:
            return -1
        self._bump(key)
        return self.vals[key]

    def put(self, key: int, value: int) -> None:
        """@param key: key to store  @param value: value to store"""
        if self.capacity <= 0:
            return
        if key in self.vals:
            self.vals[key] = value
            self._bump(key)                  # update + bump frequency
            return
        if len(self.vals) >= self.capacity:  # evict: LRU of the min bucket
            evict = next(iter(self.lists[self.min]))
            del self.lists[self.min][evict]
            del self.vals[evict], self.freq[evict]
        self.vals[key] = value
        self.freq[key] = 1
        self.min = 1
        self.lists[1][key] = None
```

```rust
// Idiomatic Rust (Arena / Simplified)
use std::collections::HashMap;
use std::hash::Hash;

type NodeIndex = usize;

struct Node<Key, Value> {
    key: Key,
    value: Value,
    freq: usize,
    prev: Option<NodeIndex>,
    next: Option<NodeIndex>,
}

#[derive(Default, Clone, Copy)]
struct Bucket {
    head: Option<NodeIndex>, // most recently used in this frequency tier
    tail: Option<NodeIndex>, // least recently used in this frequency tier
}

struct LfuCache<Key, Value> {
    map: HashMap<Key, NodeIndex>,
    buckets: HashMap<usize, Bucket>,
    nodes: Vec<Node<Key, Value>>,
    min_freq: usize,
    capacity: usize,
}

impl<Key, Value> LfuCache<Key, Value>
where
    Key: Hash + Clone + Eq,
{
    fn with_capacity(capacity: usize) -> Self {
        Self {
            map: HashMap::with_capacity(capacity),
            buckets: HashMap::new(),
            nodes: Vec::with_capacity(capacity),
            min_freq: 0,
            capacity,
        }
    }

    fn get(&mut self, key: &Key) -> Option<&Value> {
        let index = *self.map.get(key)?;
        self.promote(index);
        Some(&self.nodes[index].value)
    }

    fn put(&mut self, key: Key, value: Value) {
        if self.capacity == 0 {
            return;
        }

        if let Some(&index) = self.map.get(&key) {
            self.nodes[index].value = value;
            self.promote(index);
            return;
        }

        let node = Node { key: key.clone(), value, freq: 1, prev: None, next: None };
        let index = if self.nodes.len() < self.capacity {
            self.nodes.push(node);
            self.nodes.len() - 1
        } else {
            let Some(victim) = self.evict() else { return };
            self.nodes[victim] = node;
            victim
        };

        self.map.insert(key, index);
        self.min_freq = 1;
        self.push_front(1, index);
    }

    fn promote(&mut self, index: NodeIndex) {
        let old_freq = self.nodes[index].freq;
        self.detach(old_freq, index);
        if old_freq == self.min_freq && self.buckets.get(&old_freq).and_then(|b| b.head).is_none() {
            self.min_freq += 1;
        }
        self.nodes[index].freq = old_freq + 1;
        self.push_front(old_freq + 1, index);
    }

    fn evict(&mut self) -> Option<NodeIndex> {
        let victim = self.buckets.get(&self.min_freq)?.tail?;
        self.detach(self.min_freq, victim);
        self.map.remove(&self.nodes[victim].key);
        Some(victim)
    }

    fn detach(&mut self, freq: usize, index: NodeIndex) {
        let Node { prev, next, .. } = self.nodes[index];
        let bucket = self.buckets.entry(freq).or_default();
        match prev {
            Some(p) => self.nodes[p].next = next,
            None => bucket.head = next,
        }
        match next {
            Some(n) => self.nodes[n].prev = prev,
            None => bucket.tail = prev,
        }
    }

    fn push_front(&mut self, freq: usize, index: NodeIndex) {
        let bucket = self.buckets.entry(freq).or_default();
        let old_head = bucket.head;
        self.nodes[index].prev = None;
        self.nodes[index].next = old_head;
        if let Some(h) = old_head {
            self.nodes[h].prev = Some(index);
        }
        bucket.head = Some(index);
        bucket.tail.get_or_insert(index);
    }
}
```

```rust
// LeetCode Rust Signature
use std::collections::HashMap;

type NodeIndex = usize;

struct Node {
    key: i32,
    value: i32,
    freq: usize,
    prev: Option<NodeIndex>,
    next: Option<NodeIndex>,
}

#[derive(Default, Clone, Copy)]
struct Bucket {
    head: Option<NodeIndex>,
    tail: Option<NodeIndex>,
}

struct LFUCache {
    map: HashMap<i32, NodeIndex>,
    buckets: HashMap<usize, Bucket>,
    nodes: Vec<Node>,
    min_freq: usize,
    capacity: usize,
}

impl LFUCache {
    fn new(capacity: i32) -> Self {
        let cap = capacity.max(0) as usize;
        Self {
            map: HashMap::with_capacity(cap),
            buckets: HashMap::new(),
            nodes: Vec::with_capacity(cap),
            min_freq: 0,
            capacity: cap,
        }
    }

    fn get(&mut self, key: i32) -> i32 {
        let Some(&index) = self.map.get(&key) else { return -1 };
        self.promote(index);
        self.nodes[index].value
    }

    fn put(&mut self, key: i32, value: i32) {
        if self.capacity == 0 {
            return;
        }
        if let Some(&index) = self.map.get(&key) {
            self.nodes[index].value = value;
            self.promote(index);
            return;
        }

        let node = Node { key, value, freq: 1, prev: None, next: None };
        let index = if self.nodes.len() < self.capacity {
            self.nodes.push(node);
            self.nodes.len() - 1
        } else {
            let Some(victim) = self.buckets.get(&self.min_freq).and_then(|b| b.tail) else { return };
            self.detach(self.min_freq, victim);
            self.map.remove(&self.nodes[victim].key);
            self.nodes[victim] = node;
            victim
        };

        self.map.insert(key, index);
        self.min_freq = 1;
        self.push_front(1, index);
    }

    fn promote(&mut self, index: NodeIndex) {
        let f = self.nodes[index].freq;
        self.detach(f, index);
        if f == self.min_freq && self.buckets.get(&f).and_then(|b| b.head).is_none() {
            self.min_freq += 1;
        }
        self.nodes[index].freq = f + 1;
        self.push_front(f + 1, index);
    }

    fn detach(&mut self, freq: usize, index: NodeIndex) {
        let Node { prev, next, .. } = self.nodes[index];
        let bucket = self.buckets.entry(freq).or_default();
        match prev {
            Some(p) => self.nodes[p].next = next,
            None => bucket.head = next,
        }
        match next {
            Some(n) => self.nodes[n].prev = prev,
            None => bucket.tail = prev,
        }
    }

    fn push_front(&mut self, freq: usize, index: NodeIndex) {
        let bucket = self.buckets.entry(freq).or_default();
        let old_head = bucket.head;
        self.nodes[index].prev = None;
        self.nodes[index].next = old_head;
        if let Some(h) = old_head {
            self.nodes[h].prev = Some(index);
        }
        bucket.head = Some(index);
        bucket.tail.get_or_insert(index);
    }
}
```

## Repository Variant Comparison

> **Sources:** [`src/main/kotlin/cache/LFUCache.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/cache/LFUCache.kt) · `LFUCacheGigaCHAD.kt` · `LfuCacheNobodyDoesItBetter.kt`

### Comparison Table

| File | Core structure | Eviction |
|---|---|---|
| `LFUCache.kt` | `vals` map + `freq` map + `lists` of frequency buckets | Min-frequency bucket's LRU key |
| `LfuCacheNobodyDoesItBetter.kt` | Combined value/frequency entries + frequency buckets | `minFreq` lookup + per-frequency ordered set |
| `LFUCacheGigaCHAD.kt` | Three-map design written with concise Kotlin standard-library combinators | Min-frequency bucket's LRU key |

### Canonical Three-Map Layout (`LFUCache.kt`)

```kotlin
// sketch of the canonical three-map LFU (LFUCache.kt)
// vals: HashMap<Int, Int>          — key -> value
// freq: HashMap<Int, Int>          — key -> frequency
// lists: HashMap<Int, LinkedHashSet<Int>> — frequency -> keys (insertion order = LRU within freq)
// minFreq: Int                     — the eviction target
//
// get: if key absent -> -1; else freq[key]++, move key between buckets, return value
// put: if key present -> update value + frequency; if full -> evict lists[minFreq].first()
```

### Compact Layout (`LfuCacheNobodyDoesItBetter.kt`)

```kotlin
// sketch of the leaner shape (LfuCacheNobodyDoesItBetter.kt)
// keyToFreq: HashMap<Int, Int>
// freqToKeys: HashMap<Int, LinkedHashSet<Int>>
// minFreq tracking via "if the min bucket emptied, minFreq++"
// eviction: freqToKeys[minFreq]!!.first() — the least-recently-used key at the lowest frequency
```

This variant folds the stored value into a paired entry or node, reducing the number of independent maps while preserving identical asymptotic bounds.

### Idiomatic Kotlin Layout (`LFUCacheGigaCHAD.kt`)

This file implements the same three-map structure using Kotlin combinators (`getOrPut`, `withDefault`, and safe-call chains) to minimize boilerplate.

### Shared Correctness Invariant

> **`minFreq` yields the correct victim only when every bucket preserves insertion order:** Eviction removes `freqToKeys[minFreq].first()`, so the oldest key in each frequency tier must occupy the head of its bucket. A `LinkedHashSet` (or doubly-linked list) guarantees this property; an unordered `HashSet` would violate the LRU tie-breaking specification.

### Extended Dry Run

**Input:** `capacity = 2`; `put(1,1), put(2,2), get(1), put(3,3), get(2), get(3), put(4,4)`.

```
put(1,1): freq 1 bucket: [1].  minFreq=1.
put(2,2): freq 1 bucket: [1,2].  minFreq=1.
get(1):   1 -> freq 2 bucket: [1].  freq 1 bucket: [2].  return 1.
put(3,3): full -> evict freq 1 first = 2.  insert 3 at freq 1: [3].  minFreq=1.
get(2):   -1  (2 was least frequent and least recently used)
get(3):   3 -> freq 2: [1, 3].  freq 1 bucket empty -> minFreq=2.
put(4,4): full -> evict freq 2 first = 1 (older than 3 in bucket 2).  insert 4 at freq 1: [4], minFreq=1.
```

Key `2` is evicted first because it has frequency 1. Later, when keys `1` and `3` both have frequency 2, key `1` is evicted because it entered bucket 2 earlier than key `3`.

## Dry Run (Three-Map State)

**Input:** `LFUCache(2)`.

```
put(1,1): vals={1:1}, freq={1:1}, lists={1:{1}}, min=1.
put(2,2): vals={1:1,2:2}, freq={1:1,2:1}, lists={1:{1,2}}, min=1.
get(1):   freq[1]=2.  lists={1:{2}, 2:{1}}.  return 1.
put(3,3): at capacity -> evict lists[min=1].first() = 2 (freq 1, oldest in bucket).
          vals={1:1,3:3}, freq={1:2,3:1}, lists={1:{3}, 2:{1}}, min=1.
get(2):   -1   (2 was evicted: lowest frequency)
```

The frequency tier takes precedence over recency: key `1` (frequency 2) outranks key `2` (frequency 1). Recency breaks ties exclusively within the same frequency bucket.

## Complexity

**Time.** Every operation performs a constant number of hash-map and bucket operations:

$$
T(n) = O(1) \text{ per operation}
$$

**Space.** The maps and buckets hold at most `capacity` entries:

$$
S = O(\text{capacity})
$$

## Variants and Follow-Ups

- **LRU Cache** ([18.1](lru-cache.md)): The single-dimension recency policy without frequency tiers.
- **LFU variants** ([`src/main/kotlin/cache/LFUCacheGigaCHAD.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/cache/LFUCacheGigaCHAD.kt), `LfuCacheNobodyDoesItBetter.kt`): Equivalent three-map designs with different syntactic conventions.
- **Interview follow-up:** *Why is `min` maintained incrementally rather than recomputed?* Because `min` changes in only two ways: a `get` that empties the `min` bucket raises `min` by exactly 1, and a new `put` resets `min` to 1. Both are $O(1)$ local updates, avoiding any linear scan over frequency buckets.
