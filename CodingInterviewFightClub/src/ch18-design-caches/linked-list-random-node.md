# 18.22 Linked List Random Node

> **Source**: [`src/main/kotlin/probability/LinkedListRandomNode.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/probability/LinkedListRandomNode.kt)
> **Pattern**: reservoir sampling · **Core page**

## The Problem

Given the head of a non-empty singly linked list of unknown length $n$ (node values are not necessarily distinct), implement `Solution(head)` with a `getRandom()` method that returns the value of a uniformly randomly chosen node. Every node in the list must have selection probability exactly $1 / n$, achieved in a single pass using $O(1)$ auxiliary space without modifying the list.

- Constraints: $1 \le n \le 10^4$ nodes; $-10^4 \le \text{node.val} \le 10^4$; at most $10^4$ calls to `getRandom()`.

## Examples

### Example 1

- **Input:**
  ```
  ["Solution", "getRandom", "getRandom", "getRandom"]
  [[[1, 2, 3]], [], [], []]
  ```
- **Output:** `[null, 2, 1, 3]` (one valid stochastic run; each call independently returns `1`, `2`, or `3` with probability `1/3`).
- **Explanation:** The list has `n = 3` nodes. On each `getRandom()` call, reservoir sampling selects node `1` with probability `1`, replaces it with node `2` with probability `1/2`, and replaces the current choice with node `3` with probability `1/3`. The final probabilities are $P(1) = 1 \cdot \tfrac{1}{2} \cdot \tfrac{2}{3} = \tfrac{1}{3}$, $P(2) = \tfrac{1}{2} \cdot \tfrac{2}{3} = \tfrac{1}{3}$, and $P(3) = \tfrac{1}{3}$.

### Example 2 (Duplicate Node Values)

- **Input:**
  ```
  ["Solution", "getRandom", "getRandom"]
  [[[5, 5, 8]], [], []]
  ```
- **Output:** `[null, 5, 8]` (one valid stochastic run; value `5` has probability `2/3` and value `8` has probability `1/3`).
- **Explanation:** Uniformity applies to **nodes**, not distinct values. Each of the `3` nodes is selected with probability `1/3`. Because two nodes carry `5` and one carries `8`, `getRandom()` emits `5` with probability $2/3$ and `8` with probability $1/3$.

<figure>
<img src="../figures/ch18_linked_list_random_node.svg" alt="Linked List Random Node diagram"/>
</figure>

## Intuition: Single-Pass Reservoir Sampling with Probability $1/i$

Trace the 3-node list `[1, 2, 3]` without knowing its length ahead of time. At node `1` (step $1$), keep `1` with probability $1/1 = 1$. At node `2` (step $2$), flip a fair coin and overwrite `result` with probability $1/2$, leaving `1` and `2` each with probability $1/2$. At node `3` (step $3$), overwrite `result` with probability $1/3$: node `3` wins with probability $1/3$, while nodes `1` and `2` each survive with probability $\frac{1}{2} \cdot \frac{2}{3} = \frac{1}{3}$.

For a general list of unknown length $n$, copying all linked-list nodes into an array in the constructor achieves $O(1)$ sampling but violates the $O(1)$ auxiliary space constraint and fails when the list represents an unbounded stream. Counting the length $n$ in a first pass and indexing to a random offset in a second pass uses $O(1)$ space, but requires two full traversals.

<div class="callout keyidea">
<span class="label">Key idea</span>

Single-slot **reservoir sampling** selects a uniformly random element in one pass and $O(1)$ space without knowing $n$ beforehand. Upon visiting the $i$-th node ($i = 1, 2, \dots$), replace the stored candidate `result` with probability $1 / i$ (when `Random.nextInt(i) == 0`). By induction, after step $i$ every seen node holds equal probability $1 / i$ of occupying `result`.

</div>

The probability table below verifies the telescoping invariant on a 3-node list `[1, 2, 3]`:

| Step $i$ | Visited Node | Replace Probability ($1/i$) | Keep Previous Probability ($(i-1)/i$) | Distribution Over `{1, 2, 3}` After Step $i$ |
|---|---|---|---|---|
| `1` | `1` | $1/1 = 1$ | $0$ | $P(1) = 1$ |
| `2` | `2` | $1/2$ | $1/2$ | $P(1) = 1 \cdot \frac{1}{2} = \frac{1}{2}$, $P(2) = \frac{1}{2}$ |
| `3` | `3` | $1/3$ | $2/3$ | $P(1) = \frac{1}{2}\cdot\frac{2}{3} = \frac{1}{3}$, $P(2) = \frac{1}{2}\cdot\frac{2}{3} = \frac{1}{3}$, $P(3) = \frac{1}{3}$ |

<div class="callout warn">
<span class="label">Boundary trap</span>

Increment `count` *before* calling `Random.nextInt(count)` so that `count` starts at `1` on the head node. Calling `Random.nextInt(0)` throws an illegal-argument exception, and failing to select the first node with probability $1/1$ leaves `result` at its uninitialized default `0`.

</div>

```kotlin
fun getRandom(): Int {
    var (count, result) = 0 to 0
    var ptr = head

    while (ptr != null) {
        count++

        if (Random.nextInt(count) == 0) {
            result = ptr.`val`
        }
        ptr = ptr.next
    }
    return result
}
```

**Proof of uniformity by telescoping product.** Consider any node at 1-based position $i \in \{1, \dots, n\}$ in a list of total length $n$. For node $i$ to be the final returned value, it must be selected at step $i$ (with probability $1/i$) and must survive every subsequent step $j \in \{i + 1, \dots, n\}$ without being overwritten (each with probability $1 - 1/j = (j - 1)/j$). Because the random draws at each step are independent, the probability that node $i$ is returned is:

$$
\Pr[\text{node } i \text{ selected}] = \frac{1}{i} \cdot \frac{i}{i + 1} \cdot \frac{i + 1}{i + 2} \cdots \frac{n - 1}{n} = \frac{1}{n}
$$

Every intermediate numerator and denominator cancels except the final length $n$, establishing exact uniformity without ever knowing $n$ beforehand. In the algorithm, each factor $(j - 1)/j$ corresponds to `Random.nextInt(count)` returning a non-zero outcome and leaving `result` untouched, while the initial $1/i$ corresponds to drawing `0` and overwriting `result` with the current node's value. This single-slot reservoir forms the foundation for the generalized weighted reservoir algorithm in Section [18.8](weighted-reservoir-sampling.md).

## Approach 1: Two-Pass Counting and Indexing

A two-pass algorithm first traverses the list to compute its length $n$, draws a uniform random index $k \in [0, n - 1]$, and then traverses the list a second time to return the $k$-th node. While mathematically valid, it requires two full passes over the list (or $O(n)$ memory if the values are copied into an array in the constructor).

## Approach 2: Single-Pass Reservoir Sampling (Optimal)

```kotlin
import java.util.*

class LinkedListRandomNode(private val head: ListNode?) {
    /**
     * @return a uniformly random node value
     */
    fun getRandom(): Int {
        var (count, result) = 0 to 0
        var ptr = head

        while (ptr != null) {
            count++

            if (Random.nextInt(count) == 0) {
                result = ptr.`val`
            }
            ptr = ptr.next
        }
        return result
    }
}
```

```java
import java.util.*;

public class LinkedListRandomNode {
    private final ListNode head;

    public LinkedListRandomNode(ListNode head) { this.head = head; }

    /**
     * @return a uniformly random node value
     */
    public int getRandom() {
        int count = 0, result = 0;
        ListNode ptr = head;

        while (ptr != null) {
            count++;
            if (new Random().nextInt(count) == 0) result = ptr.val;
            ptr = ptr.next;
        }

        return result;
    }
}
```

```cpp
#include <cstdlib>

class LinkedListRandomNode {
    ListNode* head;

public:
    LinkedListRandomNode(ListNode* head) : head(head) {}

    /**
     * @return a uniformly random node value
     */
    int getRandom() {
        int count = 0, result = 0;
        ListNode* ptr = head;

        while (ptr) {
            count++;
            if (rand() % count == 0) result = ptr->val;
            ptr = ptr->next;
        }

        return result;
    }
};
```

```python
import random

class LinkedListRandomNode:
    def __init__(self, head):
        self.head = head

    def get_random(self) -> int:
        count = 0
        result = 0
        ptr = self.head

        while ptr:
            count += 1
            if random.randint(0, count - 1) == 0:
                result = ptr.val
            ptr = ptr.next

        return result
```

```rust
// Idiomatic Rust (Arena / Simplified)
use rand::Rng;

type NodeIndex = usize;

struct Node {
    val: i32,
    next: Option<NodeIndex>,
}

struct LinkedListRandomNode {
    nodes: Vec<Node>,
    head: Option<NodeIndex>,
}

impl LinkedListRandomNode {
    fn new(nodes: Vec<Node>, head: Option<NodeIndex>) -> Self {
        Self { nodes, head }
    }

    fn get_random(&self) -> i32 {
        let mut rng = rand::thread_rng();
        let mut count = 0;
        let mut result = 0;
        let mut ptr = self.head;

        while let Some(idx) = ptr {
            count += 1;
            if rng.gen_range(0..count) == 0 {
                result = self.nodes[idx].val;
            }
            ptr = self.nodes[idx].next;
        }

        result
    }
}
```

```rust
// LeetCode Rust Signature
use rand::Rng;

struct Solution {
    head: Option<Box<ListNode>>,
}

impl Solution {
    fn new(head: Option<Box<ListNode>>) -> Self { Self { head } }

    /// @return a uniformly random node value
    fn get_random(&self) -> i32 {
        let mut count = 0;
        let mut result = 0;
        let mut ptr = &self.head;

        while let Some(node) = ptr {
            count += 1;
            if rand::thread_rng().gen_range(0..count) == 0 { result = node.val; }
            ptr = &node.next;
        }

        result
    }
}
```

## Dry run

**Input:** list `[1, 2, 3]`.

```
count=1: keep 1 (prob 1).  count=2: replace with 2 (prob 1/2).  count=3: replace with 3 (prob 1/3).
P(1 survives) = 1 * 1/2 * 2/3 = 1/3.  P(2) = 1/2 * 2/3 = 1/3.  P(3) = 1/3.  Uniform ✓
```

Each node ends the traversal with exact survival probability $1/3$, confirming that the telescoping product yields a uniform distribution without requiring prior knowledge of the list length.

## Complexity

**Time.** Each invocation performs one linear traversal of the list:

$$
T(n) = O(n)
$$

**Space.** Only constant scalar state (`count`, `result`, and the traversal pointer) is maintained:

$$
S(n) = O(1)
$$

## Variants & follow-ups

- **Random Pick Index** ([18.23](random-pick-index.md)): applies the same single-pass reservoir rule to sample uniformly among matching array indices.
- **Weighted Reservoir Sampling** ([18.x](../ch18-design-caches/weighted-reservoir-sampling.md)): generalizes uniform selection to non-uniform element weights.
- **Interview follow-up (why direct random indexing is unavailable):** Without precomputing the list length in a separate pass or copying all values into an $O(n)$ array, the total count $n$ is unknown in advance. Reservoir sampling removes both the counting pass and the auxiliary array, fitting the streaming-random pattern summarized in Section [18.x](../ch18-design-caches/pattern-primer.md).
