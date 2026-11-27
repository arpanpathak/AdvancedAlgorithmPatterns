# 4.18 Delete Middle Node Of A Linked List

> **Source:** [`src/main/kotlin/linkedlist/DeleteMiddleNodeOfLinkedList.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/DeleteMiddleNodeOfLinkedList.kt)
> **Pattern:** Fast and slow pointers with predecessor tracking · **Core page**

## The Problem

Given the head of a singly linked list of length $n$, delete the middle node at 0-based index $\lfloor n / 2 \rfloor$ and return the head of the modified list. When $n$ is even, $\lfloor n / 2 \rfloor$ selects the second of the two central nodes.

- **Constraints:** $n \ge 1$ (if $n = 1$, deleting the middle node returns `null`).

## Examples

**Example 1:**
- **Input:** `head = [1, 3, 4, 7, 1, 2, 6]`
- **Output:** `[1, 3, 4, 1, 2, 6]`
- **Explanation:** The list contains $n = 7$ nodes at 0-based indices `0` through `6`. The middle index is $\lfloor 7 / 2 \rfloor = 3$, which holds value `7`. Redirecting the `next` pointer of its predecessor `4` (index `2`) to its successor `1` (index `4`) unlinks `7` and yields `[1, 3, 4, 1, 2, 6]`.

**Example 2:**
- **Input:** `head = [1, 2, 3, 4]`
- **Output:** `[1, 2, 4]`
- **Explanation:** The list has even length $n = 4$, so the two central nodes sit at indices `1` (value `2`) and `2` (value `3`). The rule $\lfloor 4 / 2 \rfloor = 2$ selects the second central node (`3`). Unlinking `3` connects `2` directly to `4`, yielding `[1, 2, 4]`.

<figure>
<img src="../figures/ch04_delete_middle_node_of_linked_list.svg" alt="Delete Middle Node Of A Linked List diagram"/>
</figure>

## Intuition: Fast/Slow Traversal with Predecessor Tracking

Consider deleting the middle node of `head = [1, 2, 3, 4]` ($n = 4$, 0-based middle index $\lfloor 4 / 2 \rfloor = 2$, value `3`). Advancing `fast` by $2$ hops per tick and `slow` by $1$ hop per tick lands `slow` directly on `3` when `fast` reaches `null` (`1 -> 3 -> null`), as in [4.8](middle-of-the-linked-list.md). Because removing `3` from a singly linked list requires mutating its predecessor's `next` link (`2.next = 4`), shadowing `slow` with a trailing pointer `prev` kept one node behind leaves `prev` on `2` at the exact instant `slow` stops on `3`, enabling `prev.next = slow.next` in $O(1)$ time.

A two-pass baseline first traverses the entire list to count its length $n$, then walks $\lfloor n / 2 \rfloor - 1$ steps from `head` to reach the predecessor of the middle node and unlink it. While asymptotically $O(n)$ in time and $O(1)$ in space, it traverses the first half twice. Shadowing `slow` with `prev` removes the second pass:

```kotlin
var slow = head
var fast = head
var prev: ListNode? = null

while (fast?.next != null) {
    prev = slow
    slow = slow?.next
    fast = fast.next?.next
}

prev?.next = slow?.next      // unlink the middle
return head
```

**Loop invariant:** Let $k \ge 1$ denote the number of completed loop iterations. After $k$ iterations, `fast` sits at 0-based index $2k$, `slow` sits at index $k$, and `prev` sits at index $k - 1$ with `prev.next == slow`. Physically, when `fast == null || fast.next == null` terminates the loop, `slow` has landed on index $\lfloor n / 2 \rfloor$ (the second middle for even $n$) and `prev` rests immediately behind it at index $\lfloor n / 2 \rfloor - 1$, ready for `prev.next = slow.next` to bypass the middle node.

<div class="callout keyidea">
<span class="label">Key idea</span>

Shadowing `slow` with a trailing `prev` pointer preserves the invariant `prev.next == slow` throughout the fast-and-slow scan. When `fast` exits the list, `prev` rests directly before index $\lfloor n / 2 \rfloor$, deleting the middle node in one pass and $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Single-Node List Boundary (`n == 1`)</span>

When the list contains only one node (`head.next == null`), the `while` loop executes zero iterations and `prev` remains `null`. Guarding `if (prev == null) return null` (or `if (head == null || head.next == null) return null` upfront) returns an empty list rather than dereferencing `prev` or returning the undeleted head.

</div>

### State Progression

Tracing `head = [1, 2, 3, 4]` ($n = 4$, target middle index $\lfloor 4 / 2 \rfloor = 2$, value `3`):

| Iteration | `prev` (idx) | `slow` (idx) | `fast` (idx) | Loop Guard `fast != null && fast.next != null` |
| :--- | :--- | :--- | :--- | :--- |
| Init | `null` | `1` (0) | `1` (0) | `true` (`fast.next = 2`) |
| 1 | `1` (0) | `2` (1) | `3` (2) | `true` (`fast.next = 4`) |
| 2 | `2` (1) | `3` (2) | `null` (4) | `false` -> exit, `2.next = 4`, return `[1, 2, 4]` |

## Approach 1: Two-Pass Count and Delete

Count the total number of nodes $n$ in a first pass, then advance to index $\lfloor n / 2 \rfloor - 1$ in a second pass and unlink its successor. This requires $O(n)$ time and $O(1)$ space across two traversals.

## Approach 2: Single-Pass Fast and Slow Pointers (Optimal)

```kotlin
class DeleteMiddleNodeOfLinkedList {
    /**
     * @param head list head
     * @return     list without the middle node
     */
    fun deleteMiddle(head: ListNode?): ListNode? {
        var slow = head
        var fast = head
        var prev: ListNode? = null

        while (fast?.next != null) {
            prev = slow
            slow = slow?.next
            fast = fast.next?.next
        }

        if (prev == null) return null       // single node: middle is the head

        prev.next = slow?.next
        return head
    }
}
```

```java
public class DeleteMiddleNodeOfALinkedList {
    /**
     * @param head list head
     * @return     list without the middle node
     */
    public ListNode deleteMiddle(ListNode head) {
        if (head == null || head.next == null) return null;

        ListNode slow = head, fast = head, prev = null;

        while (fast != null && fast.next != null) {
            prev = slow;
            slow = slow.next;
            fast = fast.next.next;
        }

        prev.next = slow.next;
        return head;
    }
}
```

```cpp
class DeleteMiddleNodeOfALinkedList {
public:
    /**
     * @param head list head
     * @return     list without the middle node
     */
    ListNode* deleteMiddle(ListNode* head) {
        if (!head || !head->next) return nullptr;

        ListNode* slow = head;
        ListNode* fast = head;
        ListNode* prev = nullptr;

        while (fast && fast->next) {
            prev = slow;
            slow = slow->next;
            fast = fast->next->next;
        }

        prev->next = slow->next;
        return head;
    }
};
```

```python
def delete_middle(head: Optional["ListNode"]) -> Optional["ListNode"]:
    """
    @param head: list head
    @return:     list without the middle node
    """
    if not head or not head.next:
        return None

    slow = fast = head
    prev = None

    while fast and fast.next:
        prev = slow
        slow = slow.next
        fast = fast.next.next

    prev.next = slow.next
    return head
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
    fn delete_middle(&mut self, head: Option<NodeIndex>) -> Option<NodeIndex> {
        let head_idx = head?;
        if self.nodes[head_idx].next.is_none() {
            return None;
        }

        let mut prev: Option<NodeIndex> = None;
        let mut slow = Some(head_idx);
        let mut fast = Some(head_idx);

        while let Some(f) = fast {
            let Some(f_next) = self.nodes[f].next else { break };
            prev = slow;
            slow = slow.and_then(|s| self.nodes[s].next);
            fast = self.nodes[f_next].next;
        }

        if let (Some(p), Some(s)) = (prev, slow) {
            self.nodes[p].next = self.nodes[s].next;
        }
        Some(head_idx)
    }
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @return     list without the middle node
    pub fn delete_middle(mut head: Option<Box<ListNode>>) -> Option<Box<ListNode>> {
        if head.as_ref().and_then(|n| n.next.as_ref()).is_none() {
            return None;
        }

        let mut len = 0;
        let mut cur = head.as_deref();

        while let Some(node) = cur {
            len += 1;
            cur = node.next.as_deref();
        }

        let mut prev = head.as_deref_mut()?;

        for _ in 0..(len / 2 - 1) {
            prev = prev.next.as_deref_mut()?;
        }
        let next = prev.next.as_mut().and_then(|mid| mid.next.take());
        prev.next = next;
        head
    }
}
```

## Dry Run

**Input:** `head = [1,3,4,7,1,2,6]` ($n = 7$, indices $0$ through $6$; target middle index is $\lfloor 7 / 2 \rfloor = 3$, value $7$).

```
Start:  prev = null, slow = 1 (idx 0), fast = 1 (idx 0)
Step 1: prev = 1,    slow = 3 (idx 1), fast = 4 (idx 2)
Step 2: prev = 3,    slow = 4 (idx 2), fast = 1 (idx 4)
Step 3: prev = 4,    slow = 7 (idx 3), fast = 6 (idx 6)
fast.next is null -> loop terminates.

Unlink: prev(4).next = slow(7).next = 1
Output: [1,3,4,1,2,6]
```

## Complexity

**Time.** One traversal of the list:

$$
T(n) = O(n)
$$

**Space.** Constant pointer storage:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Middle Of The Linked List ([4.8](middle-of-the-linked-list.md)):** Uses the same fast-and-slow traversal to return the middle node without modifying the list.
- **Predecessor unlinking vs. value copying:** Copying `slow.next.val` into `slow` fails when the target node is the tail (for example, $n = 2$), whereas predecessor unlinking handles all list lengths uniformly and preserves node identity.
