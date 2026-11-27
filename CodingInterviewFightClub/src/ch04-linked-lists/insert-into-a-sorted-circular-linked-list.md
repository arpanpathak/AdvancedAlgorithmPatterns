# 4.13 Insert Into A Sorted Circular Linked List

> **Source:** [`src/main/kotlin/linkedlist/InsertIntoASortedCircularLinkedList.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/InsertIntoASortedCircularLinkedList.kt)
> **Pattern:** Circular boundary insertion · **Core page**

## The Problem

Given a reference to an arbitrary node in a circular singly linked list sorted in non-decreasing order (or `null` if the list is empty), insert a new node with value `insertVal` while preserving the circular sorted invariant, and return the original node reference (or the newly created single-node cycle if the list was empty).

- **Constraints:** $0 \le n \le 5 \times 10^4$; node values are sorted in non-decreasing order.

## Examples

**Example 1:**
- **Input:** `head = [3, 4, 1]`, `insertVal = 2`
- **Output:** `[3, 4, 1, 2]`
- **Explanation:** The circular list has directed edges `3 -> 4 -> 1 -> 3`, containing ascending edges `(3, 4)` and `(1, 3)` plus one wrap-around drop `(4, 1)`. Because `1 <= 2 <= 3`, inserting `2` between `1` and `3` preserves non-decreasing circular order (`3 -> 4 -> 1 -> 2 -> 3`). Returning the original `head` reference (node `3`) produces `[3, 4, 1, 2]`.

**Example 2:**
- **Input:** `head = []`, `insertVal = 1`
- **Output:** `[1]`
- **Explanation:** The input list is empty (`head == null`), so a single node with value `1` is created and wired to point to itself (`1 -> 1`), forming a valid 1-node circular list.

**Example 3:**
- **Input:** `head = [1, 1, 1]`, `insertVal = 0`
- **Output:** `[1, 0, 1, 1]`
- **Explanation:** Every node on the ring holds the identical value `1`, so no edge strictly increases or drops. After completing one full lap, `0` is spliced immediately after `head`, yielding `1 -> 0 -> 1 -> 1 -> 1` (circularly equivalent to the sorted order `[0, 1, 1, 1]`).

<figure>
<img src="../figures/ch04_insert_into_a_sorted_circular_linked_list.svg" alt="Insert Into A Sorted Circular Linked List diagram"/>
</figure>

## Intuition: Three Insertion Regimes

Consider the sorted circular ring `3 -> 4 -> 1 -> 3`. Walking around the loop visits two ascending edges, `(3, 4)` and `(1, 3)`, and exactly one descending drop, `(4, 1)`, where the ring wraps from its maximum `4` back to its minimum `1`. Inserting `2` belongs on the ascending edge `(1, 3)` because `1 <= 2 <= 3`; inserting a new extreme such as `5` (above `4`) or `0` (below `1`) belongs across the unique wrap-around drop `(4, 1)`; and on a uniform ring such as `1 -> 1 -> 1`, no edge strictly increases or drops, so inserting immediately after `head` preserves sorted order.

Unlike a linear sorted linked list, a circular sorted list has no `null` terminator and the given entry point `head` may reference any node on the ring rather than the minimum element. A baseline that first searches for the minimum node and then performs a second pass to locate the insertion slot works in $O(n)$ time (where $n$ is the ring size), but it requires two traversals and still needs dedicated handling when all values are equal.

Inspecting each directed edge `(current, current.next)` during a single lap around the ring partitions every valid insertion into three mutually exhaustive regimes:

1. **Interior sorted interval:** `current.val <= insertVal && insertVal <= current.next.val`. Physically, `insertVal` lies monotonically between these two adjacent nodes, so splicing `newNode` between `current` and `current.next` preserves sorted order.
2. **Wrap-around boundary (cliff edge):** `current.val > current.next.val`. In any non-uniform sorted circular list, the drop from the global maximum to the global minimum occurs at exactly one edge. Any value satisfying `insertVal >= current.val` (new global maximum) or `insertVal <= current.next.val` (new global minimum) belongs across this unique edge, where splicing `newNode` updates the ring's extremum without breaking monotonicity.
3. **Uniform-value ring:** If a complete lap returns `current` to `head` without triggering Regime 1 or Regime 2, every node on the ring holds the same value (including single-node rings). Splicing `newNode` immediately after `head` preserves the circular sorted invariant.

```kotlin
var current: Node? = head
do {
    when {
        current?.`val`!! <= insertVal && insertVal <= current?.next?.`val`!! -> {
            newNode.next = current?.next
            current?.next = newNode
            return head
        }
        current?.`val`!! > current?.next?.`val`!! -> {   // the wrap
            if (insertVal >= current?.`val`!! || insertVal <= current?.next?.`val`!!) {
                newNode.next = current?.next
                current?.next = newNode
                return head
            }
        }
    }
    current = current?.next
} while (current != head)

// full lap with no gap: all values equal -> insert anywhere
newNode.next = head?.next
head?.next = newNode
return head
```

**Why a `do-while` loop is required:** Because `current` starts at `head`, a `while (current != head)` loop would terminate immediately before inspecting any edge. A `do-while` loop visits every edge in the cycle exactly once and terminates cleanly even on a 1-node self-loop.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every non-uniform sorted circular list contains exactly one descending wrap-around edge where `current.val > current.next.val`. Testing the monotone interior condition alongside the wrap-around extremum condition in a single `do-while` lap handles all cases, with a post-loop fallback for all-equal rings.

</div>

<div class="callout warn">
<span class="label">Empty Ring and Single-Node Self-Loop</span>

When `head == null`, the newly allocated node must point to itself (`newNode.next = newNode`) before returning; returning a node with `next = null` violates the circular list invariant. When all nodes share the same value (including $n = 1$), neither interior nor cliff-edge conditions fire unless `insertVal == head.val`, so the post-loop insertion after `head` is mandatory.

</div>

### State Progression

Tracing `head = [3, 4, 1]` (circular edges `3 -> 4 -> 1 -> 3`) with `insertVal = 2`:

| Step | Edge `(current, current.next)` | Regime Check | Action |
| :--- | :--- | :--- | :--- |
| 1 | `(3, 4)` | `3 <= 2 <= 4` false; `3 > 4` false | Advance `current` to `4` |
| 2 | `(4, 1)` | `4 > 1` (cliff), `2 >= 4 || 2 <= 1` false | Advance `current` to `1` |
| 3 | `(1, 3)` | `1 <= 2 <= 3` true (Regime 1) | Splice `2` between `1` and `3`, return `head` (`3`) |

The updated ring is `3 -> 4 -> 1 -> 2 -> 3`.

## Approach 1: Single-Pass Three-Case Scan (Optimal)

```kotlin
class InsertIntoASortedCircularLinkedList {
    class Node(var `val`: Int) {
        var next: Node? = null
    }

    /**
     * @param head      any node of the sorted circular list (or null)
     * @param insertVal value to insert
     * @return          a node of the updated list
     */
    fun insert(head: Node?, insertVal: Int): Node? {
        val newNode = Node(insertVal)
        if (head == null) return newNode.apply { next = newNode }

        var current: Node? = head
        do {
            when {
                current?.`val`!! <= insertVal && insertVal <= current?.next?.`val`!! -> {
                    newNode.next = current?.next
                    current?.next = newNode
                    return head
                }
                current?.`val`!! > current?.next?.`val`!! -> {
                    if (insertVal >= current?.`val`!! || insertVal <= current?.next?.`val`!!) {
                        newNode.next = current?.next
                        current?.next = newNode
                        return head
                    }
                }
            }
            current = current?.next
        } while (current != head)

        newNode.next = head?.next        // all-equal: any insertion point
        head?.next = newNode
        return head
    }
}
```

```java
public class InsertIntoASortedCircularLinkedList {
    static class Node {
        int val;
        Node next;
        Node(int v) { val = v; }
    }

    /**
     * @param head      any node of the sorted circular list (or null)
     * @param insertVal value to insert
     * @return          a node of the updated list
     */
    public Node insert(Node head, int insertVal) {
        Node newNode = new Node(insertVal);
        if (head == null) { newNode.next = newNode; return newNode; }

        Node cur = head;
        do {
            if (cur.val <= insertVal && insertVal <= cur.next.val) {
                newNode.next = cur.next;
                cur.next = newNode;
                return head;
            }
            if (cur.val > cur.next.val) {                    // the wrap
                if (insertVal >= cur.val || insertVal <= cur.next.val) {
                    newNode.next = cur.next;
                    cur.next = newNode;
                    return head;
                }
            }
            cur = cur.next;
        } while (cur != head);

        newNode.next = head.next;                            // all-equal
        head.next = newNode;
        return head;
    }
}
```

```cpp
class InsertIntoASortedCircularLinkedList {
    struct Node {
        int val;
        Node* next;
        Node(int v) : val(v), next(nullptr) {}
    };

public:
    /**
     * @param head      any node of the sorted circular list (or null)
     * @param insertVal value to insert
     * @return          a node of the updated list
     */
    Node* insert(Node* head, int insertVal) {
        Node* newNode = new Node(insertVal);
        if (!head) { newNode->next = newNode; return newNode; }

        Node* cur = head;
        do {
            if (cur->val <= insertVal && insertVal <= cur->next->val) {
                newNode->next = cur->next;
                cur->next = newNode;
                return head;
            }
            if (cur->val > cur->next->val) {                 // the wrap
                if (insertVal >= cur->val || insertVal <= cur->next->val) {
                    newNode->next = cur->next;
                    cur->next = newNode;
                    return head;
                }
            }
            cur = cur->next;
        } while (cur != head);

        newNode->next = head->next;                          // all-equal
        head->next = newNode;
        return head;
    }
};
```

```python
def insert(head: "Optional[Node]", insert_val: int) -> "Optional[Node]":
    """
    @param head:       any node of the sorted circular list (or null)
    @param insert_val: value to insert
    @return:           a node of the updated list
    """
    new_node = Node(insert_val)
    if not head:
        new_node.next = new_node
        return new_node

    cur = head

    while True:
        if cur.val <= insert_val <= cur.next.val:
            new_node.next = cur.next
            cur.next = new_node
            return head

        if cur.val > cur.next.val:            # the wrap
            if insert_val >= cur.val or insert_val <= cur.next.val:
                new_node.next = cur.next
                cur.next = new_node
                return head

        cur = cur.next
        if cur is head:
            break

    new_node.next = head.next                 # all-equal
    head.next = new_node
    return head
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    next: Option<NodeIndex>,
}

