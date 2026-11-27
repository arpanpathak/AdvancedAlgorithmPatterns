# 18.1 LRU Cache

> **Source:** [`src/main/kotlin/cache/LRUCache.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/cache/LRUCache.kt)
> **Pattern:** LinkedHashMap, access-order · **Core page**

## The Problem

Design a fixed-capacity Least Recently Used (LRU) cache supporting the following operations in $O(1)$ average time each:

- `LRUCache(capacity)`: initializes the cache with a positive integer capacity `capacity`.
- `get(key)`: returns the integer value associated with `key` if present in the cache and marks `key` as the most recently used entry; otherwise returns `-1`.
- `put(key, value)`: updates the value of `key` and marks it as most recently used if `key` already exists; otherwise inserts `(key, value)` as the most recently used entry. If the insertion causes the number of stored keys to exceed `capacity`, evicts the **least recently used** key before completing the operation.

- Constraints: $1 \le \text{capacity} \le 3 \times 10^3$; $0 \le \text{key} \le 10^4$; $0 \le \text{value} \le 10^5$; at most $3 \times 10^5$ calls to `get` and `put`.

## Examples

### Example 1 (Eviction After `get` Promotion)

- **Input:**
  ```
  ["LRUCache", "put", "put", "get", "put", "get", "put", "get", "get", "get"]
  [[2], [1, 1], [2, 2], [1], [3, 3], [2], [4, 4], [1], [3], [4]]
  ```
- **Output:** `[null, null, null, 1, null, -1, null, -1, 3, 4]`
- **Explanation:** Initializing `LRUCache(2)` creates an empty cache of capacity `2`. Calling `put(1, 1)` and `put(2, 2)` yields recency order (MRU to LRU) `[2:2, 1:1]`. Calling `get(1)` returns `1` and promotes key `1` to MRU, giving `[1:1, 2:2]`. Calling `put(3, 3)` exceeds capacity `2`, so the LRU key `2` is evicted and the cache holds `[3:3, 1:1]`; consequently `get(2)` returns `-1`. Next, `put(4, 4)` evicts the new LRU key `1`, leaving `[4:4, 3:3]`. Thus `get(1)` returns `-1`, `get(3)` returns `3` (promoting `3`), and `get(4)` returns `4`.

### Example 2 (In-Place Update Refreshes Recency Without Eviction)

- **Input:**
  ```
  ["LRUCache", "put", "put", "put", "put", "get", "get"]
  [[2], [1, 10], [2, 20], [1, 15], [3, 30], [1], [2]]
  ```
- **Output:** `[null, null, null, null, null, 15, -1]`
- **Explanation:** `put(1, 10)` and `put(2, 20)` fill the cache with MRU-to-LRU order `[2:20, 1:10]`. Calling `put(1, 15)` overwrites key `1` in place without increasing cache size and promotes key `1` ahead of key `2`, giving `[1:15, 2:20]`. Calling `put(3, 30)` then evicts key `2` (the LRU entry), leaving `[3:30, 1:15]`. Therefore `get(1)` returns `15` and `get(2)` returns `-1`.

<figure>
<img src="../figures/ch18_lru_cache.svg" alt="LRU Cache diagram"/>
</figure>

## Intuition: Hash Map for Lookup, Recency List for Eviction

Consider a cache of capacity $C = 2$ starting empty. Inserting `(1, 1)` and `(2, 2)` fills both slots, with key `2` more recent than key `1`. A subsequent `get(1)` refreshes key `1` ahead of key `2`, making key `2` the oldest untouched entry. When `put(3, 3)` arrives and overflows the capacity, key `2` must be evicted immediately without scanning the entire cache.

A single primitive structure fails this simultaneous $O(1)$ contract for general capacity $C$. A plain hash map storing `(value, timestamp)` pairs answers `get` in $O(1)$ time, but eviction requires scanning all $C$ entries to locate the minimum timestamp in $O(C)$ time. Conversely, a doubly-linked list maintains recency order and supports $O(1)$ head insertion and tail eviction, but locating an arbitrary key requires an $O(C)$ linear traversal.

<div class="callout keyidea">
<span class="label">Key idea</span>

Coupling a hash map (`key -> Node`) with a doubly-linked list resolves both bottlenecks. The coupling invariant requires that the map keys and the active list nodes form a strict bijection, with `head.next` holding the most recently used entry and `tail.prev` holding the least recently used entry. Every access detaches the target node in $O(1)$ via its stored map pointer and re-attaches it at the most-recent boundary.

</div>

A `LinkedHashMap` embeds this exact composition in the standard library by threading hash table entries into a doubly-linked list. With **access-order** enabled (`LinkedHashMap(capacity, 0.75f, true)` in Java), every `get` relocates the accessed entry to the *tail* (most recent), leaving the *head* as the least recently used entry. The repository's Kotlin implementation manages recency order explicitly:

- `get(key)`: if present, re-insert the entry (remove followed by put), moving it to the tail of the map.
- `put(key, value)`: if present, remove the existing entry so the re-insertion places it at the tail; if at capacity, evict `cache.keys.first()` (the oldest entry) before inserting.

<figure>
<img src="../figures/ch18_lru_cache_trace.svg" alt="LRU Cache sentinel doubly-linked list pointer evolution diagram"/>
</figure>

Before inspecting the implementation, trace the sentinel doubly-linked list and hash map through `LRUCache(2)`:

| Operation | List State (`HEAD` $\leftrightarrow$ `TAIL`) | Map Keys | Evicted | Return |
|---|---|---|---|---|
| `put(1, 1)` | `HEAD <-> (1:1) <-> TAIL` | `{1}` | none | void |
| `put(2, 2)` | `HEAD <-> (2:2) <-> (1:1) <-> TAIL` | `{1, 2}` | none | void |
| `get(1)` | `HEAD <-> (1:1) <-> (2:2) <-> TAIL` | `{1, 2}` | none | `1` |
| `put(3, 3)` | `HEAD <-> (3:3) <-> (1:1) <-> TAIL` | `{1, 3}` | `2` | void |
| `get(2)` | `HEAD <-> (3:3) <-> (1:1) <-> TAIL` | `{1, 3}` | none | `-1` |

<div class="callout warn">
<span class="label">Boundary trap</span>

Two implementation defects occur frequently in manual doubly-linked lists: forgetting to store `key` inside each `Node` (which prevents $O(1)$ removal of the evicted entry from the hash map during `removeTail()`), and omitting sentinel `head`/`tail` nodes (which introduces four null-pointer edge cases when inserting into an empty list or evicting the sole element).

</div>

**Why move-to-end on access implements LRU:** The least recently used key is the entry whose most recent access occurred furthest in the past. Every `get` or `put` refreshes recency by moving the entry to the most-recent end; consequently, the opposite end always holds the key that has remained untouched longest.

**The manual doubly-linked list implementation:** Pairing a `HashMap<Key, Node>` with a hand-written doubly-linked list implements the exact same semantics without relying on library ordering guarantees. The map provides $O(1)$ node lookup, while the list provides $O(1)$ detachment, front insertion, and tail eviction.

## Approach 1: HashMap with Timestamps ($O(n)$ Eviction)

Storing a monotonic timestamp with each entry in a plain hash map makes `get` $O(1)$, but eviction requires scanning all entries to find the minimum timestamp in $O(\text{capacity})$ time, violating the $O(1)$ contract.

## Approach 2: LinkedHashMap and Doubly-Linked Arena (Optimal)

```kotlin
class LRUCache(private val capacity: Int) {

    private val cache: LinkedHashMap<Int, Int> = LinkedHashMap()

    /**
     * @param key lookup key
     * @return    value, or -1 if absent (and marks the key recently used)
     */
    fun get(key: Int): Int {
        val data = cache[key] ?: -1

        if (data != -1)
            put(key, data)              // re-insert: moves the entry to the tail (most recent)
        return data
    }

    /**
     * @param key   key to store
     * @param value value to store (also marks the key recently used)
     */
    fun put(key: Int, value: Int) {
        if (cache.containsKey(key)) {
            cache.remove(key)           // drop the old entry so the re-insert lands at the tail
        } else if (cache.size == this.capacity) {
            // Eviction policy: remove the least recently used element (the head)
            cache.remove(cache.keys.first())
        }
        cache[key] = value              // insert at the tail
    }
}
```

```java
import java.util.*;

public class LRUCache {
    private final LinkedHashMap<Integer, Integer> cache;

    /** @param capacity max entries before eviction */
    public LRUCache(int capacity) {
        // accessOrder = true: every get moves the entry to the tail (most recent)
        cache = new LinkedHashMap<>(capacity, 0.75f, true) {
            @Override
            protected boolean removeEldestEntry(Map.Entry<Integer, Integer> eldest) {
                return size() > capacity; // auto-evict the LRU entry on overflow
            }
        };
    }

    /**
     * @param key lookup key
     * @return    value, or -1 if absent (and marks the key recently used)
     */
    public int get(int key) {
        return cache.getOrDefault(key, -1);   // accessOrder=true refreshes recency automatically
    }

    /**
     * @param key   key to store
     * @param value value to store (also marks the key recently used)
     */
    public void put(int key, int value) {
        cache.put(key, value);                // put on an existing key also refreshes recency
    }
}
```

```cpp
#include <list>
#include <unordered_map>

class LRUCache {
    std::list<std::pair<int, int>> order;                  // recency order (head = LRU)
    std::unordered_map<int, std::list<std::pair<int, int>>::iterator> map;
    int cap;

    void touch(std::unordered_map<int, std::list<std::pair<int, int>>::iterator>::iterator it) {
        order.splice(order.end(), order, it->second);      // move to the tail (most recent)
    }

public:
    /** @param capacity max entries before eviction */
    LRUCache(int capacity) : cap(capacity) {}

    /**
     * @param key lookup key
     * @return    value, or -1 if absent (and marks the key recently used)
     */
    int get(int key) {
        auto it = map.find(key);
        if (it == map.end()) return -1;
        touch(it);                                          // refresh recency
        return it->second->second;
    }

    /**
     * @param key   key to store
     * @param value value to store (also marks the key recently used)
     */
    void put(int key, int value) {
        auto it = map.find(key);
        if (it != map.end()) {                              // update: refresh recency
            it->second->second = value;
            touch(it);
            return;
        }
        if (static_cast<int>(map.size()) == cap) {          // evict the LRU (head)
            map.erase(order.front().first);
            order.pop_front();
        }
        order.emplace_back(key, value);
        map[key] = std::prev(order.end());
    }
};
```

```python
from collections import OrderedDict

class LRUCache:
    """@param capacity: max entries before eviction"""

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()          # insertion order = recency (tail = most recent)

    def get(self, key: int) -> int:
        """@return: value, or -1 if absent (and marks the key recently used)"""
        if key not in self.cache:
            return -1
        self.cache.move_to_end(key)         # refresh recency
        return self.cache[key]

    def put(self, key: int, value: int) -> None:
        """@param key: key to store  @param value: value to store"""
        if key in self.cache:
            self.cache.move_to_end(key)     # refresh recency on update
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)  # evict the LRU (the head)
```

```rust
// Idiomatic Rust (Arena / Simplified)
use std::collections::HashMap;
use std::hash::Hash;

