# 4.4 Remove Nth Node From End

> **Source:** [`src/main/kotlin/linkedlist/RemoveNthNodeFromEndOfList.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/RemoveNthNodeFromEndOfList.kt)
> **Pattern:** Fast and slow pointer offset · **Core page**

## The Problem

Given the head of a singly linked list of length $L$ and a valid 1-based integer $n$, remove the $n$-th node from the end of the list in place ($n = 1$ removes the tail node; $n = L$ removes `head`) and return the updated head (or `null` if the sole node is removed).

- **Constraints:** $1 \le n \le L \le 30$.

## Examples

**Example 1:**
- **Input:** `head = [1, 2, 3, 4, 5]`, `n = 2`
- **Output:** `[1, 2, 3, 5]`
- **Explanation:** Counting 1-based from the tail, node `5` is 1st from the end and node `4` is 2nd from the end. Redirecting node `3`'s `next` link to node `5` unlinks `4` and yields `[1, 2, 3, 5]`.

**Example 2:**
- **Input:** `head = [1]`, `n = 1`
- **Output:** `[]` (`null`)
- **Explanation:** Because the list has length $L = 1$, the 1st node from the end is the head node `1` itself. Removing it leaves an empty list, so the function returns `null`.

<figure>
<img src="../figures/ch04_remove_nth_node_from_end.svg" alt="Remove Nth Node From End diagram"/>
</figure>

## Intuition: Maintaining a Fixed $n$-Node Gap

Consider removing the $n = 2$nd node from the end of `head = [1, 2, 3, 4, 5]` (node `4`). Picture placing a rigid ruler of length $2$ at a sentinel `dummy` node before `1`: advance the front tip `fast` by $2$ hops to node `2` while the back tip `slow` stays at `dummy`. Now slide the entire ruler rightward one hop at a time until `fast` touches the tail `5`. Because the distance between the two tips stays locked at $2$, `slow` stops automatically at node `3`, right before the victim `4`, so `3.next = 5` unlinks `4` in a single pass.

Because a singly linked list stores no length metadata and provides no backward pointers, a two-pass baseline must first traverse all $L$ nodes to measure the list length $L$, then traverse $L - n$ edges from a sentinel node to reach the predecessor of the victim. The sliding-ruler technique eliminates the first pass by encoding the offset directly in two pointers.

Prepending a sentinel `dummy` node at position $0$ (before `head` at position $1$) guarantees that every node in the original list, including `head`, has a valid predecessor. Let $\text{pos}(p)$ denote the 0-based number of edges from `dummy` to pointer $p$. Initializing both `slow` and `fast` at `dummy` and advancing `fast` by $n$ hops establishes the fixed-gap invariant:

$$
\text{pos}(\text{fast}) - \text{pos}(\text{slow}) = n
$$

Advancing both pointers in lockstep preserves this difference on every iteration until `fast.next == null`. At termination, `fast` sits at the tail ($\text{pos}(\text{fast}) = L$), which forces `slow` to sit at $\text{pos}(\text{slow}) = L - n$, the exact predecessor of the $n$-th node from the end:

```kotlin
val dummy = ListNode(0).apply { next = head }
var fast: ListNode? = dummy
var slow: ListNode? = dummy

repeat(n) { fast = fast?.next }       // n ahead

while (fast?.next != null) {          // until fast is at the tail
    slow = slow?.next
    fast = fast?.next
}

slow?.next = slow?.next?.next         // unlink the victim
return dummy.next
```

**Role of the sentinel node:** When $n$ equals the list length $L$, the node to be removed is the original head itself. Without a sentinel node, advancing `fast` by $L$ steps from `head` reaches `null` and requires a dedicated branch to return `head.next`. Attaching `dummy` before `head` supplies a uniform predecessor for every possible target position, mirroring the pointer unlinking discipline in [4.18](delete-middle-node-of-linked-list.md) with a fixed offset rather than a midpoint.

<div class="callout keyidea">
<span class="label">Key idea</span>

Pre-advancing `fast` by $n$ links from a sentinel `dummy` node locks in the invariant $\text{pos}(\text{fast}) - \text{pos}(\text{slow}) = n$. When `fast` reaches the tail (position $L$), `slow` lands at position $L - n$, immediately preceding the target node for $O(1)$ unlinking in a single pass.

</div>

<div class="callout warn">
<span class="label">Head Deletion and Off-by-One Trap</span>

Stopping when `fast.next == null` (rather than `fast == null`) is essential when `fast` advances $n$ times from `dummy`: advancing `fast` to `null` would land `slow` on the victim node itself instead of its predecessor. Always return `dummy.next` rather than `head`, because `head` is invalidated when $n = L$.

</div>

### State Progression

Tracing `head = [1, 2, 3, 4, 5]` with $n = 2$ (indexed from `dummy` at position $0$):

| Phase / Step | `slow` (pos) | `fast` (pos) | Gap `pos(fast) - pos(slow)` | Action |
| :--- | :--- | :--- | :--- | :--- |
| Init | `dummy` (0) | `dummy` (0) | `0` | Advance `fast` by $n = 2$ |
| After offset | `dummy` (0) | `2` (2) | `2` | Enter lockstep loop |
| Step 1 | `1` (1) | `3` (3) | `2` | `fast.next != null`, advance both |
| Step 2 | `2` (2) | `4` (4) | `2` | `fast.next != null`, advance both |
| Step 3 | `3` (3) | `5` (5) | `2` | `fast.next == null`, exit loop |
| Unlink | `3` (3) | `5` (5) | `2` | `3.next = 5` (skips `4`), return `dummy.next` |

## Approach 1: Two-Pass Length Counting

A straightforward two-pass strategy first traverses the entire list to determine its length $L$, then performs a second traversal of $L - n$ steps from a sentinel node to reach the predecessor of the target node and unlink it. While asymptotically $O(L)$ in time and $O(1)$ in space, this method visits up to $2L - n$ nodes rather than completing the operation in a single pass.

## Approach 2: Single-Pass Fast and Slow Offset (Optimal)

```kotlin
class RemoveNthNodeFromEndOfList {
    /**
     * @param head list head
     * @param n    position from the end (1-based)
     * @return     list without the n-th-from-end node
     */
    fun removeNthFromEnd(head: ListNode?, n: Int): ListNode? {
        val dummy = ListNode(0).apply { next = head }
        var fast: ListNode? = dummy
        var slow: ListNode? = dummy

        repeat(n) { fast = fast?.next }

        while (fast?.next != null) {
            slow = slow?.next
            fast = fast?.next
        }

        slow?.next = slow?.next?.next
        return dummy.next
    }
}
```

```java
public class RemoveNthNodeFromEnd {
    /**
     * @param head list head
     * @param n    position from the end (1-based)
     * @return     list without the n-th-from-end node
     */
    public ListNode removeNthFromEnd(ListNode head, int n) {
        ListNode dummy = new ListNode(0);
        dummy.next = head;

        ListNode fast = dummy, slow = dummy;

        for (int i = 0; i < n; i++) fast = fast.next;

        while (fast.next != null) {
            slow = slow.next;
            fast = fast.next;
        }

        slow.next = slow.next.next;
        return dummy.next;
    }
}
```

```cpp
class RemoveNthNodeFromEnd {
public:
    /**
     * @param head list head
     * @param n    position from the end (1-based)
     * @return     list without the n-th-from-end node
     */
    ListNode* removeNthFromEnd(ListNode* head, int n) {
        ListNode dummy(0);
        dummy.next = head;

        ListNode* fast = &dummy;
        ListNode* slow = &dummy;

        for (int i = 0; i < n; i++) fast = fast->next;

        while (fast->next) {
            slow = slow->next;
            fast = fast->next;
        }

        slow->next = slow->next->next;
        return dummy.next;
    }
};
```

```python
def remove_nth_from_end(head: Optional["ListNode"], n: int) -> Optional["ListNode"]:
    """
    @param head: list head
    @param n:    position from the end (1-based)
    @return:     list without the n-th-from-end node
    """
    dummy = ListNode(0)
    dummy.next = head

    fast = slow = dummy

    for _ in range(n):
        fast = fast.next

    while fast.next:
        slow = slow.next
        fast = fast.next

    slow.next = slow.next.next
    return dummy.next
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
    fn alloc(&mut self, val: i32, next: Option<NodeIndex>) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node { val, next });
        idx
    }

    fn remove_nth_from_end(
        &mut self,
        head: Option<NodeIndex>,
        n: usize,
    ) -> Option<NodeIndex> {
        let dummy = self.alloc(0, head);
        let mut fast = Some(dummy);
        let mut slow = dummy;

        for _ in 0..n {
            fast = fast.and_then(|i| self.nodes[i].next);
        }

        while let Some(f) = fast.and_then(|i| self.nodes[i].next) {
            fast = Some(f);
            slow = self.nodes[slow].next.unwrap();
        }

        if let Some(victim) = self.nodes[slow].next {
            self.nodes[slow].next = self.nodes[victim].next;
        }
        self.nodes[dummy].next
    }
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @param n    position from the end (1-based)
    /// @return     list without the n-th-from-end node
    pub fn remove_nth_from_end(head: Option<Box<ListNode>>, n: i32) -> Option<Box<ListNode>> {
        let mut dummy = Box::new(ListNode { val: 0, next: head });
        let mut len = 0;
        let mut cur = dummy.next.as_ref();

        while let Some(node) = cur {
            len += 1;
            cur = node.next.as_ref();
        }

        let mut slow = &mut dummy;

        for _ in 0..(len - n) {
            slow = slow.next.as_mut().unwrap();
        }
        let next = slow.next.as_mut().unwrap().next.take();
        slow.next = next;
        dummy.next
    }
}
```

## Dry Run

**Input:** `head = [1,2,3,4,5]`, `n = 2`.

```
Initial:   dummy -> 1 -> 2 -> 3 -> 4 -> 5 -> null
           slow = dummy, fast = dummy

