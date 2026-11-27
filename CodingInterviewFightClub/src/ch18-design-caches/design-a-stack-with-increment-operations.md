# 18.6 Design A Stack With Increment Operations

> **Source:** [`src/main/kotlin/stack/DesignAStackWithIncrementOperations.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/DesignAStackWithIncrementOperations.kt)
> **Pattern:** lazy increment array · **Core page**

## The Problem

Design a bounded LIFO stack initialized with `CustomStack(maxSize)` that supports three operations, each in $O(1)$ time:

- `push(x)`: adds integer `x` to the top of the stack if the current size is strictly less than `maxSize`; otherwise ignores the call.
- `pop()`: removes and returns the top element of the stack, or returns `-1` if the stack is empty.
- `increment(k, val)`: adds `val` to the **bottom `k`** elements of the stack. If the stack contains fewer than `k` elements, every element currently in the stack is incremented by `val`.

- Constraints: $1 \le \text{maxSize} \le 10^5$; up to $10^5$ total calls across all operations; $1 \le k \le 10^5$; $0 \le x, \text{val} \le 10^4$.

## Examples

### Example 1

- **Input:**
  ```
  ["CustomStack", "push", "push", "pop", "push", "push", "push", "increment", "increment", "pop", "pop", "pop", "pop"]
  [[3], [1], [2], [], [2], [3], [4], [5, 100], [2, 100], [], [], [], []]
  ```
- **Output:** `[null, null, null, 2, null, null, null, null, null, 103, 202, 201, -1]`
- **Explanation:** Tracing the stack from bottom to top:
  1. `push(1)`, `push(2)` -> `[1, 2]`; `pop()` removes and returns `2` -> `[1]`.
  2. `push(2)`, `push(3)` -> `[1, 2, 3]`; `push(4)` is ignored because the stack is already at capacity `3`.
  3. `increment(5, 100)` adds `100` to all `min(5, 3) = 3` elements -> `[101, 102, 103]`.
  4. `increment(2, 100)` adds `100` to the bottom `2` elements -> `[201, 202, 103]`.
  5. Three `pop()` calls return `103`, `202`, and `201` in LIFO order; the fourth `pop()` sees an empty stack and returns `-1`.

### Example 2 (Empty Increment and Selective Bottom Update)

- **Input:**
  ```
  ["CustomStack", "increment", "pop", "push", "increment", "push", "increment", "pop", "pop"]
  [[2], [3, 10], [], [5], [1, 7], [9], [1, 3], [], []]
  ```
- **Output:** `[null, null, -1, null, null, null, null, 9, 15]`
- **Explanation:**
  1. `increment(3, 10)` on an empty stack has no effect; `pop()` returns `-1`.
  2. `push(5)` gives `[5]`, and `increment(1, 7)` updates the bottom element to `[12]`.
  3. `push(9)` gives `[12, 9]`, and `increment(1, 3)` adds `3` to the bottom `1` element (`12 + 3 = 15`), leaving the top `9` unchanged -> `[15, 9]`.
  4. The two `pop()` calls return `9` first, then `15`.

<figure>
<img src="../figures/ch18_design_a_stack_with_increment_operations.svg" alt="Design A Stack With Increment Operations diagram"/>
</figure>

## Intuition: Recording Deferred Increments and Propagating on Pop

Trace `CustomStack(3)` after pushing `1, 2, 3`, with a parallel delta array `increments = [0, 0, 0]`. When `increment(5, 100)` arrives, it clamps `5` to the current stack size `3` and adds `100` to only the top affected slot: `increments[2] = 100`. When `increment(2, 100)` arrives, it adds `100` to only `increments[1] = 100`. Nothing below is touched yet. When `pop()` removes `3` at index `2`, it adds `increments[2]` to return `103`, carries that `100` down into `increments[1]` (raising it to `200`), and zeroes `increments[2]`. The next `pop()` removes `2` at index `1`, returns `2 + 200 = 202`, and carries `200` down to index `0`.

By contrast, an eager implementation of `increment(k, val)` loops over the bottom $\min(k, \text{size})$ entries and adds `val` directly, degrading a sequence of $n$ increment operations to $O(k \cdot n)$ total time. Because stack elements are observable only when popped from the top in strict LIFO order, eager mutation performs wasted work on buried elements that cannot be read until every element above them is popped.

<div class="callout keyidea">
<span class="label">Key idea</span>

Maintain a parallel lazy-delta array `increments[0..maxSize-1]` where `increments[i]` represents a deferred addition applicable to the entire prefix $[0 \dots i]$. Then `increment(k, val)` performs a single $O(1)$ write at `limit = min(k, size) - 1`. When `pop()` removes slot `index`, it adds `increments[index]` to the returned value, carries `increments[index]` down to `increments[index - 1]`, and resets `increments[index] = 0`, preserving exact values in $O(1)$ per operation.

</div>

The state table below traces lazy accumulation and downward carry on `CustomStack(3)` after pushing `1, 2, 3`:

| Operation | `stack` | `increments` | Return | Mechanism |
|---|---|---|---|---|
| Initial (`push 1, 2, 3`) | `[1, 2, 3]` | `[0, 0, 0]` | void | All deltas zero |
| `increment(5, 100)` | `[1, 2, 3]` | `[0, 0, 100]` | void | `limit = min(5, 3) - 1 = 2` |
| `increment(2, 100)` | `[1, 2, 3]` | `[0, 100, 100]` | void | `limit = min(2, 3) - 1 = 1` |
| `pop()` (index `2`) | `[1, 2]` | `[0, 200, 0]` | `103` | `3 + 100`, carry `100` to slot `1` |
| `pop()` (index `1`) | `[1]` | `[200, 0, 0]` | `202` | `2 + 200`, carry `200` to slot `0` |
| `pop()` (index `0`) | `[]` | `[0, 0, 0]` | `201` | `1 + 200`, no lower slot |

```
increments[min(k, size) - 1] += val      # O(1): covers all bottom k elements

pop():
    value = stack.removeLast() + increments[index]
    if index > 0: increments[index - 1] += increments[index]   # carry to the element below
    increments[index] = 0                                      # reset
    return value
```

<div class="callout warn">
<span class="label">Boundary trap</span>

Two resets and clamps are mandatory: first, resetting `increments[index] = 0` during `pop()` prevents a future `push()` into that slot from inheriting stale deltas; second, clamping `limit = min(k, stack.size) - 1` and checking `if (limit >= 0)` prevents out-of-bounds writes when `increment` is called on an empty stack or with `k > stack.size`.

</div>

**Correctness of downward propagation.** Consider any stack slot at index $m \in [0, \text{size} - 1]$ carrying a pending prefix delta `increments[m]`. Because of last-in, first-out (LIFO) ordering, no element below index $m$ can be popped before element $m$ itself is popped. When element $m$ is eventually popped, it adds `increments[m]` to its own return value and transfers that exact delta into `increments[m - 1]`; in the algorithm, that single carry addition preserves the exact pending sum for the remaining prefix $[0 \dots m - 1]$ before slot $m$ is reset to `0`.

## Approach 1: Eager Increment ($O(k)$ per Call)

Looping from index `0` to `min(k, size) - 1` and adding `val` directly to each stack entry is straightforward, but a sequence of $n$ increment operations degrades to $O(k \cdot n)$ total time.

## Approach 2: Lazy Increment with Downward Carry (Optimal)

```kotlin
class DesignAStackWithIncrementOperations(maxSize: Int) {
    var maxSize = maxSize
    var stack = ArrayDeque<Int>()
    var increments = IntArray(maxSize)

    /** @param x element to push (ignored when full) */
    fun push(x: Int) {
        if (stack.size < maxSize)
            stack.addLast(x)
    }

    /** @return the popped value (with any pending increments), or -1 when empty */
    fun pop(): Int {
        if (stack.isEmpty()) return -1

        val index = stack.size - 1
        val value = stack.removeLast() + increments[index]

        if (index > 0) {
            increments[index - 1] += increments[index]   // carry the increment to the element below
        }
        increments[index] = 0                            // reset after applying

        return value
    }

    /** @param k   apply to the bottom k elements
     *  @param val amount to add (lazily recorded) */
    fun increment(k: Int, `val`: Int) {
        val limit = minOf(k, stack.size) - 1
        if (limit >= 0) {
            increments[limit] += `val`                   // one write covers the bottom k
        }
    }
}
```

```java
public class CustomStack {
    private final int[] stack;
    private final int[] increments;
    private int top = -1;

    /** @param maxSize capacity */
    public CustomStack(int maxSize) {
        stack = new int[maxSize];
        increments = new int[maxSize];
    }

    /** @param x element to push (ignored when full) */
    public void push(int x) {
        if (top + 1 < stack.length) stack[++top] = x;
    }

    /** @return the popped value (with any pending increments), or -1 when empty */
    public int pop() {
        if (top == -1) return -1;
        int value = stack[top] + increments[top];
        if (top > 0) increments[top - 1] += increments[top];   // carry to the element below
        increments[top] = 0;                                   // reset
        top--;
        return value;
    }

    /** @param k apply to the bottom k elements  @param val amount to add */
    public void increment(int k, int val) {
        int limit = Math.min(k, top + 1) - 1;
        if (limit >= 0) increments[limit] += val;              // one write covers the bottom k
    }
}
```

```cpp
#include <vector>

class CustomStack {
    std::vector<int> stack;
    std::vector<int> increments;
    int top = -1;

public:
    /** @param maxSize capacity */
    CustomStack(int maxSize) : stack(maxSize), increments(maxSize) {}

    /** @param x element to push (ignored when full) */
    void push(int x) {
        if (top + 1 < (int)stack.size()) stack[++top] = x;
    }

    /** @return the popped value (with any pending increments), or -1 when empty */
    int pop() {
        if (top == -1) return -1;
        int value = stack[top] + increments[top];
        if (top > 0) increments[top - 1] += increments[top];   // carry to the element below
        increments[top] = 0;                                   // reset
        top--;
        return value;
    }

    /** @param k apply to the bottom k elements  @param val amount to add */
    void increment(int k, int val) {
        int limit = std::min(k, top + 1) - 1;
        if (limit >= 0) increments[limit] += val;              // one write covers the bottom k
    }
};
```

```python
class CustomStack:
    """@param max_size: capacity"""

    def __init__(self, max_size: int):
        self.stack = []
        self.inc = [0] * max_size
        self.max_size = max_size

    def push(self, x: int) -> None:
        """@param x: element to push (ignored when full)"""
        if len(self.stack) < self.max_size:
            self.stack.append(x)

    def pop(self) -> int:
        """@return: the popped value (with any pending increments), or -1 when empty"""
        if not self.stack:
            return -1
        i = len(self.stack) - 1
        value = self.stack.pop() + self.inc[i]
        if i > 0:
            self.inc[i - 1] += self.inc[i]      # carry the increment to the element below
        self.inc[i] = 0                         # reset after applying
        return value

    def increment(self, k: int, val: int) -> None:
        """@param k: apply to the bottom k elements  @param val: amount to add"""
        limit = min(k, len(self.stack)) - 1
        if limit >= 0:
            self.inc[limit] += val              # one write covers the bottom k
```

```rust
struct CustomStack {
    stack: Vec<i32>,
    inc: Vec<i32>,
    max_size: usize,
}

impl CustomStack {
    /// @param max_size capacity
    fn new(max_size: i32) -> Self {
        CustomStack { stack: Vec::new(), inc: vec![0; max_size as usize], max_size: max_size as usize }
    }

    /// @param x element to push (ignored when full)
    fn push(&mut self, x: i32) {
        if self.stack.len() < self.max_size {
            self.stack.push(x);
        }
    }

    /// @return the popped value (with any pending increments), or -1 when empty
    fn pop(&mut self) -> i32 {
        let Some(x) = self.stack.pop() else { return -1; };
        let i = self.stack.len();                    // index AFTER pop = position of x
        let value = x + self.inc[i];
        if i > 0 {
            self.inc[i - 1] += self.inc[i];          // carry the increment to the element below
        }
        self.inc[i] = 0;                             // reset after applying
        value
    }

    /// @param k apply to the bottom k elements  @param val amount to add
    fn increment(&mut self, k: i32, val: i32) {
        let limit = (k as usize).min(self.stack.len()).saturating_sub(1);
        self.inc[limit] += val;                      // one write covers the bottom k
    }
}
```

## Dry run

**Input:** the example sequence: `CustomStack(3)`.

```
push(1): stack=[1].  push(2): stack=[1,2].  pop(): i=1, value=2+inc[1]=2.  inc=[0,0,0].  -> 2
push(2): [1,2].  push(3): [1,2,3].  push(4): full -> ignored.
increment(5,100): limit = min(5,3)-1 = 2.  inc[2] += 100 -> inc=[0,0,100]
increment(2,100): limit = min(2,3)-1 = 1.  inc[1] += 100 -> inc=[0,100,100]
pop(): i=2, value=3+100=103.  carry: inc[1] += 100 -> inc=[0,200,0].  -> 103 ✓
pop(): i=1, value=2+200=202.  carry: inc[0] += 200 -> inc=[200,0,0].  -> 202 ✓
pop(): i=0, value=1+200=201.  -> 201 ✓
pop(): empty -> -1 ✓
```

The two deferred updates (`100` across the bottom 5 elements, clamped to all 3, and `100` across the bottom 2) accumulate at `inc[2] = 100` and `inc[1] = 100`. As pops proceed from top to bottom, the carry chain resolves them in exact LIFO order: the top element receives its own `100`, the middle element receives `100 + 100 = 200` via the carry from index 2, and the bottom element receives the carried `200` from index 1. Each `increment` performs one array write, and each `pop` performs one read, one carry addition, and one reset.

## Complexity

**Time.** Every operation executes a constant number of array accesses and arithmetic steps:

$$
T(n) = O(1) \text{ per operation}
$$

**Space.** Both the stack storage and the parallel lazy-increment array scale linearly with capacity:

$$
S(n) = O(\text{maxSize})
$$

## Variants & follow-ups

- **Range-update and difference-array techniques:** This design applies the same boundary-recording principle as difference arrays in static range-sum updates, deferring per-element resolution until read time.
- **LFU and LRU caches** ([18.1](lru-cache.md), [18.2](lfu-cache.md)): related data-structure designs that achieve worst-case $O(1)$ operations through auxiliary bookkeeping arrays and pointers.
- **Interview follow-up (why one write covers all bottom `k` elements):** Because stack removals strictly obey LIFO order, no element at index $j < \text{limit}$ can be popped before the element at `limit` is popped. Recording the increment at `increments[limit]` and propagating it downward one slot per `pop()` guarantees that every element in $[0 \dots \text{limit}]$ receives the exact sum of all increments covering it, keeping `increment`, `push`, and `pop` in worst-case $O(1)$ time.
