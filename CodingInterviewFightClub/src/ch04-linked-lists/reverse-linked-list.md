# 4.1 Reverse Linked List

> **Source:** [`src/main/kotlin/linkedlist/ReverseLinkedList.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/ReverseLinkedList.kt) · [`ReverseLinkedListIterative.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/ReverseLinkedListIterative.kt)
> **Pattern:** Pointer reversal (iterative and recursive) · **Core page**

## The Problem

Given the head of a singly linked list of length $n$, reverse the direction of all `next` pointers in place so that the original tail becomes the new head and the original head points to `null`, then return the new head. An empty list (`null`) or single-node list is returned unchanged.

- **Constraints:** $0 \le n \le 5000$; each node stores an integer `val` and a `next` reference.

## Examples

**Example 1:**
- **Input:** `head = [1, 2, 3, 4, 5]` (`1 -> 2 -> 3 -> 4 -> 5 -> null`)
- **Output:** `[5, 4, 3, 2, 1]` (`5 -> 4 -> 3 -> 2 -> 1 -> null`)
- **Explanation:** Redirecting every `next` link backward rewires `5 -> 4 -> 3 -> 2 -> 1 -> null`. The original tail `5` becomes the new head, and the original head `1` becomes the new tail pointing to `null`.

**Example 2:**
- **Input:** `head = []` (`null`)
- **Output:** `[]` (`null`)
- **Explanation:** An empty list contains zero nodes and no links to rewire, so the function returns `null` immediately.

<figure>
<img src="../figures/ch04_reverse_linked_list.svg" alt="Reverse Linked List diagram"/>
</figure>

## Intuition: Iterative and Recursive Pointer Rewiring

Consider reversing `1 -> 2 -> 3 -> 4 -> 5 -> null` in place. Imagine standing at node `2` after node `1` has already been flipped to `1 -> null`: redirecting `2.next` backward to `1` immediately severs the sole forward link to `3 -> 4 -> 5`. Saving `next = 3` in a temporary pointer before flipping `2.next = 1` preserves access to the remaining chain while moving the boundary one node rightward.

A baseline approach that copies all node values into an auxiliary stack or array and writes them back in reverse order requires $O(n)$ extra memory and fails whenever callers require true pointer identity reversal rather than value swapping. Reversing a singly linked list in place instead redirects every `next` pointer directly using either an iterative three-pointer sweep or a recursive post-order rewiring.

**Iterative formulation and partition invariant.** Let $n$ be the number of nodes in the list. After $k$ iterations ($0 \le k \le n$), the algorithm partitions the nodes into two disjoint sublists: `prev` points to the head of the already-reversed prefix of length $k$ (initialized to `null`), and `cur` points to the head of the remaining unreversed suffix of length $n - k$ (initialized to `head`). Capturing `next = cur.next` before assigning `cur.next = prev` transfers `cur` from the front of the suffix to the front of the reversed prefix in $O(1)$ time:

```
prev <- cur -> next
      cur.next = prev    (flip)
      prev = cur, cur = next   (step)
```

When `cur` reaches `null` ($k = n$), the unreversed suffix is empty and `prev` references the original tail, which is the new head.

<figure>
<img src="../figures/ch04_reverse_linked_list_trace.svg" alt="Reverse Linked List three-pointer state progression diagram"/>
</figure>

**Recursive formulation.** By induction on list length, `reverseList(head.next)` returns `reversedHead`, the new head of the reversed suffix spanning from `head.next` to the original tail. For example, on `1 -> 2 -> 3 -> null`, once `reverseList(2)` returns `3 -> 2 -> null`, node `2` (`1.next`) has become the tail of that reversed suffix. Assigning `head.next.next = head` (`2.next = 1`) appends `head` to the end of the reversed suffix, and setting `head.next = null` (`1.next = null`) terminates the list so `1` and `2` do not form a two-node cycle. Both formulations execute the exact same pointer assignments; the recursive version stores pending nodes on the call stack ($O(n)$ space) instead of using an explicit `prev` variable ($O(1)$ space).

<div class="callout keyidea">
<span class="label">Key idea</span>

In-place reversal maintains a strict two-zone invariant: `prev` heads the reversed prefix and `cur` heads the remaining unreversed suffix. Saving `next = cur.next` before assigning `cur.next = prev` moves the boundary one node rightward in $O(1)$ time without losing access to the suffix.

</div>

<div class="callout warn">
<span class="label">Cycle and Null-Boundary Trap</span>

In the recursive formulation, omitting `head.next = null` leaves the original head and second node pointing to each other, creating a 2-node cycle at the tail of the reversed list. In both formulations, empty lists (`head == null`) and single-node lists (`head.next == null`) must return `head` immediately without dereferencing `head.next`.

</div>

### State Progression

Tracing the iterative algorithm on `1 -> 2 -> 3 -> null` illustrates the exact transfer of nodes from the suffix to the reversed prefix:

| Iteration | `prev` (before) | `cur` (before) | Saved `next` | Reversed Prefix (`prev` after) | Unreversed Suffix (`cur` after) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Init | `null` | `1` | `-` | `null` | `1 -> 2 -> 3 -> null` |
| 1 | `null` | `1` | `2` | `1 -> null` | `2 -> 3 -> null` |
| 2 | `1` | `2` | `3` | `2 -> 1 -> null` | `3 -> null` |
| 3 | `2` | `3` | `null` | `3 -> 2 -> 1 -> null` | `null` (terminate) |

Upon termination, `prev` holds node `3`, giving the reversed chain `3 -> 2 -> 1 -> null`.

