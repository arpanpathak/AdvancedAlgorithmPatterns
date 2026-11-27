# 4.2 Linked List Cycle

> **Source:** [`src/main/kotlin/linkedlist/LinkedListCycle.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/LinkedListCycle.kt)
> **Pattern:** Floyd's tortoise and hare · **Core page**

## The Problem

Given the head of a singly linked list, determine whether the list contains a cycle (a node reachable from itself by following `next` pointers). Return `true` if a cycle exists and `false` otherwise, using $O(1)$ auxiliary space.

- **Constraints:** $0 \le n \le 10^4$.

## Examples

**Example 1:**
- **Input:** `head = [3, 2, 0, -4]` where tail `-4` links back to index `1` (node `2`):
```
3 -> 2 -> 0 -> -4 -+
     ^_____________|
```
- **Output:** `true`
- **Explanation:** Following `next` pointers from `head` traces `3 -> 2 -> 0 -> -4 -> 2 -> ...`. Because node `2` can be reached again from itself via the 3-node loop `2 -> 0 -> -4 -> 2`, the list contains a cycle and returns `true`.

**Example 2:**
- **Input:** `head = [1, 2]` with `2.next = null`
- **Output:** `false`
- **Explanation:** Traversing from `1` visits `2` and terminates at `null`. No node is reachable from itself, so the list is acyclic and returns `false`.

<figure>
<img src="../figures/ch04_linked_list_cycle.svg" alt="Linked List Cycle diagram"/>
</figure>

## Intuition: Relative Speed Guarantees Collision

Consider the cyclic list `3 -> 2 -> 0 -> -4 -> (back to 2)`, which has a 1-edge stem leading into a 3-node loop (`2 -> 0 -> -4 -> 2`). Picture two runners starting at `3`: `slow` advances $1$ edge per tick, while `fast` advances $2$ edges per tick. After tick 1, `slow` enters the loop at `2` while `fast` is already inside the loop at `0`, leaving a forward gap of $2$ edges from `fast` to `slow` (`0 -> -4 -> 2`). On tick 2, `fast` moves $2$ steps (`0 -> -4 -> 2`) while `slow` moves $1$ step (`2 -> 0`), shrinking that gap from $2$ to $1$. On tick 3, the gap shrinks from $1$ to $0$ and both runners collide at `-4`.

A hash-set baseline records every visited node reference and detects a cycle upon the first duplicate address, running in $O(n)$ time (where $n$ is the number of nodes) but allocating $O(n)$ auxiliary memory. When the memory budget is strictly $O(1)$ and node values or pointers may not be mutated with sentinel markers, Floyd's tortoise-and-hare algorithm detects repetition purely from this 1-step vs. 2-step pointer motion:

- **Acyclic list:** Because `fast` moves strictly faster than `slow` and never revisits a node, `fast` reaches `null` (or a node with `fast.next == null`) in at most $\lceil n / 2 \rceil$ iterations, confirming no cycle exists.
- **Cyclic list:** Let $L$ be the number of nodes in the cycle. Once `slow` enters the cycle, `fast` is already inside the same cycle at some forward distance $d \in [0, L - 1]$ behind `slow` (measured in edges along the cycle from `fast` to `slow`). On each subsequent iteration, `fast` advances $2$ edges while `slow` advances $1$ edge, so the forward distance updates by $d' = (d - (2 - 1)) \bmod L = (d - 1) \bmod L$. Physically, `fast` closes the gap by exactly $1$ node per iteration without ever leaping past `slow`, so both pointers are guaranteed to land on the exact same node within at most $L$ iterations.

<div class="callout keyidea">
<span class="label">Key idea</span>

Inside any cycle of length $L$, a speed differential of $1$ step per iteration shrinks the modular distance from `fast` to `slow` by exactly $1$ per step. Because the distance decrements by unit steps rather than jumping by $2$ or more, `fast` cannot leap past `slow` and must collide with it in at most $L$ iterations.

</div>

<div class="callout warn">
<span class="label">Loop Guard and Initialization Order</span>

Check `fast != null && fast.next != null` before dereferencing `fast.next.next` so empty lists, single-node lists, and even-length acyclic lists terminate cleanly without null-pointer dereferences. Furthermore, advance both pointers before testing `slow == fast`, because both pointers are initialized to `head`.

</div>

### State Progression

Tracing `3 -> 2 -> 0 -> -4 -> (back to 2)` (stem length $a = 1$, cycle length $L = 3$) shows the forward gap closing to zero:

| Step | `slow` | `fast` | Forward Gap from `fast` to `slow` (in cycle) | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| Init | `3` | `3` | Not yet inside cycle | Start loop |
| 1 | `2` | `0` | `fast` at `0`, `slow` at `2` (gap $2$) | Continue |
| 2 | `0` | `2` | `fast` at `2`, `slow` at `0` (gap $1$) | Continue |
| 3 | `-4` | `-4` | `fast == slow` (gap $0$) | Return `true` |

After 3 iterations, `slow` and `fast` coincide at node `-4`, confirming the cycle in $O(1)$ space.

## Approach 1: Hash Set

Record each visited node reference in a hash set; if a reference repeats, a cycle exists. This runs in $O(n)$ time and $O(n)$ space, violating the $O(1)$-space constraint.

## Approach 2: Floyd's Tortoise and Hare (Optimal)

```kotlin
/**
 * @param head the head of the linked list
 * @return     true iff the list contains a cycle
 */
fun hasCycle(head: ListNode?): Boolean {
    var slow = head
    var fast = head

    while (fast != null && fast.next != null) {
        slow = slow?.next        // tortoise: 1 step
        fast = fast.next?.next   // hare: 2 steps

        if (slow == fast) return true    // the hare lapped the tortoise
    }
    return false                 // the hare fell off the list -> no cycle
}
```

```java
public class LinkedListCycle {
    /**
     * @param head the head of the linked list
     * @return     true iff the list contains a cycle
     */
    public boolean hasCycle(ListNode head) {
        ListNode slow = head, fast = head;

        while (fast != null && fast.next != null) {
            slow = slow.next;
            fast = fast.next.next;
            if (slow == fast) return true;
        }

        return false;
    }
}
```

```cpp
struct ListNode {
    int val;
    ListNode* next;
    ListNode(int x) : val(x), next(nullptr) {}
};

class LinkedListCycle {
public:
    /**
     * @param head the head of the linked list
     * @return     true iff the list contains a cycle
     */
    bool hasCycle(ListNode* head) {
        ListNode* slow = head;
        ListNode* fast = head;

        while (fast && fast->next) {
            slow = slow->next;
            fast = fast->next->next;
            if (slow == fast) return true;
        }

        return false;
    }
};
```

```python
def has_cycle(head: ListNode | None) -> bool:
    """
    @param head: the head of the linked list
    @return:     True iff the list contains a cycle
    """
    slow = fast = head

    while fast and fast.next:
        slow = slow.next          # tortoise: 1 step
        fast = fast.next.next     # hare: 2 steps
        if slow is fast:
            return True           # pointers met inside the cycle

    return False
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    next: Option<NodeIndex>,
}

