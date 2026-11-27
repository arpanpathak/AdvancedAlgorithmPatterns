# 18.16 Design Circular Queue

> **Source**: [`src/main/kotlin/queueu/dequeue/DesignACircularQueue.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/queueu/dequeue/DesignACircularQueue.kt)
> **Pattern**: ring buffer with modular arithmetic · **Core page**

## The Problem

Design a fixed-capacity FIFO (First-In, First-Out) circular queue (ring buffer) initialized with `MyCircularQueue(k)` that reuses vacated storage slots in constant time without relying on a built-in queue type. The data structure must support six $O(1)$ operations:

- `enQueue(value)`: inserts `value` at the rear of the queue; returns `true` on success or `false` if the queue is full.
- `deQueue()`: removes the element at the front of the queue; returns `true` on success or `false` if the queue is empty.
- `Front()`: returns the front element, or `-1` if the queue is empty.
- `Rear()`: returns the rear element, or `-1` if the queue is empty.
- `isEmpty()` / `isFull()`: return `true` if the queue holds `0` or `k` elements respectively, and `false` otherwise.

- Constraints: $1 \le k \le 1000$; $0 \le \text{value} \le 1000$; at most $3000$ total calls.

## Examples

### Example 1

- **Input:**
  ```
  ["MyCircularQueue", "enQueue", "enQueue", "enQueue", "enQueue", "Rear", "isFull", "deQueue", "enQueue", "Rear"]
  [[3], [1], [2], [3], [4], [], [], [], [4], []]
  ```
- **Output:** `[null, true, true, true, false, 3, true, true, true, 4]`
- **Explanation:**
  1. `enQueue(1)`, `enQueue(2)`, `enQueue(3)` fill all `3` slots -> `[1, 2, 3]` (each returns `true`).
  2. `enQueue(4)` fails and returns `false` because the queue is full.
  3. `Rear()` returns `3` (the last inserted element), and `isFull()` returns `true`.
  4. `deQueue()` removes the front element `1` (returns `true`), freeing slot `0`.
  5. `enQueue(4)` wraps around into slot `0` (returns `true`); the logical queue is now `[2, 3, 4]`, so `Rear()` returns `4`.

### Example 2 (Empty Boundary and Capacity 1)

- **Input:**
  ```
  ["MyCircularQueue", "isEmpty", "Front", "Rear", "deQueue", "enQueue", "Front", "Rear", "deQueue", "isEmpty"]
  [[1], [], [], [], [], [7], [], [], [], []]
  ```
- **Output:** `[null, true, -1, -1, false, true, 7, 7, true, true]`
- **Explanation:** On a newly constructed capacity-1 queue, `isEmpty()` is `true`, both `Front()` and `Rear()` return `-1`, and `deQueue()` returns `false`. After `enQueue(7)` succeeds (`true`), `7` is simultaneously the front and rear element (`Front() == 7`, `Rear() == 7`). Calling `deQueue()` removes `7` (`true`), returning the queue to empty (`isEmpty() == true`).

<figure>
<img src="../figures/ch18_design_circular_queue.svg" alt="Design Circular Queue diagram"/>
</figure>

## Intuition: Fixed Array with Modular Wraparound and Size Counter

Trace a circular queue of capacity $k = 3$ backed by `queue[0..2]` with `front = 0`, `rear = 0`, and `size = 0`. Enqueuing `1`, `2`, and `3` fills slots `0`, `1`, and `2`, advancing `rear` from `0 -> 1 -> 2 -> 0` by wrapping around modulo `3`. Calling `deQueue()` vacates slot `0` by moving `front` to `1` (`size = 2`), so the next `enQueue(4)` writes directly into the reclaimed `queue[0]` and advances `rear` to `1` without shifting `2` or `3`.

A linear array queue fails this $O(1)$ contract in one of two ways: either `deQueue()` shifts all remaining elements left in $O(k)$ time, or advancing `front` without wraparound wastes vacated prefix slots until the buffer hits the physical end of the array even when nearly empty.

<div class="callout keyidea">
<span class="label">Key idea</span>

Fold a fixed-length array of length `capacity` ($k$) into a logical ring using modular arithmetic: `enQueue` writes to `queue[rear]` and advances the write cursor via `rear = (rear + 1) % capacity`, while `deQueue` advances the read cursor via `front = (front + 1) % capacity` so both pointers wrap cleanly from `capacity - 1` back to `0`. Tracking an explicit `size` counter resolves the `front == rear` ambiguity between empty (`size == 0`) and full (`size == capacity`) without wasting a sentinel slot.

</div>

The state progression below traces wraparound on `MyCircularQueue(3)`:

| Operation | `queue` Slots | `front` | `rear` (next write) | `size` | Return |
|---|---|---|---|---|---|
| `enQueue(1)` | `[1, _, _]` | `0` | `1` | `1` | `true` |
| `enQueue(2)` | `[1, 2, _]` | `0` | `2` | `2` | `true` |
| `enQueue(3)` | `[1, 2, 3]` | `0` | `0` (wrapped) | `3` | `true` |
| `enQueue(4)` | `[1, 2, 3]` | `0` | `0` | `3` | `false` (full) |
| `deQueue()` | `[_, 2, 3]` | `1` | `0` | `2` | `true` |
| `enQueue(4)` | `[4, 2, 3]` | `1` | `1` (wrapped) | `3` | `true` (`Rear() = 4`) |

<div class="callout warn">
<span class="label">Boundary trap</span>

Because `rear` points one slot *past* the last written element, reading `Rear()` when `rear == 0` requires positive modular wraparound: `(rear - 1 + capacity) % capacity`. Writing `(rear - 1) % capacity` in Java, Kotlin, or C++ yields `-1` and triggers an out-of-bounds array access.

</div>

```kotlin
class MyCircularQueue(k: Int) {
    private val queue = IntArray(k)
    private var front = 0
    private var rear = 0
    private var size = 0
    private val capacity = k

    fun enQueue(value: Int): Boolean {
        if (isFull()) return false
        queue[rear] = value
        rear = (rear + 1) % capacity     // wrap
        size++
        return true
    }

    fun deQueue(): Boolean {
        if (isEmpty()) return false
        front = (front + 1) % capacity   // wrap
        size--
        return true
    }

    fun Front(): Int = queue[front]
    fun Rear(): Int = queue[(rear - 1 + capacity) % capacity]
    fun isEmpty() = size == 0
    fun isFull() = size == capacity
}
```

**Disambiguating empty and full states with `size`.** In a ring buffer where `rear` points to the next write position, the condition `front == rear` holds both when the queue is completely empty and when it is completely full. Maintaining an explicit `size` counter cleanly resolves this ambiguity without sacrificing an array slot as a sentinel, applying the same bounded-state discipline used in the ring-buffer hit counter of Section [7.9](../ch07-heaps/design-hit-counter.md).

## Approach 1: Contiguous Array with Linear Shifting ($O(n)$ Dequeue)

Storing elements in a flat array and shifting all remaining entries one position to the left on every `deQueue()` preserves FIFO order, but each removal incurs $O(k)$ time due to linear data movement.

## Approach 2: Ring Buffer with Modular Indexing (Optimal)

```kotlin
class MyCircularQueue(k: Int) {
    private val queue = IntArray(k)
    private var front = 0
    private var rear = 0
    private var size = 0
    private val capacity = k

    /**
     * @param value value to enqueue
     * @return      false if full
     */
    fun enQueue(value: Int): Boolean {
        if (isFull()) return false
        queue[rear] = value
        rear = (rear + 1) % capacity
        size++
        return true
    }

    /**
     * @return false if empty
     */
    fun deQueue(): Boolean {
        if (isEmpty()) return false
        front = (front + 1) % capacity
        size--
        return true
    }

    fun Front(): Int = queue[front]
    fun Rear(): Int = queue[(rear - 1 + capacity) % capacity]
    fun isEmpty(): Boolean = size == 0
    fun isFull(): Boolean = size == capacity
}
```

```java
public class MyCircularQueue {
    private final int[] queue;
    private int front = 0, rear = 0, size = 0;

    public MyCircularQueue(int k) {
        queue = new int[k];
    }

    /**
     * @param value value to enqueue
     * @return      false if full
     */
    public boolean enQueue(int value) {
        if (isFull()) return false;
        queue[rear] = value;
        rear = (rear + 1) % queue.length;
        size++;
        return true;
    }

    /**
     * @return false if empty
     */
    public boolean deQueue() {
        if (isEmpty()) return false;
        front = (front + 1) % queue.length;
        size--;
        return true;
    }

    public int Front() { return queue[front]; }

    public int Rear() { return queue[(rear - 1 + queue.length) % queue.length]; }

    public boolean isEmpty() { return size == 0; }

    public boolean isFull() { return size == queue.length; }
}
```

```cpp
#include <vector>

class MyCircularQueue {
    std::vector<int> queue;
    int front = 0, rear = 0, size = 0;

public:
    MyCircularQueue(int k) : queue(k) {}

    /**
     * @param value value to enqueue
     * @return      false if full
     */
    bool enQueue(int value) {
        if (isFull()) return false;
        queue[rear] = value;
        rear = (rear + 1) % queue.size();
        size++;
        return true;
    }

    /**
     * @return false if empty
     */
    bool deQueue() {
        if (isEmpty()) return false;
        front = (front + 1) % queue.size();
        size--;
        return true;
    }

    int Front() { return queue[front]; }

    int Rear() { return queue[(rear - 1 + queue.size()) % queue.size()]; }

    bool isEmpty() { return size == 0; }

    bool isFull() { return size == (int)queue.size(); }
};
```

```python
class MyCircularQueue:
    def __init__(self, k: int):
        self.queue = [0] * k
        self.front = self.rear = self.size = 0

    def en_queue(self, value: int) -> bool:
        if self.is_full():
            return False
        self.queue[self.rear] = value
        self.rear = (self.rear + 1) % len(self.queue)
        self.size += 1
        return True

    def de_queue(self) -> bool:
        if self.is_empty():
            return False
        self.front = (self.front + 1) % len(self.queue)
        self.size -= 1
        return True

    def front(self) -> int:
        return self.queue[self.front]

    def rear(self) -> int:
        return self.queue[(self.rear - 1) % len(self.queue)]

    def is_empty(self) -> bool:
        return self.size == 0

    def is_full(self) -> bool:
        return self.size == len(self.queue)
```

```rust
struct MyCircularQueue {
    queue: Vec<i32>,
    front: usize,
    rear: usize,
    size: usize,
}

impl MyCircularQueue {
    fn new(k: i32) -> Self {
        Self { queue: vec![0; k as usize], front: 0, rear: 0, size: 0 }
    }

    /// @param value value to enqueue
    /// @return      false if full
    fn en_queue(&mut self, value: i32) -> bool {
        if self.is_full() { return false; }
        self.queue[self.rear] = value;
        self.rear = (self.rear + 1) % self.queue.len();
        self.size += 1;
        true
    }

    /// @return false if empty
    fn de_queue(&mut self) -> bool {
        if self.is_empty() { return false; }
        self.front = (self.front + 1) % self.queue.len();
        self.size -= 1;
        true
    }

    fn front(&self) -> i32 { self.queue[self.front] }

    fn rear(&self) -> i32 { self.queue[(self.rear + self.queue.len() - 1) % self.queue.len()] }

    fn is_empty(&self) -> bool { self.size == 0 }

    fn is_full(&self) -> bool { self.size == self.queue.len() }
}
```

## Dry run

**Input:** `k = 3`, `enQueue(1); enQueue(2); enQueue(3); enQueue(4); Rear; isFull; deQueue; enQueue(4); Rear`.

```
en 1: rear 0 -> queue[0]=1, rear=1.  size 1.
en 2: queue[1]=2, rear=2.  en 3: queue[2]=3, rear=0 (wrapped!).  size 3.
en 4: isFull -> false.
Rear: queue[(0-1+3)%3] = queue[2] = 3 ✓
isFull: true ✓
deQueue: front=1.  size 2.
en 4: queue[0]=4 (the freed slot), rear=1.  size 3.
Rear: queue[(1-1+3)%3] = queue[0] = 4 ✓
```

The wraparound behavior is demonstrated directly: after inserting `3`, `rear` wraps to `0`, and after `deQueue()` vacates slot `0`, the subsequent `enQueue(4)` writes into that reclaimed slot. Modular arithmetic (`% capacity`) handles all boundary transitions, while `size` keeps the empty and full states unambiguous.

## Complexity

**Time.** Every queue operation performs a constant number of arithmetic instructions and array lookups:

$$
T = O(1)
$$

**Space.** The preallocated backing array occupies fixed memory proportional to capacity $k$:

$$
S = O(k)
$$

## Variants & follow-ups

- **Design Hit Counter** ([7.9](../ch07-heaps/design-hit-counter.md)): a fixed-window bucketed variant of the ring-buffer architecture.
- **Interview follow-up (why `size` is tracked instead of testing `front == rear`):** In a circular array, `front == rear` occurs both when zero elements are stored and when `capacity` elements fill the buffer. Tracking `size` explicitly disambiguates the two states in $O(1)$ space without wasting one array slot (the alternative sentinel-slot convention allocates $k + 1$ entries).
