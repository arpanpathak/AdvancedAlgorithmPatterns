# 18.0 Pattern Primer: Composing Structures

Data-structure design problems specify *complexity contracts* that require a set of operations to execute within strict asymptotic bounds, typically $O(1)$. Because no single primitive structure satisfies every requirement simultaneously, the core engineering task is **composition**: pairing complementary structures and maintaining invariants that keep them synchronized.

<figure>
<img src="../figures/ch18_pattern_primer.svg" alt="Pattern Primer: Composing Data Structures diagram"/>
</figure>

<div class="callout keyidea">
<span class="label">Key idea</span>

Every constant-time data structure design pairs one primary index for membership (typically a hash map) with a secondary structure for ordering, random indexing, or deferred updates, coupled by a strict representation invariant.

</div>

## Map and Order (LRU)

Supporting `get` and `put` in $O(1)$ time requires a hash map. Evicting the *least recently used* entry introduces a recency ordering. The standard library composition is a **LinkedHashMap with access-order**: a hash map whose entries are threaded into a doubly-linked list and relocated to the tail on every access. Overriding `removeEldestEntry` automatically evicts the head upon overflow. The manual equivalent pairs a hash map (`key -> node`) with a doubly-linked list (or an index-based arena in Rust).

## Count and Buckets (LFU)

Least Frequently Used (LFU) eviction removes the entry with the lowest access count, breaking ties by recency. The canonical composition uses **three maps**: `key -> value`, `key -> frequency`, and `frequency -> LinkedHashSet<key>`. Each access promotes a key from bucket $f$ to bucket $f + 1$, while eviction removes the oldest entry from the bucket at `minFreq`. Because each operation moves a key by at most one frequency level, `minFreq` updates in $O(1)$ time without scanning.

## Random Access and Constant-Time Deletion (GetRandom)

Contiguous arrays support $O(1)$ uniform random indexing, whereas hash maps support $O(1)$ membership testing. Combining both via **swap-remove** achieves $O(1)$ deletion without leaving gaps: the target element is swapped with the final element in the array, the array pops its last slot, and the map updates the moved element's index. The invariant is that the array stores the exact set of keys present in the map in a compact prefix.

## Deferred State (Iterators and the Increment Stack)

Stateful iterators and range-update stacks avoid upfront materialization by deferring work until consumption. The [Peeking Iterator](peeking-iterator.md) buffers a single lookahead element; the [Flatten Nested List Iterator](flatten-nested-list-iterator.md) maintains a stack of unexpanded sublists and flattens on demand. Similarly, the [Increment Stack](design-a-stack-with-increment-operations.md) records bulk increments in an auxiliary array and propagates each accumulated delta downward by one slot during `pop`, achieving $O(1)$ time per operation without touching the entire stack.

## The Design Checklist

1. **Specify the contract:** List every operation along with its required time and space complexity.
2. **Assign responsibilities:** Select the primitive structure that delivers each operation's bound (a hash map for membership, a linked list for recency, an array for uniform random indexing).
3. **Define the coupling invariant:** State the exact relationship every operation must preserve (for example, the doubly-linked list contains the exact keys of the hash map in recency order).
4. **Formalize eviction and cleanup:** Specify the exact boundary rule (LRU head removal, LFU minimum-bucket head removal, swap-remove, or buffer refill).

Stating the invariant before writing code ensures that every state transition remains consistent across all edge cases.
