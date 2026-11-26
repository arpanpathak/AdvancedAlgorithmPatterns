# 10.0 Pattern Primer: Amortized $O(1)$ Lookup and Three Core Techniques

A hash table (or hash set) supports insertion, lookup, and deletion in **amortized $O(1)$** time by mapping each key through a hash function to a bucket index. This performance comes with a fundamental trade-off: **no ordering is preserved**. Sorted order is absent, and iteration order is arbitrary. A recurring algorithmic design decision follows directly from this trade-off: whether a problem requires maintaining sorted order at $O(\log n)$ time per operation, or whether unordered $O(1)$ key access is sufficient.

<figure>
<img src="../figures/ch10_pattern_primer.svg" alt="Pattern Primer diagram"/>
</figure>

<div class="callout keyidea"><span class="label">Key idea</span> A hash table converts repeated linear scans over prior elements into constant-time membership or state queries. When an algorithm needs information about previously observed values, storing that information keyed by value or canonical signature eliminates the inner search loop.</div>

Three recurring techniques account for most hash-table algorithms.

## Technique 1: Complement Lookup

Two Sum ([10.1](two-sum.md)) is the canonical example. Rather than scanning all remaining elements for a matching partner in $O(n^2)$ time, the algorithm records previously visited elements in a map keyed by value. For each new element $x$, it queries whether the required complement (such as $\text{target} - x$) is already present in $O(1)$ time. This transformation converts a search problem into a membership problem, and it generalizes to pair, triple, and prefix-sum target queries.

## Technique 2: Value-to-State Mapping

In many problems, the associated value stored in the map carries the essential algorithmic state rather than mere key presence:

- **Most recent position:** Contains Duplicate II ([10.2](contains-duplicate-ii.md)) maps `value -> index`, retaining the latest position needed to test whether two equal elements lie within distance $k$.
- **Frequency count:** First Unique Character ([10.5](first-unique-character.md)) maps `char -> count`, allowing a second linear pass to identify the earliest character with count $1$.
- **Grouping counter:** The anagram algorithms in [Chapter 9](../ch09-strings/index.md) apply frequency mapping over character alphabets.

The governing design rule is straightforward: whenever a query about a value must be answered during a later iteration, precompute and store the relevant summary state as the value associated with that key.

## Technique 3: Membership Testing and Canonicalization

A **hash set** (a hash table storing keys without associated values) answers membership queries in $O(1)$ expected time:

- **Run-start detection:** Longest Consecutive Sequence ([10.3](longest-consecutive-sequence.md)) checks whether `num - 1` is absent from the set to identify the exact start of each maximal consecutive run.
- **Constraint uniqueness:** Valid Sudoku ([10.4](valid-sudoku.md)) maintains row, column, and sub-box sets so that any duplicate insertion immediately detects a rule violation.
- **Canonical-form bucketing:** Equivalence-class grouping problems (such as the frequency-vector key in [9.2](../ch09-strings/group-anagrams.md) or gap-sequence keys in [10.17](group-shifted-strings.md)) map structurally equivalent inputs to an identical hash key.

## Internal Hash Table Design

The Design HashMap analyses ([10.6](design-hash-map.md) and [10.16](design-hashmap.md)) examine the internal mechanics of a hash table implementation:

- **Hash function:** For integer keys, `key % capacity` maps keys into table indices; choosing a prime capacity reduces clustering across patterned inputs.
- **Collision resolution:** *Open addressing* resolves collisions by probing subsequent slots in the backing array, whereas *separate chaining* stores a linked list or bucket array at each slot.
- **Load factor and resizing:** As the ratio of stored entries to capacity increases, probe lengths grow and lookup latency degrades. Doubling the table capacity and rehashing existing entries preserves amortized $O(1)$ operation cost.

## Complexity Characteristics

Single-key hash table operations run in $O(1)$ amortized expected time, subject to three practical considerations: the constant factor of computing the hash function is non-trivial, the adversarial worst-case time complexity is $O(n)$ when all keys collide into a single bucket or probe chain, and auxiliary space complexity is $O(n)$. When a problem explicitly prohibits auxiliary hash tables or requires $O(1)$ extra space, the input usually possesses structural properties better exploited by two pointers, monotonic stacks, bit manipulation, or in-place sorting.
