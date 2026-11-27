# 18.4 Peeking Iterator

> **Source:** [`src/main/kotlin/design/PeekingIterator.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/design/PeekingIterator.kt)
> **Pattern:** one-element buffer · **Core page**

## The Problem

Design an iterator wrapper `PeekingIterator` that augments a standard forward-only integer iterator (`next` and `hasNext`) with a non-destructive lookahead operation:

- `PeekingIterator(iterator)`: initializes the wrapper around `iterator`.
- `peek()`: returns the next element in the sequence **without advancing** the logical cursor.
- `next()`: returns the next element in the sequence and advances the logical cursor by one position.
- `hasNext()`: returns `true` if at least one unconsumed element remains in the sequence, and `false` otherwise.

- Constraints: $1 \le \text{nums.length} \le 1000$; $1 \le \text{nums}[i] \le 1000$; at most $1000$ calls to `peek`, `next`, and `hasNext`; every call to `peek` and `next` is guaranteed to be valid; all three operations must run in $O(1)$ time and $O(1)$ extra space.

## Examples

### Example 1 (Interleaved `peek`, `next`, and `hasNext` Until Exhaustion)

- **Input:**
  ```
  ["PeekingIterator", "next", "peek", "next", "next", "hasNext"]
  [[[1, 2, 3]], [], [], [], [], []]
  ```
- **Output:** `[null, 1, 2, 2, 3, false]`
- **Explanation:** Construction primes the lookahead buffer with `nextValue = 1` (inner stream remaining: `[2, 3]`). `next()` returns `1` and refills `nextValue = 2` (remaining: `[3]`). `peek()` reads `nextValue = 2` without touching the inner stream, returning `2`. The next `next()` returns the buffered `2` and refills `nextValue = 3` (remaining: `[]`). The final `next()` returns `3` and sets `nextValue = null` because the inner stream is exhausted. Consequently, `hasNext()` checks `nextValue != null` and returns `false`.

### Example 2 (Repeated `peek` Calls on a Single-Element Iterator)

- **Input:**
  ```
  ["PeekingIterator", "hasNext", "peek", "peek", "hasNext", "next", "hasNext"]
  [[[42]], [], [], [], [], [], []]
  ```
- **Output:** `[null, true, 42, 42, true, 42, false]`
- **Explanation:** Construction pulls the sole element into `nextValue = 42`, leaving the inner iterator already exhausted (`inner.hasNext() == false`). Because `hasNext()` inspects `nextValue != null`, it returns `true`. Two consecutive `peek()` calls both read `nextValue` without advancing, returning `42` each time while `hasNext()` remains `true`. Calling `next()` consumes `42`, refills `nextValue = null`, and returns `42`, after which `hasNext()` returns `false`.

<figure>
<img src="../figures/ch18_peeking_iterator.svg" alt="Peeking Iterator diagram"/>
</figure>

## Intuition: One-Element Lookahead Buffering

Trace `PeekingIterator` on `[1, 2, 3]`. During construction, the wrapper pulls `1` out of the underlying iterator and stages it in a single field `nextValue = 1`, while the inner iterator waits before `2`. Calling `next()` returns the staged `1` and refills `nextValue` with `2`; calling `peek()` then reads `nextValue` (`2`) directly without touching the inner iterator, so the subsequent `next()` still returns `2` and stages `3`.

A standard single-pass iterator exposes only destructive consumption (`next()`), so inspecting the next element without advancing is impossible through the base interface alone. Materializing all $n$ elements of the iterator into a list solves `peek()`, but consumes $O(n)$ memory upfront and breaks completely on unbounded or infinite streams.

<div class="callout keyidea">
<span class="label">Key idea</span>

Maintain a single-element lookahead buffer `nextValue` that always sits one step ahead of the consumer's logical cursor. Priming the buffer in the constructor and refilling it during every `next()` call reduces `peek()` to a pure field read and `hasNext()` to a non-null check, keeping all three operations $O(1)$ time and $O(1)$ space.

</div>

The state table below traces `PeekingIterator([1, 2, 3])` across interleaved `peek`, `next`, and `hasNext` calls:

| Operation | `nextValue` Before | Inner Stream Remaining | Return | `nextValue` After |
|---|---|---|---|---|
| `init([1, 2, 3])` | `null` | `[2, 3]` | void | `1` |
| `next()` | `1` | `[3]` | `1` | `2` |
| `peek()` | `2` | `[3]` | `2` | `2` (unchanged) |
| `next()` | `2` | `[]` | `2` | `3` |
| `next()` | `3` | `[]` | `3` | `null` |
| `hasNext()` | `null` | `[]` | `false` | `null` |

```
init:  if inner.hasNext(): nextValue = inner.next()     // prime the buffer
peek(): return nextValue!!                              // read without advancing
next(): val = nextValue; refill the buffer from inner; return val
hasNext(): nextValue != null                            // the buffer IS the answer
```

<div class="callout warn">
<span class="label">Boundary trap</span>

Delegating `hasNext()` directly to `innerIterator.hasNext()` is an off-by-one bug: once the final element is pulled into `nextValue`, `innerIterator.hasNext()` becomes `false` even though the buffered final element has not yet been returned to the caller. When `null` is itself a valid stream element, pair `nextValue` with an explicit boolean `hasPeeked` flag (or `Option<T>`).

</div>

**Why wrap rather than materialize?** This wrapper design generalizes cleanly across the entire family of buffered iterators, including `SkipIterator` and fixed-size `WindowIterator`, each of which pairs a bounded lookahead buffer with a refill invariant.

## Approach 1: Eager Materialization

Copying all elements from the wrapped iterator into an array or list paired with an integer cursor is straightforward, but it sacrifices laziness, requires $O(n)$ memory, and fails entirely on unbounded or infinite streams.

## Approach 2: One-Element Lookahead Buffer (Optimal)

```kotlin
class PeekingIterator(iterator: Iterator<Int>) : Iterator<Int> {
    private val innerIterator = iterator           // capture the wrapped iterator

    private var nextValue: Int? = null             // the buffered "next"

    init {
        // Prime the buffer immediately
        if (innerIterator.hasNext()) {
            nextValue = innerIterator.next()
        }
    }

    /** @return the next element WITHOUT advancing the iterator */
    fun peek(): Int {
        return nextValue!!                         // read the buffer, don't advance
    }

    /** @return the next element and advance */
    override fun next(): Int {
        val current = nextValue

        // Advance the inner iterator to refill the buffer
        if (innerIterator.hasNext()) {
            nextValue = innerIterator.next()
        } else {
            nextValue = null
        }
        return current!!
    }

    /** @return true iff there is a next element */
    override fun hasNext(): Boolean {
        return nextValue != null                   // the buffer IS the answer
    }
}
```

```java
import java.util.Iterator;

public class PeekingIterator implements Iterator<Integer> {
    private final Iterator<Integer> inner;
    private Integer next;                          // the buffered "next"

    /** @param iterator the iterator to wrap */
    public PeekingIterator(Iterator<Integer> iterator) {
        inner = iterator;
        if (inner.hasNext()) next = inner.next();  // prime the buffer
    }

    /** @return the next element WITHOUT advancing the iterator */
    public Integer peek() {
        return next;                               // read the buffer, don't advance
    }

    /** @return the next element and advance */
    @Override
    public Integer next() {
        Integer current = next;
        next = inner.hasNext() ? inner.next() : null;   // refill the buffer
        return current;
    }

    /** @return true iff there is a next element */
    @Override
    public boolean hasNext() {
        return next != null;                       // the buffer IS the answer
    }
}
```

```cpp
#include <iterator>

template <typename It>
class PeekingIterator {
    It inner;                  // wrapped iterator
    typename std::iterator_traits<It>::value_type next;
    bool hasNextValue;

    void refill() {
        if (inner != It{}) {   // (for this design: check the inner's validity / end)
            next = *inner;
            hasNextValue = true;
            ++inner;
        } else {
            hasNextValue = false;
        }
    }

public:
    explicit PeekingIterator(It it) : inner(it) { refill(); }   // prime the buffer

    /** @return the next element WITHOUT advancing the iterator */
    typename std::iterator_traits<It>::value_type peek() const { return next; }

    /** @return the next element and advance */
    typename std::iterator_traits<It>::value_type next() {
        auto v = next;
        refill();                                    // refill the buffer
        return v;
    }

    /** @return true iff there is a next element */
    bool hasNext() const { return hasNextValue; }
};
```

```python
class PeekingIterator:
    """@param iterator: the iterator to wrap"""

    def __init__(self, iterator):
        self.inner = iterator
        self._next = next(iterator, None)     # prime the buffer (None = exhausted)

    def peek(self):
        """@return: the next element WITHOUT advancing the iterator"""
        return self._next                     # read the buffer, don't advance

    def next(self):
        """@return: the next element and advance"""
        current = self._next
        self._next = next(self.inner, None)   # refill the buffer
        return current

    def has_next(self):
        """@return: true iff there is a next element"""
        return self._next is not None         # the buffer IS the answer
```

```rust
struct PeekingIterator<I: Iterator> {
    inner: I,
    next: Option<I::Item>,                    // the buffered "next"
}

impl<I: Iterator> PeekingIterator<I> {
    /// @param iter the iterator to wrap
    fn new(mut iter: I) -> Self {
        PeekingIterator { next: iter.next(), inner: iter }   // prime the buffer
    }

    /// @return the next element WITHOUT advancing the iterator
    fn peek(&self) -> Option<&I::Item> {
        self.next.as_ref()                    // read the buffer, don't advance
    }

    /// @return the next element and advance
    fn next(&mut self) -> Option<I::Item> {
        let current = self.next.take();
        self.next = self.inner.next();        // refill the buffer
        current
    }

    /// @return true iff there is a next element
    fn has_next(&self) -> bool {
        self.next.is_some()                   // the buffer IS the answer
    }
}
```

## Dry run

**Input:** `iterator = [1,2,3]`.

```
init:  nextValue = 1 (primed).

it.next() -> current = 1; refill -> nextValue = 2.  return 1.
it.peek() -> nextValue = 2 (no advance).  inner still positioned after 2.
it.next() -> current = 2; refill -> nextValue = 3.  return 2.
it.next() -> current = 3; refill -> nextValue = null (inner exhausted).  return 3.
it.hasNext() -> nextValue != null? NO -> false ✓
```

The invariant holds at every step: each `next()` call leaves the subsequent element staged in `nextValue`, so any number of `peek()` calls between consecutive `next()` calls perform a constant-time read without disturbing the inner iterator. When the final element (`3`) is buffered, the inner iterator is already exhausted, yet `hasNext()` accurately reports `true` until that buffered element is consumed and `nextValue` transitions to `null`.

## Complexity

**Time.** Every operation (`peek`, `next`, and `hasNext`) performs a constant number of pointer reads and at most one underlying iterator step:

$$
T(n) = O(1) \text{ per operation}
$$

**Space.** The wrapper stores only a single lookahead slot:

$$
S = O(1)
$$

## Variants & follow-ups

- **Flatten Nested List Iterator ([18.5](flatten-nested-list-iterator.md)):** Applies the same lazy-advancement principle, replacing the single-element buffer with an explicit stack of pending nested iterators.
- **Skip Iterator and $k$-Element Lookahead Family:** Generalizing `peek()` to inspect up to $k$ elements ahead replaces the single lookahead field with a bounded ring buffer or deque of capacity $k$.
- **Interview follow-up:** When asked why buffering is necessary rather than advancing the inner iterator on `peek()`, the answer lies in the destructive nature of a forward-only iterator. Calling `inner.next()` during `peek()` consumes the element from the underlying source, making it unavailable to the subsequent `next()` call unless retained. Storing that consumed element in a buffer allows the wrapper to expose the same value repeatedly to `peek()` and once to `next()` while advancing the inner iterator exactly once per logical element.
