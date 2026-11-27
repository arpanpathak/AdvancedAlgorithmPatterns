# 4.15 Odd Even Linked List

> **Source:** [`src/main/kotlin/linkedlist/OddEvenLinkedList.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/OddEvenLinkedList.kt)
> **Pattern:** Dual-thread pointer relinking · **Core page**

## The Problem

Given the head of a singly linked list, group all nodes located at $1$-indexed odd positions together followed by all nodes located at $1$-indexed even positions, preserving the relative order within both groups. The reordering must execute in $O(n)$ time and $O(1)$ auxiliary space.

- **Constraints:** $0 \le n \le 10^4$.

## Examples

**Example 1:**
- **Input:** `head = [1, 2, 3, 4, 5]`
- **Output:** `[1, 3, 5, 2, 4]`
- **Explanation:** Nodes at 1-indexed odd positions (`1`, `3`, `5`) hold values `[1, 3, 5]`, and nodes at 1-indexed even positions (`2`, `4`) hold values `[2, 4]`. Appending the even chain `2 -> 4` onto the tail of the odd chain `1 -> 3 -> 5` yields `[1, 3, 5, 2, 4]`.

**Example 2:**
- **Input:** `head = [2, 1, 3, 5, 6, 4, 7]`
- **Output:** `[2, 3, 6, 7, 1, 5, 4]`
- **Explanation:** Grouping depends strictly on 1-indexed position parity rather than node values. Positions `1, 3, 5, 7` contain `[2, 3, 6, 7]` and positions `2, 4, 6` contain `[1, 5, 4]`; concatenating the two chains in their original relative order yields `[2, 3, 6, 7, 1, 5, 4]`.

<figure>
<img src="../figures/ch04_odd_even_linked_list.svg" alt="Odd Even Linked List diagram"/>
</figure>

## Intuition: Interleaved Odd and Even Pointer Chains

Consider `head = [1, 2, 3, 4, 5]`. Picture unzipping the list into two interlaced chains in place: an odd-position chain starting at `1` (`1 -> 3 -> 5`) and an even-position chain starting at `2` (`2 -> 4`). Each iteration links `1 -> 3` and `2 -> 4`, then `3 -> 5` and `4 -> null`. Saving `evenHead = 2` before rewiring `1.next` lets the final odd node `5` splice directly onto `2` (`5.next = 2`), yielding `1 -> 3 -> 5 -> 2 -> 4` without allocating any extra nodes.

A baseline that copies odd-indexed and even-indexed nodes into two auxiliary arrays or freshly allocated lists runs in $O(n)$ time (where $n$ is the list length), but it allocates $O(n)$ extra memory and violates the strict $O(1)$-space constraint. Partitioning by position parity in place exploits the fact that consecutive odd nodes are separated by one even node, and consecutive even nodes are separated by one odd node.

The algorithm maintains two active tail pointers: `odd` initialized to `head` (position $1$) and `even` initialized to `head.next` (position $2$), alongside `evenHead = even` saved before the loop:

```kotlin
var odd = head
var even = head?.next
var evenHead = even

while (even?.next != null) {
    odd?.next = odd?.next?.next
    odd = odd?.next

    even.next = even.next?.next
    even = even.next
}

odd?.next = evenHead
return head
```

**Loop invariant and parity termination.** Before every iteration, `odd` is the tail of the odd-positioned chain collected so far, `even` is the tail of the even-positioned chain collected so far, and `even` immediately follows `odd` in the original list (`odd.next == even`). Inside the loop, `odd.next = odd.next.next` advances the odd chain to the next odd node (which is guaranteed non-null because `even.next != null`), and `even.next = even.next.next` advances the even chain. When the loop exits (`even == null || even.next == null`), `odd` is guaranteed to be non-null and positioned at the final odd node, while `even` (if non-null) has `even.next == null`, so `odd.next = evenHead` connects both chains without introducing a cycle.

<div class="callout keyidea">
<span class="label">Key idea</span>

Unzipping the list into two interleaved pointer threads (`odd` and `even`) via two-hop rewiring preserves relative order in both groups using $O(1)$ space. Saving `evenHead` before rewiring allows an $O(1)$ splice `odd.next = evenHead` upon termination.

</div>

<div class="callout warn">
<span class="label">Why Guard on `even` Rather Than `odd`</span>

Because `even` always leads `odd` by one position, guarding on `even != null && even.next != null` guarantees that `odd` never advances to `null` (which would cause `odd.next = evenHead` to dereference `null` on even-length lists) and that `even.next` is properly terminated with `null` on odd-length lists, preventing a trailing cycle.

</div>

### State Progression

Tracing `head = [1, 2, 3, 4, 5]` (`evenHead = 2`):

| Iteration | `odd` | `even` | Odd Chain (`head`) | Even Chain (`evenHead`) |
| :--- | :--- | :--- | :--- | :--- |
| Init | `1` | `2` | `1` | `2` |
| 1 | `3` | `4` | `1 -> 3` | `2 -> 4` |
| 2 | `5` | `null` | `1 -> 3 -> 5` | `2 -> 4 -> null` |
| Splice | `5` | `null` | `1 -> 3 -> 5 -> 2 -> 4 -> null` | Attached via `5.next = 2` |

## Approach 1: Auxiliary Partition Lists ($O(n)$ Space)

Collecting odd-positioned and even-positioned nodes into two separate auxiliary buffers and rebuilding the linked list produces the correct ordering in $O(n)$ time, but violates the $O(1)$ auxiliary space requirement by allocating $O(n)$ extra storage.

## Approach 2: In-Place Dual-Thread Relinking (Optimal)

```kotlin
class OddEvenLinkedList {
    /**
     * @param head list head
     * @return     odd-then-even grouped list
     */
    fun oddEvenList(head: ListNode?): ListNode? {
        var odd = head
        var even = head?.next
        var evenHead = even

        while (even?.next != null) {
            odd?.next = odd?.next?.next
            odd = odd?.next

            even.next = even.next?.next
            even = even.next
        }

        odd?.next = evenHead
        return head
    }
}
```

```java
public class OddEvenLinkedList {
    /**
     * @param head list head
     * @return     odd-then-even grouped list
     */
    public ListNode oddEvenList(ListNode head) {
        if (head == null) return null;

        ListNode odd = head, even = head.next, evenHead = even;

        while (even != null && even.next != null) {
            odd.next = odd.next.next;
            odd = odd.next;

            even.next = even.next.next;
            even = even.next;
        }

        odd.next = evenHead;
        return head;
    }
}
```

```cpp
class OddEvenLinkedList {
public:
    /**
     * @param head list head
     * @return     odd-then-even grouped list
     */
    ListNode* oddEvenList(ListNode* head) {
        if (!head) return nullptr;

        ListNode* odd = head;
        ListNode* even = head->next;
        ListNode* evenHead = even;

        while (even && even->next) {
            odd->next = odd->next->next;
            odd = odd->next;

            even->next = even->next->next;
            even = even->next;
        }

        odd->next = evenHead;
        return head;
    }
};
```

```python
def odd_even_list(head: Optional["ListNode"]) -> Optional["ListNode"]:
    """
    @param head: list head
    @return:     odd-then-even grouped list
    """
    if not head:
        return None

    odd, even = head, head.next
    even_head = even

    while even and even.next:
        odd.next = odd.next.next
        odd = odd.next

        even.next = even.next.next
        even = even.next

    odd.next = even_head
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
    fn new() -> Self {
        Self { nodes: Vec::new() }
    }

    fn alloc(&mut self, val: i32) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node { val, next: None });
        idx
    }

    fn odd_even_list(&mut self, head: Option<NodeIndex>) -> Option<NodeIndex> {
        let Some(mut odd) = head else { return None };
        let even_head = self.nodes[odd].next;
        let mut even = even_head;

        while let Some(e) = even {
            let Some(next_odd) = self.nodes[e].next else { break };
            self.nodes[odd].next = Some(next_odd);
            odd = next_odd;

            let next_even = self.nodes[odd].next;
            self.nodes[e].next = next_even;
            even = next_even;
        }

        self.nodes[odd].next = even_head;
        head
    }
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @return     odd-then-even grouped list
    pub fn odd_even_list(mut head: Option<Box<ListNode>>) -> Option<Box<ListNode>> {
        let mut odd_dummy = Box::new(ListNode::new(0));
        let mut even_dummy = Box::new(ListNode::new(0));
        let mut odd_tail = &mut odd_dummy;
        let mut even_tail = &mut even_dummy;
        let mut is_odd = true;

        while let Some(mut node) = head {
            head = node.next.take();
            if is_odd {
                odd_tail.next = Some(node);
                odd_tail = odd_tail.next.as_mut().unwrap();
            } else {
                even_tail.next = Some(node);
                even_tail = even_tail.next.as_mut().unwrap();
            }
            is_odd = !is_odd;
        }

        odd_tail.next = even_dummy.next;
        odd_dummy.next
    }
}
```

## Dry Run

**Input:** `head = [1,2,3,4,5]`.

```
odd=1, even=2, evenHead=2.
even.next=3: odd.next = 1->3.  odd=3.  even.next = 2->4.  even=4.
even.next=5: odd.next = 3->5.  odd=5.  even.next = 4->null.  even=null.
odd.next = evenHead: 5->2.
Output: 1->3->5->2->4 ✓
```

After two iterations, the odd chain `1 -> 3 -> 5` and the even chain `2 -> 4 -> null` are completely separated. Because `even` becomes `null`, the loop exits with `odd` pointing to `5`, and assigning `odd.next = evenHead` splices `2 -> 4` directly onto the end of the odd chain.

## Complexity

**Time.** Each node is visited and relinked once in a single linear pass:

$$
T(n) = O(n)
$$

**Space.** Pointer manipulation reuses the existing nodes in place with constant auxiliary storage:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Reorder List:** Applies a related dual-chain relinking pass after splitting the list at its midpoint and reversing the second half.
- **Preserving `evenHead` before mutation:** Because the first update rewrites `odd.next` from the second node to the third node, the head of the even chain becomes unreachable from `head`. Saving `evenHead = head.next` prior to the loop ensures that `odd.next = evenHead` can concatenate both partitions once traversal completes.
- **Partition List:** Generalizes positional grouping to predicate-based partitioning (for example, grouping nodes with `val < x` before nodes with `val >= x`) using two sentinel tails, mirroring the ownership-based Rust implementation shown above.
