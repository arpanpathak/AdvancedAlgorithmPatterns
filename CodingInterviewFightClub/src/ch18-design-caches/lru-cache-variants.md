# 18.9 LRU Cache: Seven Implementations

> **Sources:** [`src/main/kotlin/cache/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/cache) (seven LRU implementations in one directory)
> **Pattern:** variant consolidation page · **Core page**

## The Problem

Section [18.1](lru-cache.md) presents the canonical `LinkedHashMap` and doubly-linked list LRU implementations for a fixed-capacity cache supporting $O(1)$ `get(key)` (returning the stored value or `-1` and promoting the key to most recently used) and $O(1)$ `put(key, value)` (inserting or updating a key and evicting the least recently used entry whenever capacity is exceeded). Because the repository contains seven distinct LRU files exploring different language idioms and boundary-handling strategies, this page consolidates and compares all seven implementations under that identical contract.

## Examples

### Example 1 (Eviction After `get` Promotion)

- **Input:**
  ```
  ["LRUCache", "put", "put", "get", "put", "get"]
  [[2], [1, 1], [2, 2], [1], [3, 3], [2]]
  ```
- **Output:** `[null, null, null, 1, null, -1]`
- **Explanation:** After `put(1, 1)` and `put(2, 2)`, recency order from MRU to LRU is `[2, 1]`. Calling `get(1)` returns `1` and promotes key `1` to MRU, giving `[1, 2]`. Calling `put(3, 3)` exceeds capacity `2`, so the LRU entry `2` is evicted and the cache holds `[3, 1]`. Consequently, `get(2)` returns `-1`.

### Example 2 (Updating an Existing Key Refreshes Recency)

- **Input:**
  ```
  ["LRUCache", "put", "put", "put", "put", "get", "get"]
  [[2], [1, 10], [2, 20], [1, 15], [3, 30], [1], [2]]
  ```
- **Output:** `[null, null, null, null, null, 15, -1]`
- **Explanation:** `put(1, 10)` and `put(2, 20)` establish MRU-to-LRU order `[2, 1]`. Calling `put(1, 15)` overwrites key `1`'s value in place without increasing cache size and promotes key `1` to MRU (`[1, 2]`). When `put(3, 30)` triggers eviction, key `2` (now LRU) is evicted, so `get(1)` returns `15` and `get(2)` returns `-1`.

<figure>
<img src="../figures/ch18_lru_cache_variants.svg" alt="LRU Cache Variants comparison diagram"/>
</figure>

## Intuition: One Representation Invariant Across Seven Implementations

Trace `capacity = 2` on `put(1, 1)`, `put(2, 2)`, `get(1)`, `put(3, 3)`: after `get(1)` promotes key `1` ahead of key `2`, `put(3, 3)` must evict key `2` in $O(1)$ time. Whether the cache delegates recency tracking to `LinkedHashMap`, threads nodes between sentinel `head` and `tail` dummies, or manages nullable head/tail pointers manually, every implementation performs that exact same state transition.

A common misconception when reviewing multiple LRU implementations is treating library-backed maps, sentinel doubly-linked lists, and sentinel-free lists as distinct algorithms. In reality, any single-structure baseline (a plain hash map or a plain linked list) fails either $O(1)$ eviction or $O(1)$ lookup, so every optimal implementation must maintain the exact same coupling invariant between an index table and a recency chain, using $O(C)$ space for capacity $C$.

<div class="callout keyidea">
<span class="label">Key idea</span>

All seven repository implementations realize one mathematical model: a bijection between hash-table keys and doubly-linked list nodes ordered by last-access timestamp. The two implementation families differ only in whether the list links are hidden inside `LinkedHashMap` or exposed as explicit `prev`/`next` node pointers.

</div>

The structural trade-off across all seven files is summarized below:

| File | Core idea | Space | Notes |
|---|---|---|---|
| `LRUCache.kt` | `LinkedHashMap` + remove-reinsert | $O(n)$ | The [18.1](lru-cache.md) baseline; `get` re-inserts to refresh recency |
| `LruCacheNobodyDoesItBetter.kt` | `LinkedHashMap` single-expression methods | $O(n)$ | `get = cache.remove(key)?.also { cache[key] = it } ?: -1` |
| `LRUCacheLinkedList.kt` | HashMap + doubly-linked list | $O(n)$ | Sentinel head and tail; textbook manual implementation |
| `LruCacheBruceLee.kt` | HashMap + doubly-linked list | $O(n)$ | Generic `Node<K, V>` with nullable sentinel fields, `moveToHead`/`removeTail` |
| `LRUCacheBetter.kt` | Generic `LRUCacheLL<K, V>` | $O(n)$ | Doubly-linked list generalized over key and value types |
| `LRUCleanAf.kt` | HashMap + head/tail **without sentinels** | $O(n)$ | Nullable head and tail; `addFirst` handles the empty-list case explicitly |
| `LruCacheFuckYeah.kt` | HashMap + doubly-linked list | $O(n)$ | Sentinel-based generic cache with `require(capacity > 0)` validation |

<div class="callout warn">
<span class="label">Boundary trap</span>

In sentinel-free variants (`LRUCleanAf.kt`), detaching the sole remaining node must set both `head = null` and `tail = null`, and updating `capacity == 1` requires detaching and re-inserting without creating a self-loop (`node.next == node`). Sentinel `head`/`tail` nodes eliminate every one of these branches.

</div>

### The Two Implementation Families

**Family A: `LinkedHashMap` (2 files).** Access-order re-insertion maintains the recency sequence directly: `get` removes and re-inserts the key, `put` updates or evicts `keys.first()`, and the entire cache fits in roughly ten lines of $O(1)$ code. This approach is preferable in production whenever the standard library provides an ordered hash map (JVM `LinkedHashMap` or Python `OrderedDict`).

```kotlin
// LruCacheNobodyDoesItBetter.kt — the whole cache in two methods
class LruCacheNobodyDoesItBetter(private val capacity: Int) {
    private val cache = LinkedHashMap<Int, Int>(capacity)

    fun get(key: Int): Int = cache.remove(key)?.also {
        cache[key] = it                       // re-insert = mark Most Recently Used
    } ?: -1

    fun put(key: Int, value: Int) {
        when {
            cache.containsKey(key) -> cache.remove(key)
            cache.size == capacity -> cache.remove(cache.keys.first())   // evict LRU
        }
        cache[key] = value
    }
}
```

**Family B: HashMap and Manual Doubly-Linked List (5 files).** When an ordered map is unavailable or the specification requires implementing the list directly, a `HashMap<K, Node<K, V>>` supplies $O(1)$ lookup while a doubly-linked list maintains recency order. Sentinel `head` and `tail` nodes eliminate null checks during insertion and eviction. The five files in this family differ primarily in nullability annotations and generic type parameters.

```kotlin
// LRUCacheLinkedList.kt / LruCacheBruceLee.kt — the textbook shape
private class Node<K, V>(
    var key: K? = null,
    var value: V? = null,
    var prev: Node<K, V>? = null,
    var next: Node<K, V>? = null
)

private val cache = HashMap<K, Node<K, V>>()   // key -> node: O(1) lookup
private val head = Node<K, V>()                // dummy head: next is the MRU
private val tail = Node<K, V>()                // dummy tail: prev is the LRU

fun get(key: K): V? = cache[key]?.let {
    moveToHead(it)                             // touch = move to front
    it.value
}

fun put(key: K, value: V) {
    cache[key]?.let {
        it.value = value                       // update value
        moveToHead(it)                         // and refresh recency
        return
    }
    if (cache.size >= capacity) {
        val lru = removeTail()                 // evict the dummy tail's prev
        lru?.key?.let { cache.remove(it) }
    }
    val node = Node(key, value)
    cache[key] = node
    addToHead(node)
}
```

All seven files implement the same underlying algorithm (hash map for $O(1)$ lookup plus linked list for $O(1)$ recency ordering); recognizing this equivalence clarifies why their time and space bounds are identical.

## Approach 1: LinkedHashMap (2-File Family)

Remove and re-insert on access; remove the first key on eviction. Minimal code footprint and low defect surface.

## Approach 2: Manual Doubly-Linked List (5-File Family)

Hash map paired with a sentinel-bounded doubly-linked list. Standard approach when library ordered maps are disallowed.

## Unified Reference Implementation

```kotlin
class LRU<K, V>(private val capacity: Int) {
    private class Node(val key: K, var value: V) {
        var prev: Node? = null
        var next: Node? = null
    }

    private val cache = HashMap<K, Node>()
    private val head = Node(null as K, null as V)   // dummy
    private val tail = Node(null as K, null as V)   // dummy

    init {
        head.next = tail
        tail.prev = head
    }

    fun get(key: K): V? = cache[key]?.also { moveToHead(it) }?.value

    fun put(key: K, value: V) {
        cache[key]?.let { it.value = value; moveToHead(it); return }
        if (cache.size == capacity) removeTail()?.key?.let { cache.remove(it) }
        Node(key, value).also { cache[key] = it; addToHead(it) }
    }

    private fun addToHead(node: Node) {
        node.next = head.next
        node.prev = head
        head.next?.prev = node
        head.next = node
    }

    private fun removeNode(node: Node) {
        node.prev?.next = node.next
        node.next?.prev = node.prev
    }

    private fun moveToHead(node: Node) { removeNode(node); addToHead(node) }

    private fun removeTail(): Node? = tail.prev?.takeIf { it != head }?.also { removeNode(it) }
}
```

## Dry Run

**Input:** `capacity = 2`; operations `put(1,1), put(2,2), get(1), put(3,3), get(2)`.

```
put(1,1): cache={1}.  list: 1 (MRU).
put(2,2): cache={1,2}.  list: 2 -> 1.
get(1):   value 1.  moveToHead -> list: 1 -> 2.   (1 is now MRU)
put(3,3): size == 2 -> evict removeTail() = 2.  cache={1,3}.  list: 3 -> 1.
get(2):   not in cache -> -1   (2 was evicted: it was LRU after the get(1) touch)
```

Because `get(1)` promotes key `1` to the most recently used position, key `2` becomes the least recently used entry and is evicted upon `put(3,3)`. All seven implementations produce identical observable behavior.

## Complexity

**Time.** Every operation executes in $O(1)$ amortized time:

$$
T = O(1) \text{ per operation}
$$

**Space.** The cache stores at most `capacity` entries:

$$
S = O(\text{capacity})
$$

## Variants and Follow-Ups

- **LRU Cache** ([18.1](lru-cache.md)): Full walkthrough with `LinkedHashMap`, doubly-linked list, and Rust arena implementations.
- **LFU Cache** ([18.2](lfu-cache.md)): Eviction by frequency rather than recency, similarly represented by multiple syntactic variants in the repository.
- **Thread-Safe Sharded LRU** ([18.3](thread-safe-lru-cache.md)): Concurrent upgrade using hash-based sharding and per-shard locks.
- **Interview follow-up:** *Which implementation is preferable in production?* A library-backed `LinkedHashMap` (or Python `OrderedDict`) minimizes pointer-management bugs while retaining $O(1)$ complexity. A hand-written doubly-linked list or index arena is appropriate when the language lacks an ordered map or when explicit memory layout is required.
