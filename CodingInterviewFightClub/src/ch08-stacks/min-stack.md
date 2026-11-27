# 8.2 Min Stack

> **Source:** [`src/main/kotlin/stack/MinStack.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/MinStack.kt)
> **Pattern:** Dual-stack design · **Core page**

## The Problem

Design a stack data structure `MinStack` that supports four operations in **$O(1)$** worst-case time each:
- `push(val)`: push integer `val` onto the top of the stack.
- `pop()`: remove the element on the top of the stack.
- `top()`: return the element on the top of the stack without removing it.
- `getMin()`: return the minimum element currently stored in the stack.

- Constraints: at most $3 \times 10^4$ total operations; $-2^{31} \le \text{val} \le 2^{31} - 1$; `pop`, `top`, and `getMin` are always called on a non-empty stack.

## Examples

```
Input:  operations = ["MinStack","push","push","push","getMin","pop","top","getMin"]
        arguments  = [[], [-2], [0], [-3], [], [], [], []]
Output: [null, null, null, null, -3, null, 0, -2]
Explanation:
  push(-2), push(0), push(-3) -> stack is [-2, 0, -3], minimum is -3.
  getMin() returns -3.
  pop() removes -3 -> stack is [-2, 0], minimum reverts to -2.
  top() returns 0; getMin() returns -2.

Input:  operations = ["MinStack","push","push","push","getMin","pop","getMin","pop","getMin"]
        arguments  = [[], [5], [3], [3], [], [], [], [], []]
Output: [null, null, null, null, 3, null, 3, null, 5]
Explanation:
  push(5), push(3), push(3) -> stack is [5, 3, 3], minimum is 3.
  First pop() removes one copy of 3, so getMin() still returns 3.
  Second pop() removes the remaining 3, so getMin() reverts to 5.
```

<figure>
<img src="../figures/ch08_min_stack.svg" alt="Min Stack diagram"/>
</figure>

## Intuition: The Running Minimum Is a History That Requires Its Own Stack

Consider pushing `-2`, then `0`, then `-3` onto a stack. After all three pushes, the minimum is `-3`, but the moment `pop()` removes `-3`, the stack contains `[-2, 0]` and the minimum must snap back to `-2` without scanning the remaining elements. Storing only a single scalar minimum fails on that pop because the prior minimum (`-2`) was overwritten when `-3` arrived. Scanning the primary stack on demand costs $O(n)$ per query ($O(n^2)$ across $n$ operations), and a min-heap requires $O(\log n)$ per push and pop while struggling to remove arbitrary LIFO tops without lazy deletion.

Because elements leave strictly in LIFO order, the minimum of any stack prefix `stack[0..k]` (from the bottom element at index `0` up to depth `k`) depends solely on the elements at or below depth `k`. Recording the **running minimum as a synchronized second stack** preserves that prefix-minimum history: whenever a value is pushed, `minStack` records the new minimum across the active prefix; whenever the current minimum is popped from `stack`, popping `minStack` restores the previous prefix minimum in $O(1)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

At every point in time, `minStack` stores the monotonic non-increasing history of prefix minimums of the primary stack, guaranteeing `getMin()` in $O(1)$ worst-case time without rescanning after `pop()`.

</div>

<div class="callout warn">
<span class="label">Warning</span>

In the conditional-push variant, `minStack` must push whenever `val <= minStack.top` rather than `val < minStack.top`. If duplicate minimums are pushed (for example, `push(0)`, `push(0)`) and strict `<` were used, the second `0` would not be recorded; popping the first `0` would then pop the sole `0` from `minStack`, discarding a minimum that still resides in the primary stack.

</div>

Two equivalent bookkeeping strategies implement this invariant:

1. **Unconditional push:** Push `min(val, minStack.top)` onto `minStack` on every `push`, and pop `minStack` on every `pop`. Both stacks maintain identical heights, though repeated non-minimal pushes duplicate the same minimum value.
2. **Conditional push** (the repository implementation): Push `val` onto `minStack` only when `minStack` is empty or `val <= minStack.top`; on `pop`, pop `minStack` only when the popped element equals `minStack.top`. This reduces auxiliary memory usage while preserving $O(1)$ time for all operations.

Tracing `push(-2)`, `push(0)`, `push(-3)`, `getMin()`, `pop()`, `top()`, `getMin()` under the conditional-push strategy:

| Step | Operation | Primary `stack` | Auxiliary `minStack` | Returned Value |
|---|---|---|---|---|
| 1 | `push(-2)` | `[-2]` | `[-2]` | `None` |
| 2 | `push(0)` | `[-2, 0]` | `[-2]` | `None` |
| 3 | `push(-3)` | `[-2, 0, -3]` | `[-2, -3]` | `None` |
| 4 | `getMin()` | `[-2, 0, -3]` | `[-2, -3]` | `-3` |
| 5 | `pop()` | `[-2, 0]` | `[-2]` (popped `-3`) | `None` |
| 6 | `top()` | `[-2, 0]` | `[-2]` | `0` |
| 7 | `getMin()` | `[-2, 0]` | `[-2]` | `-2` |

<figure>
<img src="../figures/ch08_min_stack_trace.svg" alt="Min Stack Dual-Stack State Evolution"/>
</figure>

## Approach 1: Linear Scan on Demand ($O(n)$ per Query)

Scanning the primary stack during each `getMin()` call takes $O(n)$ time per query and $O(n^2)$ time across a sequence of operations, violating the $O(1)$ specification.

## Approach 2: Parallel Minimum Stack (Optimal)

```kotlin
class MinStack() {
    private val stack = ArrayDeque<Int>()
    private val minStack = ArrayDeque<Int>()       // history of running minimums

    /**
     * @param `val` value to push
     */
    fun push(`val`: Int) {
        stack.add(`val`)
        if (minStack.isEmpty() || `val` <= minStack.last()) {   // new minimum (or duplicate)
            minStack.add(`val`)
        }
    }

    fun pop() {
        if (stack.isNotEmpty()) {
            val poppedValue = stack.removeLast()
            if (poppedValue == minStack.last()) {   // did the minimum itself leave?
                minStack.removeLast()
            }
        }
    }

    fun top(): Int {
        return stack.last()
    }

    fun getMin(): Int {
        return minStack.last()
    }
}
```

```java
import java.util.*;

public class MinStack {
    private Deque<Integer> stack = new ArrayDeque<>();
    private Deque<Integer> minStack = new ArrayDeque<>();

    /** @param val value to push */
    public void push(int val) {
        stack.push(val);
        if (minStack.isEmpty() || val <= minStack.peek()) {
            minStack.push(val);                    // new minimum (or duplicate)
        }
    }

    public void pop() {
        if (!stack.isEmpty() && stack.peek().equals(minStack.peek())) {
            minStack.pop();                        // the minimum itself left
        }
        stack.pop();
    }

    public int top() {
        return stack.peek();
    }

    public int getMin() {
        return minStack.peek();
    }
}
```

```cpp
#include <stack>

class MinStack {
    std::stack<int> st;
    std::stack<int> minSt;                         // history of running minimums

public:
    /** @param val value to push */
    void push(int val) {
        st.push(val);
        if (minSt.empty() || val <= minSt.top()) {
            minSt.push(val);                       // new minimum (or duplicate)
        }
    }

    void pop() {
        if (!st.empty() && st.top() == minSt.top()) {
            minSt.pop();                           // the minimum itself left
        }
        st.pop();
    }

    int top() { return st.top(); }
    int getMin() { return minSt.top(); }
};
```

```python
class MinStack:
    """@param val: value to push"""

    def __init__(self):
        self.stack = []
        self.min_stack = []                      # history of running minimums

    def push(self, val: int) -> None:
        self.stack.append(val)
        if not self.min_stack or val <= self.min_stack[-1]:
            self.min_stack.append(val)           # new minimum (or duplicate)

    def pop(self) -> None:
        if self.stack.pop() == self.min_stack[-1]:
            self.min_stack.pop()                 # the minimum itself left

    def top(self) -> int:
        return self.stack[-1]

    def get_min(self) -> int:
        return self.min_stack[-1]
```

```rust
struct MinStack {
    stack: Vec<i32>,
    min_stack: Vec<i32>, // history of running minimums
}

impl MinStack {
    fn new() -> Self {
        Self {
            stack: Vec::new(),
            min_stack: Vec::new(),
        }
    }

    /// @param val value to push
    fn push(&mut self, val: i32) {
        self.stack.push(val);
        if self.min_stack.last().map_or(true, |&m| val <= m) {
            self.min_stack.push(val);
        }
    }

    fn pop(&mut self) {
        if let (Some(v), Some(&m)) = (self.stack.pop(), self.min_stack.last()) {
            if v == m {
                self.min_stack.pop();
            }
        }
    }

    fn top(&self) -> i32 {
        self.stack.last().map_or(0, |&v| v)
    }

    fn get_min(&self) -> i32 {
        self.min_stack.last().map_or(0, |&v| v)
    }
}
```

## Dry Run

**Input:** the example sequence.

```
push(-2): stack=[-2],        minStack empty -> push.  minStack=[-2]
push(0):  stack=[-2,0],      0 <= -2? no.             minStack=[-2]
push(-3): stack=[-2,0,-3],   -3 <= -2 -> push.        minStack=[-2,-3]
getMin() -> minStack.top = -3 ✓
pop():    pops -3; -3 == minStack.top(-3) -> pop minStack.  stack=[-2,0], minStack=[-2]
top()    -> 0 ✓
getMin() -> -2 ✓
```

Duplicate minimum case (illustrating the necessity of `<=`):

```
push(1): stack=[1],        minStack=[1]
push(1): stack=[1,1],      1 <= 1 -> push.            minStack=[1,1]
pop():   pops 1; 1 == minStack.top(1) -> pop.         stack=[1], minStack=[1]
getMin() -> 1 ✓   (with `<` instead of `<=`, the second 1 would never have been recorded,
                   and this pop would have emptied minStack — getMin would crash)
```

## Complexity

**Time.** Every operation executes in $O(1)$ time (amortized for dynamic array resizing):

$$
T_{\text{push/pop/top/getMin}}(n) = O(1)
$$

**Space.** The two stacks store up to $2n$ elements in the worst case (a non-increasing sequence of pushes):

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **MinStackShort** ([`src/main/kotlin/stack/MinStackShort.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/MinStackShort.kt)): encodes `2 * val - min` on a single stack to avoid maintaining a second stack, using 64-bit arithmetic to prevent integer overflow.
- **Design A Stack With Increment Operations** ([`src/main/kotlin/stack/DesignAStackWithIncrementOperations.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/DesignAStackWithIncrementOperations.kt)): attaches a lazy `inc[]` sidecar array to support $O(1)$ range increments.
- **Max Stack / monotonic variants:** applies the same dual-stack structure with `>=` instead of `<=`.
- **Interview follow-up:** *Can `MinStack` be implemented with a single stack?* Yes: when a new minimum arrives, pushing the encoded value `2 * val - currentMin` (computed in 64-bit signed arithmetic to avoid 32-bit overflow) allows `pop` to decode the previous minimum via `2 * currentMin - encoded`. The dual-stack design remains the standard primary solution due to its clarity and absence of overflow hazards.
