# 18.17 Maximum Frequency Stack

> **Source**: [`src/main/kotlin/hashtable/MaximumFrequencyStack.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/hashtable/MaximumFrequencyStack.kt)
> **Pattern**: frequency → group stacks · **Core page**

## The Problem

Design a stack-like data structure supporting `push(val)` and `pop()`, where `pop()` removes and returns the **most frequent** element currently in the stack. If multiple elements tie for the highest frequency, the element pushed **most recently** among those tied elements must be returned. Both operations must run in $O(1)$ time.

- Constraints: at most $2 \times 10^4$ operations.

## Examples

```
["FreqStack","push","push","push","push","push","push","pop","pop","pop","pop"]
[[],[5],[7],[5],[7],[4],[5],[],[],[],[]]
-> [null,null,null,null,null,null,null,5,7,5,4]
```

<figure>
<img src="../figures/ch18_maximum_frequency_stack.svg" alt="Maximum Frequency Stack diagram"/>
</figure>

## Intuition: Partitioning Elements into Per-Frequency Stacks

Trace `push` on `5, 7, 5, 7, 4, 5` by stacking each arrival onto the tier matching its updated count: tier 1 records `[5, 7, 4]` (first arrivals), tier 2 records `[5, 7]` (second arrivals), and tier 3 records `[5]` (third arrival), with `maxFreq = 3`. Popping from tier 3 immediately yields `5` and drops `maxFreq` to `2`; the next pop takes `7` from the top of tier 2 because `7`'s second arrival occurred after `5`'s second arrival.

A priority queue storing `(frequency, timestamp, value)` tuples satisfies both frequency priority and recency tie-breaking, but every `push` and `pop` pays $O(\log n)$ heap-rebalancing overhead across $n$ stored occurrences. Moving a single node between doubly-linked frequency buckets (as in LFU) is also unnecessary here because elements are never deleted from arbitrary positions; removals occur exclusively at the maximum frequency tier.

<div class="callout keyidea">
<span class="label">Key idea</span>

Stratify occurrences into per-frequency stacks `groups[f]` (for each positive integer frequency $f$) without removing earlier occurrences from lower tiers. When `push(val)` raises `freq[val]` to $f$, appending `val` to `groups[f]` records both its frequency tier and its exact chronological arrival order within tier $f$. Popping the top of `groups[maxFreq]` returns the most frequent and most recent value in $O(1)$ time, while automatically exposing its $(f - 1)$-th occurrence in `groups[f - 1]` at the exact historical position.

</div>

<figure>
<img src="../figures/ch18_maximum_frequency_stack_trace.svg" alt="Maximum Frequency Stack stratified frequency-group stacks trace"/>
</figure>

The state progression below traces `push(5, 7, 5, 7, 4, 5)` followed by four `pop()` calls:

| Operation | `groups[1]` | `groups[2]` | `groups[3]` | `maxFreq` | Return |
|---|---|---|---|---|---|
| After `push(5, 7, 5, 7, 4, 5)` | `[5, 7, 4]` | `[5, 7]` | `[5]` | `3` | void |
| `pop()` #1 | `[5, 7, 4]` | `[5, 7]` | `[]` | `2` | `5` |
| `pop()` #2 | `[5, 7, 4]` | `[5]` | `[]` | `2` | `7` |
| `pop()` #3 | `[5, 7, 4]` | `[]` | `[]` | `1` | `5` |
| `pop()` #4 | `[5, 7]` | `[]` | `[]` | `1` | `4` |

```kotlin
val freq = mutableMapOf<Int, Int>()
val groups = mutableMapOf<Int, ArrayDeque<Int>>()   // frequency -> stack
var maxFreq = 0

fun push(`val`: Int) {
    val count = (freq[`val`] ?: 0) + 1
    freq[`val`] = count
    maxFreq = maxOf(maxFreq, count)

    groups.getOrPut(count) { ArrayDeque() }.add(`val`)
}

fun pop(): Int {
    val value = groups[maxFreq]!!.removeLast()      // most frequent, most recent
    freq[value] = freq[value]!! - 1

    if (groups[maxFreq]!!.isEmpty()) maxFreq--      // no more at this frequency
    return value
}
```

<div class="callout warn">
<span class="label">Boundary trap</span>

Always decrement `freq[value]` during `pop()` before returning; omitting the decrement causes subsequent `push(value)` calls to jump over skipped frequency tiers, creating empty gaps in `groups` that break the `maxFreq--` invariant.

</div>

**Why `maxFreq` decrements by at most one.** Because an element can reach frequency `maxFreq` only by first passing through frequency `maxFreq - 1`, whenever `groups[maxFreq]` becomes empty after a pop, `groups[maxFreq - 1]` is guaranteed to contain at least the element just popped (unless `maxFreq` was `1`, in which case the entire stack is now empty and `maxFreq` becomes `0`). Thus `maxFreq--` always identifies the exact next maximum frequency in $O(1)$ time, mirroring the minimum-frequency tracking in the LFU cache of Section [18.2](lfu-cache.md).

## Approach 1: Priority Queue of `(frequency, timestamp, value)` Tuples

Maintaining a max-heap ordered by composite keys `(frequency, timestamp)` resolves both frequency priority and recency tie-breaking, but every `push` and `pop` incurs $O(\log n)$ heap maintenance overhead.

## Approach 2: Per-Frequency Stacks (Optimal)

```kotlin
class FreqStack() {
    val freq = mutableMapOf<Int, Int>()
    val groups = mutableMapOf<Int, ArrayDeque<Int>>()
    var maxFreq = 0

    /**
     * @param val value to push
     */
    fun push(`val`: Int) {
        val count = (freq[`val`] ?: 0) + 1
        freq[`val`] = count
        if (count > maxFreq) maxFreq = count

        if (count !in groups) groups[count] = ArrayDeque()
        groups[count]?.add(`val`)
    }

    /**
     * @return the most frequent (most recent) element
     */
    fun pop(): Int {
        val value = groups[maxFreq]!!.removeLast()
        freq[value] = freq[value]!! - 1

        if (groups[maxFreq]!!.isEmpty()) maxFreq--
        return value
    }
}
```

```java
import java.util.*;

public class FreqStack {
    private final Map<Integer, Integer> freq = new HashMap<>();
    private final Map<Integer, Deque<Integer>> groups = new HashMap<>();
    private int maxFreq = 0;

    /**
     * @param val value to push
     */
    public void push(int val) {
        int count = freq.getOrDefault(val, 0) + 1;
        freq.put(val, count);
        maxFreq = Math.max(maxFreq, count);

        groups.computeIfAbsent(count, k -> new ArrayDeque<>()).push(val);
    }

    /**
     * @return the most frequent (most recent) element
     */
    public int pop() {
        int value = groups.get(maxFreq).pop();
        freq.put(value, freq.get(value) - 1);

        if (groups.get(maxFreq).isEmpty()) maxFreq--;
        return value;
    }
}
```

```cpp
#include <unordered_map>
#include <stack>

class FreqStack {
    std::unordered_map<int, int> freq;
    std::unordered_map<int, std::stack<int>> groups;
    int maxFreq = 0;

public:
    /**
     * @param val value to push
     */
    void push(int val) {
        int count = ++freq[val];
        maxFreq = std::max(maxFreq, count);
        groups[count].push(val);
    }

    /**
     * @return the most frequent (most recent) element
     */
    int pop() {
        int value = groups[maxFreq].top();
        groups[maxFreq].pop();
        freq[value]--;

        if (groups[maxFreq].empty()) maxFreq--;
        return value;
    }
};
```

```python
from collections import defaultdict, deque

class FreqStack:
    def __init__(self):
        self.freq = defaultdict(int)
        self.groups = defaultdict(deque)
        self.max_freq = 0

    def push(self, val: int) -> None:
        self.freq[val] += 1
        count = self.freq[val]
        self.max_freq = max(self.max_freq, count)
        self.groups[count].append(val)

    def pop(self) -> int:
        value = self.groups[self.max_freq].pop()
        self.freq[value] -= 1

        if not self.groups[self.max_freq]:
            self.max_freq -= 1

        return value
```

```rust
use std::collections::HashMap;

struct FreqStack {
    freq: HashMap<i32, i32>,
    groups: HashMap<i32, Vec<i32>>,
    max_freq: i32,
}

impl FreqStack {
    fn new() -> Self {
        Self { freq: HashMap::new(), groups: HashMap::new(), max_freq: 0 }
    }

    /// @param val value to push
    fn push(&mut self, val: i32) {
        let count = self.freq.entry(val).or_insert(0);
        *count += 1;
        self.max_freq = self.max_freq.max(*count);
        self.groups.entry(*count).or_default().push(val);
    }

    /// @return the most frequent (most recent) element
    fn pop(&mut self) -> i32 {
        let value = self.groups.get_mut(&self.max_freq).unwrap().pop().unwrap();

        let f = self.freq.get_mut(&value).unwrap();
        *f -= 1;

        if self.groups.get(&self.max_freq).unwrap().is_empty() {
            self.max_freq -= 1;
        }

        value
    }
}
```

## Dry run

**Input:** `push(5), push(7), push(5), push(7), push(4), push(5)`.

```
push 5: freq 1.  groups[1]: [5].  max 1.
push 7: freq 1.  groups[1]: [5,7].  max 1.
push 5: freq 2.  groups[2]: [5].  max 2.
push 7: freq 2.  groups[2]: [5,7].  max 2.
push 4: freq 1.  groups[1]: [5,7,4].  max 2.
push 5: freq 3.  groups[3]: [5].  max 3.

pop: groups[3] -> 5.  freq 5->2.  groups[3] empty -> max 2.
pop: groups[2] -> 7 (most recent of the freq-2 stack).  freq 7->1.  max 2.
pop: groups[2] -> 5.  freq 5->1.  empty -> max 1.
pop: groups[1] -> 4 (most recent).  freq 4->0.

Output: [5,7,5,4] ✓
```

Tie-breaking emerges directly from the per-frequency stack discipline: inside `groups[2] = [5, 7]`, `7` sits above `5` because its second occurrence was pushed later, so `pop()` returns `7` before `5`. Decrementing `maxFreq` whenever the top bucket empties tracks the active maximum in constant time without a priority queue or explicit timestamps.

## Complexity

**Time.** Both `push` and `pop` perform a constant number of hash-map and stack operations:

$$
T = O(1)
$$

**Space.** Each pushed occurrence adds one entry to a frequency stack, so total memory is linear in the number of stored elements $n$:

$$
S = O(n)
$$

## Variants & follow-ups

- **LFU Cache** ([18.2](lfu-cache.md)): extends the frequency-bucket architecture with fixed capacity and eviction of the least frequently used key.
- **Interview follow-up (why frequency stacks outperform a priority queue):** Ordering by the composite key `(frequency, recency)` in a binary heap requires $O(\log n)$ time per operation. Indexing buckets by frequency in a hash map handles the frequency dimension in $O(1)$, while each bucket's LIFO stack handles recency tie-breaking in $O(1)$, capturing the frequency-bucket principle of LFU cache design in its purest form.