struct ListArena {
    nodes: Vec<Node>,
}

impl ListArena {
    fn has_cycle(&self, head: Option<NodeIndex>) -> bool {
        let mut slow = head;
        let mut fast = head;

        while let Some(f) = fast {
            let Some(f_next) = self.nodes[f].next else {
                return false;
            };
            slow = slow.and_then(|s| self.nodes[s].next);
            fast = self.nodes[f_next].next;

            if slow == fast {
                return true;
            }
        }

        false
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param head the head of the linked list
    /// @return     true iff the list contains a cycle
    pub fn has_cycle(head: Option<Rc<RefCell<ListNode>>>) -> bool {
        let mut slow = head.clone();
        let mut fast = head;

        while let Some(f_node) = fast {
            let Some(f_next) = f_node.borrow().next.clone() else {
                return false;
            };
            slow = slow.and_then(|s| s.borrow().next.clone());
            fast = f_next.borrow().next.clone();

            if let (Some(s), Some(f)) = (&slow, &fast) {
                if Rc::ptr_eq(s, f) {
                    return true;
                }
            }
        }

        false
    }
}
```

## Dry Run

**Input:** `3 -> 2 -> 0 -> -4 -> (back to 2)` (cycle of length $3$).

```
step 0: slow = 3,  fast = 3
step 1: slow = 2,  fast = 0
step 2: slow = 0,  fast = 2
step 3: slow = -4, fast = -4  -> slow == fast -> true
```

**Input:** `1 -> 2 -> null` (acyclic).

```
step 0: slow = 1, fast = 1
step 1: slow = 2, fast = null -> loop guard fails -> false
```

**Boundary cases:** An empty list or a single acyclic node skips the loop and returns `false`. A single node pointing to itself satisfies `slow == fast` on the first iteration and returns `true`.

## Complexity

**Time.** Let $n_0$ be the length of the acyclic prefix and $L$ the length of the cycle. The slow pointer enters the cycle in $n_0$ steps, and the fast pointer closes the gap within at most $L$ additional steps:

$$
T(n) = O(n_0 + L) = O(n)
$$

**Space.** Constant storage for two pointers:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Linked List Cycle II ([4.5](linked-list-cycle-ii.md)):** Extends detection with a second linear pass to return the exact cycle entry node.
- **Middle Of The Linked List ([4.8](middle-of-the-linked-list.md)):** Uses the same 1-step / 2-step pointer speeds to locate the midpoint of an acyclic list.
- **Happy Number:** Applies Floyd's cycle detection to an iterative arithmetic sequence rather than linked-list pointers.
- **Choice of step ratio:** Any integer fast-step size $k > 1$ detects a cycle, though step sizes $k \ge 3$ can skip past `slow` on a given lap and complicate the entry-point congruence in [4.5](linked-list-cycle-ii.md). A step size of $2$ ensures the gap decreases by exactly $1$ per step.
