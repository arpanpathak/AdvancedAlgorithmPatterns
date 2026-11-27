# 18.5 Flatten Nested List Iterator

> **Source:** [`src/main/kotlin/stack/FlattenNestedListIterator.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/FlattenNestedListIterator.kt)
> **Pattern:** stack of nested lists · **Core page**

## The Problem

Design a **lazy iterator** (`NestedIterator(nestedList)`) that flattens an arbitrarily nested list of integers. Each element implements the `NestedInteger` interface with three methods: `isInteger()` (returns `true` if it holds a single integer), `getInteger()` (returns that integer), and `getList()` (returns the nested `List<NestedInteger>` if it holds a list, which may itself be empty). The iterator must support:

- `next()`: returns the next integer in left-to-right depth-first flattened order.
- `hasNext()`: returns `true` if at least one unvisited integer remains anywhere in the remaining nested structure, and `false` otherwise (skipping empty sublists such as `[]` or `[[]]`).

- Constraints: nesting depth may be arbitrary; total nested elements $\le 5 \times 10^4$; integer values lie in $[-10^6, 10^6]$.

## Examples

### Example 1

- **Input:** `nestedList = [[1, 1], 2, [1, 1]]`
- **Output:** `[1, 1, 2, 1, 1]`
- **Explanation:** Repeatedly calling `next()` while `hasNext()` returns `true` expands the first sublist `[1, 1]` to emit `1` and `1`, emits the scalar `2`, and then expands the trailing sublist `[1, 1]` to emit `1` and `1`. After the fifth integer, no elements remain and `hasNext()` returns `false`.

### Example 2 (Deep Nesting and Empty Sublists)

- **Input:** `nestedList = [1, [4, [], [6]], [[]]]`
- **Output:** `[1, 4, 6]`
- **Explanation:** The iterator emits `1`, then expands `[4, [], [6]]` to emit `4`, skips the empty sublist `[]`, and expands `[6]` to emit `6`. On the next `hasNext()` call, it unpacks `[[]]` and its empty inner list `[]`, finds no remaining integers, and returns `false`.

<figure>
<img src="../figures/ch18_flatten_nested_list_iterator.svg" alt="Flatten Nested List Iterator diagram"/>
</figure>

## Intuition: On-Demand Expansion Using an Explicit Stack

Trace the nested input `[1, [4, [6]], []]` on an explicit stack. Pushing the top-level items in reverse order yields `[[], [4, [6]], 1]` with `1` at the top, so the first `next()` returns `1` immediately without unpacking `[4, [6]]`. Only when `hasNext()` sees the sublist `[4, [6]]` exposed on top does it pop that sublist and push its children in reverse (`[6]` then `4`), exposing `4` next; at the very end, `hasNext()` pops the trailing empty list `[]`, leaves the stack empty, and returns `false`.

For an input containing $n$ total nested integers and sublists, eagerly flattening the entire structure inside the constructor requires $O(n)$ upfront time and $O(n)$ space even if the consumer reads only the first element. Conversely, unpacking a nested list lazily inside `next()` fails when trailing nested lists are empty (such as `[1, [], [[]]]`), because `hasNext()` would mistakenly report `true` before discovering that no integers remain.

<div class="callout keyidea">
<span class="label">Key idea</span>

Maintain an explicit LIFO stack of unexpanded `NestedInteger` items pushed in **reverse order**, and place the expansion loop inside `hasNext()`. Whenever the stack top is a list, `hasNext()` pops it and pushes its children in reverse order until either an integer sits at the top or the stack empties. Every `NestedInteger` is pushed once and popped once across the entire traversal, yielding $O(1)$ amortized cost per operation.

</div>

The state table below traces lazy expansion on `[1, [4, [6]], []]`:

| Call | Stack Before (Bottom $\to$ Top) | Expansion Work | Stack After (Bottom $\to$ Top) | Return |
|---|---|---|---|---|
| `init` | `[]` | push reversed | `[[], [4, [6]], 1]` | void |
| `hasNext()` | `[[], [4, [6]], 1]` | top `1` is integer | `[[], [4, [6]], 1]` | `true` |
| `next()` | `[[], [4, [6]], 1]` | pop `1` | `[[], [4, [6]]]` | `1` |
| `hasNext()` | `[[], [4, [6]]]` | unpack `[4, [6]]` | `[[], [6], 4]` | `true` |
| `next()` | `[[], [6], 4]` | pop `4` | `[[], [6]]` | `4` |
| `hasNext()` | `[[], [6]]` | unpack `[6]` | `[[], 6]` | `true` |
| `next()` | `[[], 6]` | pop `6` | `[[]]` | `6` |
| `hasNext()` | `[[]]` | pop empty `[]` | `[]` | `false` |

```
init:  push all items in reverse order (so item[0] is on top)
hasNext():
    while stack not empty and top is a list:
        pop the list; push its elements in reverse
    return stack not empty        # the top is now an integer (or stack is empty)
next(): return stack.pop() as Int   # hasNext guaranteed the top is an integer
```

<div class="callout warn">
<span class="label">Boundary trap</span>

Always perform list expansion inside `hasNext()`, not inside `next()`. Deeply nested empty lists such as `[[], [[]]]` contain zero integers; only running the expansion loop in `hasNext()` ensures those empty containers are drained before returning `false`.

</div>

**Preserving left-to-right order through reversed pushes.** Because a stack operates in last-in, first-out (LIFO) order, pushing the elements of a sublist `[a, b, c]` in reverse sequence (`c`, then `b`, then `a`) places `a` at the top, ensuring that elements emerge in their original left-to-right order.

## Approach 1: Eager Recursive Flattening

A recursive depth-first traversal inside the constructor collects all integers into a flat array, and `next()` advances an array cursor. Although `next()` and `hasNext()` run in worst-case $O(1)$ time, this strategy sacrifices laziness and materializes all $n$ integers upfront.

## Approach 2: Explicit Stack with On-Demand Expansion (Optimal)

```kotlin
class NestedIterator(nestedList: List<NestedInteger>) {
    private val stack = ArrayDeque<NestedInteger>()

    init {
        // Initialize the stack with the nested list, reversed so we can pop from the top
        for (item in nestedList.reversed()) {
            stack.addLast(item)
        }
    }

    /** @return the next integer (hasNext guarantees the top is an integer) */
    fun next(): Int {
        return stack.removeLast().getInteger()!!
    }

    /** @return true iff another integer remains; expands nested lists on demand */
    fun hasNext(): Boolean {
        // Make sure the top of the stack is an integer; if not, pop the nested list
        while (stack.isNotEmpty() && !stack.last().isInteger()) {
            val current = stack.removeLast()
            val nestedList = current.getList()
            // Push the elements of the nested list in reverse order
            for (item in nestedList!!.reversed()) {
                stack.addLast(item)
            }
        }
        return stack.isNotEmpty() && stack.last().isInteger()
    }
}
```

```java
import java.util.*;

public class NestedIterator implements Iterator<Integer> {
    private final Deque<NestedInteger> stack = new ArrayDeque<>();

    /** @param nestedList the nested list to flatten */
    public NestedIterator(List<NestedInteger> nestedList) {
        for (int i = nestedList.size() - 1; i >= 0; i--) stack.push(nestedList.get(i));
    }

    /** @return the next integer (hasNext guarantees the top is an integer) */
    @Override
    public Integer next() {
        return stack.pop().getInteger();
    }

    /** @return true iff another integer remains; expands nested lists on demand */
    @Override
    public boolean hasNext() {
        while (!stack.isEmpty() && !stack.peek().isInteger()) {
            List<NestedInteger> list = stack.pop().getList();

            for (int i = list.size() - 1; i >= 0; i--) stack.push(list.get(i));
        }

        return !stack.isEmpty();
    }
}
```

```cpp
#include <vector>

// NestedInteger interface (problem-defined):
//   bool isInteger(); int getInteger(); vector<NestedInteger>& getList();

class NestedIterator {
    std::vector<NestedInteger> stack;

    void pushReverse(const std::vector<NestedInteger>& list) {
        for (auto it = list.rbegin(); it != list.rend(); ++it) stack.push_back(*it);
    }

public:
    /** @param nestedList the nested list to flatten */
    NestedIterator(std::vector<NestedInteger>& nestedList) { pushReverse(nestedList); }

    /** @return the next integer (hasNext guarantees the top is an integer) */
    int next() {
        int v = stack.back().getInteger();
        stack.pop_back();
        return v;
    }

    /** @return true iff another integer remains; expands nested lists on demand */
    bool hasNext() {
        while (!stack.empty() && !stack.back().isInteger()) {
            auto list = stack.back().getList();
            stack.pop_back();
            pushReverse(list);
        }

        return !stack.empty();
    }
};
```

```python
class NestedIterator:
    """@param nested_list: the nested list to flatten"""

    def __init__(self, nested_list):
        self.stack = list(reversed(nested_list))   # reversed so the first item is on top

    def next(self) -> int:
        """@return: the next integer (hasNext guarantees the top is an integer)"""
        return self.stack.pop().get_integer()

    def has_next(self) -> bool:
        """@return: true iff another integer remains; expands nested lists on demand"""

        while self.stack and not self.stack[-1].is_integer():
            nested = self.stack.pop().get_list()
            self.stack.extend(reversed(nested))    # push in reverse to preserve order

        return bool(self.stack)
```

```rust
// Illustrative: the NestedInteger enum is problem-defined; the iterator's
// stack-with-reverse-push logic is identical to the Kotlin/Java/C++ blocks.
impl Solution {
    // (No standalone type; see the Kotlin/Java/C++ implementations for the pattern.)
}
```

## Dry run

**Input:** `[[1,1],2,[1,1]]` (top-level items: `L[1,1]`, `2`, `L[1,1]`).

```
init: stack = [L[1,1], 2, L[1,1]] (top = L[1,1])

hasNext(): top is a list -> pop L[1,1], push 1,1 (reversed).  stack = [1, 1, 2, L[1,1]].
  top is integer -> true.  next() -> 1.   stack = [1, 2, L[1,1]]
hasNext(): top is integer -> true.  next() -> 1.   stack = [2, L[1,1]]
hasNext(): true.  next() -> 2.   stack = [L[1,1]]
hasNext(): top is a list -> pop, push 1,1.  stack = [1, 1].  true.  next() -> 1.  stack = [1]
hasNext(): true.  next() -> 1.   stack = []
hasNext(): false ✓
```

Expansion occurs strictly on demand: the second `L[1,1]` remains unexpanded on the stack until all preceding items have been consumed. Because each nested item is pushed once and popped once over the lifetime of the iterator, the amortized cost per operation is $O(1)$.

## Complexity

**Time.** Each nested integer or sublist is pushed once and popped once across a full iteration, giving amortized constant time per operation:

$$
T(n) = O(1) \text{ amortized per operation}
$$

**Space.** In the worst case, the stack holds all top-level and partially expanded elements simultaneously:

$$
S(n) = O(n)
$$

## Variants & follow-ups

- **Peeking Iterator** ([18.4](peeking-iterator.md)): a single-element lookahead member of the lazy-iterator design family.
- **Mini Parser and Nested List Weight Sum:** related recursive structures processed via depth-first traversal rather than lazy streaming.
- **Interview follow-up (why expansion belongs in `hasNext()`):** Under the standard iterator contract, callers invoke `hasNext()` before `next()`, and empty sublists must be skipped before reporting whether an integer exists. Placing the expansion loop in `hasNext()` guarantees that `next()` executes in worst-case $O(1)$ time while keeping empty sublists transparent and avoiding eager constructor materialization.