type NodeIndex = usize;

struct Node<Key, Value> {
    key: Key,
    value: Value,
    prev: Option<NodeIndex>,
    next: Option<NodeIndex>,
}

struct LruCache<Key, Value> {
    map: HashMap<Key, NodeIndex>,
    nodes: Vec<Node<Key, Value>>,
    head: Option<NodeIndex>,
    tail: Option<NodeIndex>,
    capacity: usize,
}

impl<Key, Value> LruCache<Key, Value>
where
    Key: Hash + Clone + Eq,
{
    fn with_capacity(capacity: usize) -> Self {
        assert!(capacity > 0, "Capacity must be greater than zero");
        Self {
            map: HashMap::with_capacity(capacity),
            nodes: Vec::with_capacity(capacity),
            head: None,
            tail: None,
            capacity,
        }
    }

    fn get(&mut self, key: &Key) -> Option<&Value> {
        let index = *self.map.get(key)?;
        self.detach(index);
        self.push_front(index);
        Some(&self.nodes[index].value)
    }

    fn put(&mut self, key: Key, value: Value) {
        if let Some(&index) = self.map.get(&key) {
            self.nodes[index].value = value;
            self.detach(index);
            self.push_front(index);
            return;
        }

        let node = Node { key: key.clone(), value, prev: None, next: None };

        if self.nodes.len() < self.capacity {
            let index = self.nodes.len();
            self.nodes.push(node);
            self.map.insert(key, index);
            self.push_front(index);
            return;
        }

        let Some(index) = self.evict() else { return };
        self.nodes[index] = node;
        self.map.insert(key, index);
        self.push_front(index);
    }

    fn evict(&mut self) -> Option<NodeIndex> {
        let tail = self.tail?;
        self.detach(tail);
        self.map.remove(&self.nodes[tail].key);
        Some(tail)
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
```

```rust
// LeetCode Rust Signature
use std::collections::HashMap;

type NodeIndex = usize;

struct Node {
    key: i32,
    value: i32,
    prev: Option<NodeIndex>,
    next: Option<NodeIndex>,
}

struct LRUCache {
    map: HashMap<i32, NodeIndex>,
    nodes: Vec<Node>,
    head: Option<NodeIndex>,
    tail: Option<NodeIndex>,
    capacity: usize,
}

impl LRUCache {
    fn new(capacity: i32) -> Self {
        let cap = capacity as usize;
        Self {
            map: HashMap::with_capacity(cap),
            nodes: Vec::with_capacity(cap),
            head: None,
            tail: None,
            capacity: cap,
        }
    }

    fn get(&mut self, key: i32) -> i32 {
        let Some(&index) = self.map.get(&key) else { return -1 };
        self.detach(index);
        self.push_front(index);
        self.nodes[index].value
    }

    fn put(&mut self, key: i32, value: i32) {
        if let Some(&index) = self.map.get(&key) {
            self.nodes[index].value = value;
            self.detach(index);
            self.push_front(index);
            return;
        }

        let node = Node { key, value, prev: None, next: None };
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
```

## Hand-Rolled Doubly-Linked List Implementation

> **Sources:** [`src/main/kotlin/cache/LRUCacheLinkedList.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/cache/LRUCacheLinkedList.kt) · `LruCacheBruceLee.kt` · `LRUCacheBetter.kt` · `LRUCleanAf.kt` · `LruCacheFuckYeah.kt`

Section [18.9](lru-cache-variants.md) summarizes the five hand-written list implementations in the repository. Because implementing an LRU cache with a custom doubly-linked list is a standard systems interview requirement, the complete implementation from `LRUCacheLinkedList.kt` is shown below.

### Canonical Sentinel-Node Implementation (`LRUCacheLinkedList.kt`)

```kotlin
class LRUCacheLinkedList(private val capacity: Int) {
    private class Node(val key: Int, var value: Int) {
        var prev: Node? = null
        var next: Node? = null
    }

    private val cache = HashMap<Int, Node>() // Hash map for O(1) access
    private val head = Node(-1, -1)          // Dummy head
    private val tail = Node(-1, -1)          // Dummy tail

    init {
        head.next = tail
        tail.prev = head
    }

    fun get(key: Int): Int {
        val node = cache[key] ?: return -1          // key not found
        moveToHead(node)                            // touch = most recently used
        return node.value
    }

    fun put(key: Int, value: Int) {
        val node = cache[key]
        if (node != null) {
            node.value = value                      // update value
            moveToHead(node)                        // and refresh recency
        } else {
            val newNode = Node(key, value)          // new node to the head
            cache[key] = newNode
            addToHead(newNode)

            if (cache.size > capacity) {            // evict the LRU
                val tailNode = removeTail()
                cache.remove(tailNode.key)
            }
        }
    }

    private fun addToHead(node: Node) {
        node.prev = head
        node.next = head.next
        head.next?.prev = node
        head.next = node
    }

    private fun removeNode(node: Node) {
        node.prev?.next = node.next
        node.next?.prev = node.prev
    }

    private fun moveToHead(node: Node) {
        removeNode(node)
        addToHead(node)
    }

    private fun removeTail(): Node {
        val tailNode = tail.prev!!                  // the dummy tail's prev is the LRU
        removeNode(tailNode)
        return tailNode
    }
}
```

**Design properties of the sentinel-node implementation:**

- **Sentinel `head` and `tail` nodes:** `addToHead` and `removeTail` avoid null-boundary branching because `head.next` and `tail.prev` always refer to valid nodes.
- **Two-step `get`:** A hash lookup followed by `moveToHead` implements recency refresh in $O(1)$ time.
- **Three-case `put`:** Updates an existing entry in place, inserts a new entry at the front, and evicts the tail entry when `cache.size > capacity`.
- **Key-bearing `removeTail`:** Returning the evicted node exposes `tailNode.key` directly so the hash map entry can be removed in $O(1)$ time.

### Sibling Implementations in the Repository

- **`LruCacheBruceLee.kt`:** Generic `<K, V>` implementation with nullable sentinel fields, `moveToHead`/`removeTail` helpers, and a `require(capacity > 0)` precondition.
- **`LRUCacheBetter.kt`:** Generic `LRUCacheLL<K, V>` using sentinel nodes and an explicit `size` counter instead of querying `cache.size`.
- **`LRUCleanAf.kt`:** Sentinel-free variant using nullable `head` and `tail` pointers, where `addFirst` handles the empty-list case explicitly:

```kotlin
private fun addFirst(node: CacheNode<Key, Val>) {
    node.next = head
    node.prev = null
    if (head != null) head!!.prev = node
    head = node
    if (tail == null) tail = head
}
```

Every null check in `LRUCleanAf.kt` corresponds to a boundary branch eliminated by sentinel nodes.

- **`LruCacheFuckYeah.kt`:** Generic sentinel implementation expressing `get` as an idiomatic Kotlin chain (`cache[key]?.also { moveToHead(it) }?.value`).

### Selection Summary

```
Selection criteria for LRU implementations:
├─ LinkedHashMap / OrderedDict available -> LRUCache.kt / LruCacheNobodyDoesItBetter.kt [18.1, 18.9]
└─ Manual doubly-linked list required:
   ├─ Generic <K, V>                     -> LRUCacheBetter.kt / LruCacheFuckYeah.kt
   ├─ Sentinel head/tail (recommended)   -> LRUCacheLinkedList.kt / LruCacheBruceLee.kt
   └─ Sentinel-free (explicit null cases)-> LRUCleanAf.kt
```

### Dry Run (Doubly-Linked List)

**Input:** `capacity = 2`; `put(1,1), put(2,2), get(1), put(3,3), get(2)`.

```
put(1,1): newNode 1.  list: head->1->tail.  cache={1}
put(2,2): newNode 2.  list: head->2->1->tail.  cache={1,2}
get(1):   cache[1] found.  moveToHead(1): remove 1, add 1 -> list: head->1->2->tail.  return 1
put(3,3): new.  list: head->3->1->2->tail.  size 3 > 2 -> removeTail() = 2.  cache={1,3}.  list: head->3->1->tail
get(2):   cache[2] == null -> -1
```

After `put(3,3)`, `removeTail` evicts key `2` because `get(1)` previously promoted key `1` to the front. Sentinel nodes keep every pointer update branch-free, while the hash map preserves $O(1)$ access.

## Dry Run (LinkedHashMap)

**Input:** `LRUCache(2)`.

```
put(1,1): cache = {1:1}.                        size 1
put(2,2): cache = {1:1, 2:2}.                   size 2
get(1):   re-insert 1 -> order {2:2, 1:1}.  return 1
put(3,3): at capacity -> evict cache.keys.first() = 2.  cache = {1:1, 3:3}
get(2):   -1   (2 was evicted as the least recently used)
get(3):   re-insert -> order {1:1, 3:3}.  return 3
```

At `put(3,3)`, key `1` was accessed most recently via `get(1)`, while key `2` remained untouched since insertion; key `2` is therefore evicted from the head of the map.

## Complexity

**Time.** Every operation performs a constant number of hash-map and linked-list updates:

$$
T(n) = O(1) \text{ per operation}
$$

**Space.** The hash map and list store at most `capacity` entries:

$$
S = O(\text{capacity})
$$

## Variants and Follow-Ups

- **LFU Cache** ([18.2](lfu-cache.md)): Adds a frequency dimension, evicting by lowest access count and breaking ties by recency.
- **LRUCacheLinkedList** ([`src/main/kotlin/cache/LRUCacheLinkedList.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/cache/LRUCacheLinkedList.kt)): Manual hash map and doubly-linked list for environments lacking an ordered map.
- **Thread-Safe Sharded LRU** ([18.3](thread-safe-lru-cache.md)): Partitions the cache into independently locked shards for concurrent access.
- **Interview follow-up:** *Why does re-insertion preserve recency in `LinkedHashMap`?* Because iteration order follows insertion order, removing and re-inserting a key moves it from its prior position to the tail. Consequently, the tail always holds the most recently accessed key and `keys.first()` returns the least recently used key in $O(1)$ time.