struct CircularListArena {
    nodes: Vec<Node>,
}

impl CircularListArena {
    fn alloc(&mut self, val: i32) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node { val, next: None });
        idx
    }

    fn insert_after(&mut self, prev: NodeIndex, new_idx: NodeIndex) {
        self.nodes[new_idx].next = self.nodes[prev].next;
        self.nodes[prev].next = Some(new_idx);
    }

    fn insert(&mut self, head: Option<NodeIndex>, insert_val: i32) -> NodeIndex {
        let new_idx = self.alloc(insert_val);
        let Some(head_idx) = head else {
            self.nodes[new_idx].next = Some(new_idx);
            return new_idx;
        };

        let mut cur = head_idx;
        loop {
            let Some(next) = self.nodes[cur].next else { break };
            let cur_val = self.nodes[cur].val;
            let next_val = self.nodes[next].val;

            let in_interval = cur_val <= insert_val && insert_val <= next_val;
            let at_wrap = cur_val > next_val && (insert_val >= cur_val || insert_val <= next_val);

            if in_interval || at_wrap {
                self.insert_after(cur, new_idx);
                return head_idx;
            }

            cur = next;
            if cur == head_idx {
                break;
            }
        }

        self.insert_after(head_idx, new_idx);
        head_idx
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param head       any node of the sorted circular list (or null)
    /// @param insert_val value to insert
    /// @return           a node of the updated list
    pub fn insert(
        head: Option<Rc<RefCell<Node>>>,
        insert_val: i32,
    ) -> Option<Rc<RefCell<Node>>> {
        let new_node = Rc::new(RefCell::new(Node::new(insert_val)));
        let Some(head) = head else {
            new_node.borrow_mut().next = Some(Rc::clone(&new_node));
            return Some(new_node);
        };

        let mut cur = Rc::clone(&head);
        loop {
            let next = Rc::clone(cur.borrow().next.as_ref().unwrap());
            let cur_val = cur.borrow().val;
            let next_val = next.borrow().val;

            let in_interval = cur_val <= insert_val && insert_val <= next_val;
            let at_wrap = cur_val > next_val && (insert_val >= cur_val || insert_val <= next_val);

            if in_interval || at_wrap {
                new_node.borrow_mut().next = Some(next);
                cur.borrow_mut().next = Some(new_node);
                return Some(head);
            }

            cur = next;
            if Rc::ptr_eq(&cur, &head) {
                break;
            }
        }

        new_node.borrow_mut().next = head.borrow().next.clone();
        head.borrow_mut().next = Some(new_node);
        Some(head)
    }
}
```

## Dry Run

**Input:** `head = [3,4,1]` (circular), `insertVal = 2`.

```
cur = 3, next = 4: 3 <= 2 <= 4 is false; 3 > 4 is false -> advance to 4
cur = 4, next = 1: 4 <= 2 <= 1 is false; 4 > 1 (wrap) and (2 >= 4 || 2 <= 1) is false -> advance to 1
cur = 1, next = 3: 1 <= 2 <= 3 is true -> insert 2 between 1 and 3
Output: [3,4,1,2]

Additional boundary cases on [3,4,1]:
  insertVal = 5 -> at cur = 4, next = 1: wrap (4 > 1) and 5 >= 4 -> insert after 4: [3,4,5,1]
  insertVal = 0 -> at cur = 4, next = 1: wrap (4 > 1) and 0 <= 1 -> insert after 4: [3,4,0,1]
```

The wrap condition handles both new maximums and new minimums at the single descending edge; the interval condition handles all intermediate values. When all nodes share the same value, neither condition fires and the fallback inserts after `head`.

## Complexity

**Time.** At most one complete traversal of the cycle:

$$
T(n) = O(n)
$$

**Space.** Constant auxiliary space (one newly allocated node):

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Insert Into A Sorted Singly Linked List:** The non-circular counterpart, which omits the wrap-around check and terminates at `null`.
- **Uniqueness of the wrap boundary:** In any sorted circular list containing at least two distinct values, `cur.val > cur.next.val` holds at exactly one edge. Checking it at every step guarantees that extreme values are inserted at the unique descending transition.