Offset 2:  fast advances 2 steps -> fast = 2, slow = dummy
Step 1:    fast.next != null -> slow = 1, fast = 3
Step 2:    fast.next != null -> slow = 2, fast = 4
Step 3:    fast.next != null -> slow = 3, fast = 5
Stop:      fast.next == null (fast is at tail node 5)

Unlink:    slow.next = slow.next.next  (3.next becomes 5, bypassing 4)
Output:    [1,2,3,5]
```

When `fast` reaches the final node `5`, the fixed gap of two links guarantees that `slow` rests at node `3`, immediately preceding the second node from the end (`4`). Reassigning `slow.next` bypasses node `4` in constant time.

## Complexity

**Time.** Each node is visited at most once by `fast` and at most once by `slow` in a single pass:

$$
T(n) = O(n)
$$

**Space.** Only a constant number of pointer variables and one sentinel node are allocated:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Delete Middle Node ([4.18](delete-middle-node-of-linked-list.md)):** Applies the same predecessor-unlinking mechanism, substituting a two-to-one speed ratio for a fixed $n$-step lead to stop immediately before the midpoint.
- **Single-pass invariant:** Maintaining an $n$-step offset eliminates the need to compute the list length beforehand. Because `fast` stops at the last node rather than null, `slow` halts at position $L - n$ (using zero-based indexing from `dummy`), which is the exact predecessor of the node at position $L - n + 1$.
