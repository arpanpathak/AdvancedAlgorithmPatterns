# 4.5 Linked List Cycle II

> **Source:** [`src/main/kotlin/linkedlist/LinkedListCycle_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/LinkedListCycle_II.kt)
> **Pattern:** Floyd's cycle detection with entry-point congruence · **Core page**

## The Problem

Given the head of a singly linked list, return the node where the cycle begins (the first node reached twice when following `next` pointers from `head`), or `null` if the list terminates at `null` without a cycle. The algorithm must use $O(1)$ auxiliary space and leave the input list unmodified.

- **Constraints:** $0 \le n \le 10^4$; node values are not guaranteed to be unique.

## Examples

**Example 1:**
- **Input:** `head = [3, 2, 0, -4]` where tail `-4` links back to index `1` (node `2`):
```
3 -> 2 -> 0 -> -4 -+
     ^_____________|
```
- **Output:** Node with value `2` (at 0-based index `1`)
- **Explanation:** Following `next` pointers from `head` traces `3 -> 2 -> 0 -> -4 -> 2 -> ...`. Node `2` is the first node visited twice, making it the entry point of the 3-node cycle `2 -> 0 -> -4 -> 2`.

**Example 2:**
- **Input:** `head = [1, 2]` with `2.next = null`
- **Output:** `null`
- **Explanation:** Following `next` pointers visits `1`, then `2`, and terminates at `null` without revisiting any node. Because no cycle exists, the function returns `null`.

<figure>
<img src="../figures/ch04_linked_list_cycle_ii.svg" alt="Linked List Cycle II diagram"/>
</figure>

## Intuition: Modular Arithmetic Recovers the Cycle Entry

Consider `3 -> 2 -> 0 -> -4 -> (back to 2)`, where `3 -> 2` is a 1-edge stem leading into a 3-node loop (`2 -> 0 -> -4 -> 2`) whose entry is node `2`. Running Floyd's Phase 1 ([4.2](linked-list-cycle.md)) advances `slow` by $1$ edge and `fast` by $2$ edges per tick until they collide at node `-4`. Notice the geometry at that collision: `-4` is $2$ steps past the entry `2`, leaving only $1$ step (`-4 -> 2`) to finish the loop, which equals the $1$-step stem (`3 -> 2`) from `head` to the entry. Launching one pointer `entry` from `3` and keeping `slow` at `-4`, then stepping both forward by $1$ edge per tick, brings both pointers to node `2` on the exact same step.

A hash-set baseline records every visited node reference and returns the first address seen twice, running in $O(n)$ time (where $n$ is the number of nodes) but violating the $O(1)$ auxiliary-space constraint. Phase 2 of Floyd's algorithm eliminates the hash set by exploiting an exact distance congruence between the stem and the Phase 1 meeting point.

Let $a$ denote the number of edges from `head` to the cycle entry, $b$ the number of edges from the cycle entry to the Phase 1 meeting point, and $L$ the number of edges in the cycle. At the moment of the Phase 1 collision:

- `slow` has traversed $a + b$ edges.
- `fast` has traversed $2(a + b)$ edges, which also equals $a + qL + b$ for some positive integer $q \ge 1$ counting how many full laps `fast` completed around the cycle.

Equating the two expressions for the distance covered by `fast`:

$$
2(a + b) = a + qL + b \quad\Longrightarrow\quad a + b = qL \quad\Longrightarrow\quad a = (q - 1)L + (L - b)
$$

Physically, this equation states that walking $a$ single-step edges from `head` takes `entry` straight to the cycle entry, while walking the same $a$ single-step edges from the meeting point carries `slow` across the remaining $L - b$ edges back to the entry plus $q - 1$ complete laps of length $L$, landing both pointers on the cycle entry simultaneously.

<figure>
<img src="../figures/ch04_linked_list_cycle_ii_proof.svg" alt="Linked List Cycle II Floyd congruence and Phase 2 convergence diagram"/>
</figure>

Restating this identity as the congruence $a \equiv L - b \pmod{L}$ confirms why the first collision in Phase 2 is always the exact entry node:

- Advancing `entry` $a$ steps from `head` reaches the cycle entry for the first time at step $a$.
- Advancing `slow` $a$ steps from the meeting point (offset $b$ past the entry) moves $L - b$ steps to reach the cycle entry and then completes $q - 1$ full laps of length $L$, arriving at the same entry node at step $a$.

Because `entry` stays strictly outside the cycle during its first $a - 1$ steps while `slow` stays inside the cycle, no earlier collision is possible, so their very first meeting is guaranteed to be the cycle entry.

<div class="callout keyidea">
<span class="label">Key idea</span>

Equating the tortoise and hare distances gives $a + b = qL$, or $a = (q - 1)L + (L - b)$. Walking one pointer from `head` and the other from the Phase 1 meeting node at equal speed forces both to arrive at the cycle entry after exactly $a$ steps, using $O(1)$ auxiliary space.

</div>

<div class="callout warn">
<span class="label">Self-Loop and Acyclic Exit Check</span>

Verify `fast == null || fast.next == null` immediately after Phase 1 before entering Phase 2; otherwise an acyclic list would fall through into an infinite or null-dereferencing Phase 2 loop. When $a = 0$ (the cycle begins at `head` itself), `slow` and `entry` already point to `head` at the start of Phase 2, so the `while (entry != slow)` loop executes zero iterations and returns `head` immediately.

</div>

### State Progression

Tracing `3 -> 2 -> 0 -> -4 -> (back to 2)` ($a = 1$, $L = 3$, entry is node `2`):

| Phase | Step | Pointer 1 | Pointer 2 | Condition |
| :--- | :--- | :--- | :--- | :--- |
| Phase 1 | Init | `slow = 3` | `fast = 3` | Start tortoise and hare |
| Phase 1 | 1 | `slow = 2` | `fast = 0` | `slow != fast` |
| Phase 1 | 2 | `slow = 0` | `fast = 2` | `slow != fast` |
| Phase 1 | 3 | `slow = -4` | `fast = -4` | Collision at `-4` ($b = 2$, $a + b = 3 = 1 \cdot L$) |
| Phase 2 | Init | `entry = 3` | `slow = -4` | Reset `entry` to `head` |
| Phase 2 | 1 | `entry = 2` | `slow = 2` | Collision at `2` -> return cycle entry `2` |

## Approach 1: Hash Set

Store every visited node reference in a hash set; the first node encountered twice is the cycle entry. This requires $O(n)$ time and $O(n)$ space, failing the $O(1)$-space requirement.

## Approach 2: Floyd's Two-Phase Algorithm (Optimal)

```kotlin
/**
 * @param head the head of the linked list
 * @return     the node where the cycle begins, or null if there is no cycle
 */
fun detectCycle(head: ListNode?): ListNode? {
    var slow = head
    var fast = head

    // Phase 1: find a meeting point inside the cycle (standard Floyd).
    while (fast != null && fast.next != null) {
        slow = slow?.next
        fast = fast.next?.next
        if (slow == fast) break
    }

    // No cycle: the hare fell off the list.
    if (fast == null || fast.next == null) return null

    // Phase 2: head-pointer and meeting-pointer walk 1 step each.
    // By the congruence a == L - b (mod L), they meet at the cycle start.
    var entry: ListNode? = head
    while (entry != slow) {
        entry = entry?.next
        slow = slow?.next
    }
    return entry
}
```

```java
public class LinkedListCycleII {
    /**
     * @param head the head of the linked list
     * @return     the node where the cycle begins, or null if there is no cycle
     */
    public ListNode detectCycle(ListNode head) {
        ListNode slow = head, fast = head;

        while (fast != null && fast.next != null) {       // phase 1: meet inside
            slow = slow.next;
            fast = fast.next.next;
            if (slow == fast) break;
        }
        if (fast == null || fast.next == null) return null;   // no cycle

        ListNode entry = head;                              // phase 2: walk to entry

        while (entry != slow) {
            entry = entry.next;
            slow = slow.next;
        }

        return entry;
    }
}
```

```cpp
struct ListNode {
    int val;
    ListNode* next;
    ListNode(int x) : val(x), next(nullptr) {}
};

class LinkedListCycleII {
public:
    /**
     * @param head the head of the linked list
     * @return     the node where the cycle begins, or null if there is no cycle
     */
    ListNode* detectCycle(ListNode* head) {
        ListNode* slow = head;
        ListNode* fast = head;

        while (fast && fast->next) {
            slow = slow->next;
            fast = fast->next->next;
            if (slow == fast) break;
        }
        if (!fast || !fast->next) return nullptr;

        ListNode* entry = head;

        while (entry != slow) {
            entry = entry->next;
            slow = slow->next;
        }

        return entry;
    }
};
```

```python
def detect_cycle(head: ListNode | None) -> ListNode | None:
    """
    @param head: the head of the linked list
    @return:     the node where the cycle begins, or None if there is no cycle
    """
    slow = fast = head

    while fast and fast.next:                 # phase 1: meet inside the cycle
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            break
    if fast is None or fast.next is None:
        return None                           # no cycle

    entry = head                              # phase 2: walk to the entry

    while entry is not slow:
        entry = entry.next
        slow = slow.next

    return entry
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
    fn detect_cycle(&self, head: Option<NodeIndex>) -> Option<NodeIndex> {
        let mut slow = head;
        let mut fast = head;

        // Phase 1: find a meeting point inside the cycle
        loop {
            let f = fast?;
            let f_next = self.nodes[f].next?;
            slow = slow.and_then(|s| self.nodes[s].next);
            fast = self.nodes[f_next].next;

            if slow == fast {
                break;
            }
        }

        // Phase 2: advance head and meeting pointers in lockstep to the entry
        let mut entry = head;

        while entry != slow {
            entry = entry.and_then(|e| self.nodes[e].next);
            slow = slow.and_then(|s| self.nodes[s].next);
        }

        entry
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param head the head of the linked list
    /// @return     the node where the cycle begins, or None if there is no cycle
    pub fn detect_cycle(
        head: Option<Rc<RefCell<ListNode>>>,
    ) -> Option<Rc<RefCell<ListNode>>> {
        let same = |a: &Option<Rc<RefCell<ListNode>>>, b: &Option<Rc<RefCell<ListNode>>>| {
            matches!((a, b), (Some(x), Some(y)) if Rc::ptr_eq(x, y))
        };

        let mut slow = head.clone();
        let mut fast = head.clone();

        loop {
            let f = fast?;
            let f_next = f.borrow().next.clone()?;
            slow = slow.and_then(|s| s.borrow().next.clone());
            fast = f_next.borrow().next.clone();

            if same(&slow, &fast) {
                break;
            }
        }

        let mut entry = head;

        while !same(&entry, &slow) {
            entry = entry.and_then(|e| e.borrow().next.clone());
            slow = slow.and_then(|s| s.borrow().next.clone());
        }

        entry
    }
}
```

## Dry Run

**Input:** `3 -> 2 -> 0 -> -4` with `-4.next = 2`. Here $a = 1$, entry is node `2`, and cycle length is $L = 3$.

```
Phase 1 (Floyd):
  step 0: slow = 3,  fast = 3
  step 1: slow = 2,  fast = 0
  step 2: slow = 0,  fast = -4
  step 3: slow = -4, fast = -4 -> meet at -4 (slow traveled 3 = a + b, so b = 2)

Phase 2 (entry walk):
  start:  entry = 3, slow = -4
  step 1: entry = 2, slow = 2  -> entry == slow -> return node 2
```

Checking the congruence: $a + b = 1 + 2 = 3 = 1 \cdot L$, and $L - b = 1 = a$. Advancing $1$ step from `head` (`3 -> 2`) and $1$ step from the meeting point (`-4 -> 2`) both reach node `2`.

## Complexity

**Time.** Phase 1 runs in $O(a + L)$ steps and Phase 2 traverses $a$ steps:

$$
T(n) = O(n)
$$

**Space.** Constant storage for pointer references:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Linked List Cycle ([4.2](linked-list-cycle.md)):** Performs Phase 1 only to determine cycle existence.
- **Find The Duplicate Number ([4.6](find-the-duplicate-number.md)):** Applies this exact two-phase algorithm to an implicit functional graph over an integer array.
- **Independence of meeting point:** The congruence $a + b = qL$ holds regardless of which node inside the cycle Phase 1 selects, so Phase 2 deterministically terminates at the cycle entry in exactly $a$ steps.