## Approach 1: Iterative Reversal (Optimal, $O(1)$ Space)

```kotlin
/**
 * @param head the head of the singly linked list
 * @return     the head of the reversed list
 */
fun reverseList(head: ListNode?): ListNode? {
    var prev: ListNode? = null
    var cur = head

    while (cur != null) {
        val next = cur.next      // save the rest before we break the link
        cur.next = prev          // flip the pointer backward
        prev = cur               // advance prev
        cur = next               // advance cur
    }
    return prev                  // prev = old tail = new head
}
```

## Approach 2: Recursive Reversal and Multi-Language Implementations

```kotlin
/**
 * @param head the head of the singly linked list
 * @return     the head of the reversed list
 */
fun reverseList(head: ListNode?): ListNode? {
    if (head?.next == null) return head          // base: 0 or 1 node

    val reversedHead = reverseList(head.next)    // reverse everything after head

    head.next?.next = head                       // head's successor points back at head
    head.next = null                             // head becomes the new tail

    return reversedHead
}
```

```java
public class ReverseLinkedList {
    /**
     * @param head the head of the singly linked list
     * @return     the head of the reversed list
     */
    public ListNode reverseList(ListNode head) {
        ListNode prev = null, cur = head;

        while (cur != null) {
            ListNode next = cur.next;   // save the rest
            cur.next = prev;            // flip backward
            prev = cur;
            cur = next;
        }

        return prev;
    }
}
```

```cpp
struct ListNode {
    int val;
    ListNode* next;
    ListNode(int x) : val(x), next(nullptr) {}
};

class ReverseLinkedList {
public:
    /**
     * @param head the head of the singly linked list
     * @return     the head of the reversed list
     */
    ListNode* reverseList(ListNode* head) {
        ListNode* prev = nullptr;
        ListNode* cur = head;

        while (cur) {
            ListNode* next = cur->next;   // save the rest
            cur->next = prev;             // flip backward
            prev = cur;
            cur = next;
        }

        return prev;
    }
};
```

```python
def reverse_list(head: ListNode | None) -> ListNode | None:
    """
    @param head: the head of the singly linked list
    @return:     the head of the reversed list
    """
    prev, cur = None, head

    while cur:
        nxt = cur.next        # save the rest before breaking the link
        cur.next = prev       # flip backward
        prev, cur = cur, nxt

    return prev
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
    fn reverse_list(&mut self, head: Option<NodeIndex>) -> Option<NodeIndex> {
        let mut prev = None;
        let mut cur = head;

        while let Some(i) = cur {
            let next = self.nodes[i].next;
            self.nodes[i].next = prev;
            prev = Some(i);
            cur = next;
        }

        prev
    }
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param head the head of the singly linked list
    /// @return     the head of the reversed list
    pub fn reverse_list(head: Option<Box<ListNode>>) -> Option<Box<ListNode>> {
        let mut prev = None;
        let mut cur = head;

        while let Some(mut node) = cur {
            let next = node.next.take();
            node.next = prev;
            prev = Some(node);
            cur = next;
        }

        prev
    }
}
```

> **Ownership note in Rust:** With `Box<ListNode>`, Rust enforces unique ownership of each node. Calling `node.next.take()` moves the successor out of the `Option` and leaves `None` in its place, directly expressing the requirement to preserve the remaining suffix before reassigning `node.next = prev`.

## Dry Run

**Input:** `1 -> 2 -> 3 -> null`

```
Iterative:
cur=1  next=2     1.next=null  prev=1  cur=2
cur=2  next=3     2.next=1     prev=2  cur=3
cur=3  next=null  3.next=2     prev=3  cur=null
return prev = 3 -> 2 -> 1 -> null
```

```
Recursive (call stack):
reverseList(1) -> reverseList(2) -> reverseList(3) -> base (3.next == null) returns 3
  back in reverseList(2): head=2, reversedHead=3
    2.next.next = 2  (3.next = 2)
    2.next = null
    return 3
  back in reverseList(1): head=1, reversedHead=3
    1.next.next = 1  (2.next = 1)
    1.next = null
    return 3
Result: 3 -> 2 -> 1 -> null
```

The recursive trace illustrates how the call stack unwinds from the tail back to the original head, attaching each node to the end of the already-reversed suffix and clearing its outgoing link.

## Complexity

**Time.** Both iterative and recursive implementations visit each node once:

$$
T(n) = O(n)
$$

**Space.** The iterative version uses $O(1)$ auxiliary space; the recursive version uses $O(n)$ stack space for the $n$ active call frames.

## Variants and Follow-Ups

- **Reverse Nodes in $k$-Groups ([4.12](reverse-nodes-in-k-groups.md)):** Applies the iterative reversal loop repeatedly to bounded segments of length $k$ and stitches the resulting group boundaries together.
- **Palindrome Linked List ([4.5](palindrome-linked-list.md)):** Locates the midpoint using fast and slow pointers, reverses the second half in place using this algorithm, and compares both halves element by element.
- **Swap Nodes in Pairs ([4.11](swap-nodes-in-pairs.md)):** Performs local two-node pointer reversals across adjacent pairs.
- **Iterative versus recursive trade-off:** The iterative implementation is preferred in production and interviews because it guarantees $O(1)$ auxiliary memory and avoids stack overflow on long lists. The recursive formulation serves as a clean inductive baseline.
- **Preserving the successor pointer:** Saving `cur.next` prior to executing `cur.next = prev` is essential because overwriting the single outgoing reference severs access to the unreversed suffix.
