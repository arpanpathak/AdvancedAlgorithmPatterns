# 4.8 Middle Of The Linked List

> **Source:** [`src/main/kotlin/linkedlist/MiddleNode.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/MiddleNode.kt)
> **Pattern:** Slow and fast pointers · **Core page**

## The Problem

Given the head of a non-empty singly linked list of length $n$, return a reference to its middle node at 0-based index $\lfloor n / 2 \rfloor$. If $n$ is even and two central nodes exist (at indices $n / 2 - 1$ and $n / 2$), return the second middle node (index $n / 2$).

- **Constraints:** $1 \le n \le 100$.

## Examples

**Example 1:**
- **Input:** `head = [1, 2, 3, 4, 5]`
- **Output:** Node with value `3` (sublist `[3, 4, 5]`)
- **Explanation:** The list has odd length $n = 5$ across 0-based indices `0` through `4`. The unique middle sits at index $\lfloor 5 / 2 \rfloor = 2$, which is node `3`.

**Example 2:**
- **Input:** `head = [1, 2, 3, 4, 5, 6]`
- **Output:** Node with value `4` (sublist `[4, 5, 6]`)
- **Explanation:** The list has even length $n = 6$, so the two central nodes sit at indices `2` (`3`) and `3` (`4`). By the tie-breaking rule, the algorithm returns the second central node at index $\lfloor 6 / 2 \rfloor = 3$, which is node `4`.

<figure>
<img src="../figures/ch04_middle_of_the_linked_list.svg" alt="Middle of the Linked List diagram"/>
</figure>

## Intuition: Two-Speed Pointer Traversal

Picture two runners starting together at node `1` of `[1, 2, 3, 4, 5]`, where `fast` takes $2$ steps for every $1$ step of `slow`. After $1$ tick, `slow` is at `2` and `fast` is at `3`; after $2$ ticks, `slow` is at `3` and `fast` reaches the final node `5` (`fast.next == null`), so `slow` sits directly on the center node `3`. On an even-length list `[1, 2, 3, 4, 5, 6]`, a third tick carries `fast` past `6` onto `null` while `slow` steps onto `4`, landing on the second of the two middle nodes.

A baseline that copies all node references into an auxiliary array returns `arr[arr.size / 2]` in $O(n)$ time (where $n$ is the list length) at the cost of $O(n)$ extra space. A two-pass counting baseline eliminates the auxiliary array by measuring $n$ in pass 1 and walking $\lfloor n / 2 \rfloor$ hops in pass 2, but traverses the first half twice.

The slow-and-fast pointer invariant locates 0-based index $\lfloor n / 2 \rfloor$ in a single pass and $O(1)$ space. Both `slow` and `fast` start at `head` (index $0$); each iteration advances `slow` by $1$ node and `fast` by $2$ nodes. After $k \ge 0$ completed iterations, the position invariant holds identically:

$$
\text{index}(\text{fast}) = 2 \cdot \text{index}(\text{slow}) = 2k
$$

Physically, whenever `fast` finishes a legal two-hop jump, `slow` advances by one hop to stay at exactly half of `fast`'s distance from `head`:

```kotlin
var slow = head
var fast = head
while (fast?.next != null) {
    slow = slow?.next
    fast = fast.next?.next
}
return slow
```

**Parity analysis of the loop guard.** Let $m = \lfloor n / 2 \rfloor$ be the integer half-length of the list. The condition `fast != null && fast.next != null` (written `fast?.next != null` in Kotlin) determines which middle node is returned for even lengths:

- **Odd length $n = 2m + 1$:** After $m$ iterations, `fast` reaches the final node at index $2m$ (where `fast.next == null`) and the loop exits with `slow` at index $m = \lfloor n / 2 \rfloor$.
- **Even length $n = 2m$:** After $m$ iterations, `fast` steps from index $2m - 2$ past the tail to `null` (virtual index $2m$) and the loop exits with `slow` at index $m = n / 2$, which is the **second** of the two central nodes.

This single-pass template forms the structural foundation for cycle detection ([4.2](linked-list-cycle.md)), palindrome verification ([4.9](palindrome-linked-list.md)), and middle deletion ([4.18](delete-middle-node-of-linked-list.md)).

<div class="callout keyidea">
<span class="label">Key idea</span>

Maintaining $\text{index}(\text{fast}) = 2 \cdot \text{index}(\text{slow})$ guarantees that when `fast` reaches the end of the list, `slow` has traversed exactly $\lfloor n / 2 \rfloor$ edges, locating the middle node in a single pass with $O(1)$ auxiliary space.

</div>

<div class="callout warn">
<span class="label">First Middle vs. Second Middle Guard</span>

Guarding the loop with `fast != null && fast.next != null` returns the **second** middle node on even-length lists (required here). Problems that split a list into equal halves before reversing the second half, such as [4.9](palindrome-linked-list.md), instead guard with `fast.next != null && fast.next.next != null` so `slow` stops on the **first** middle node.

</div>

### State Progression

Tracing the even-length input `head = [1, 2, 3, 4, 5, 6]` ($n = 6$, target index $3$, value `4`):

| Iteration $k$ | `slow` (index) | `fast` (index) | Guard `fast != null && fast.next != null` |
| :--- | :--- | :--- | :--- |
| 0 (Init) | `1` (0) | `1` (0) | `true` (`fast.next = 2`) |
| 1 | `2` (1) | `3` (2) | `true` (`fast.next = 4`) |
| 2 | `3` (2) | `5` (4) | `true` (`fast.next = 6`) |
| 3 | `4` (3) | `null` (6) | `false` (`fast == null`) -> return `4` |

## Approach 1: Two-Pass Counting and Indexing

A first traversal counts the total number of nodes $n$, and a second traversal advances $\lfloor n / 2 \rfloor$ steps from `head` to reach the target node. Although asymptotically $O(n)$ in time and $O(1)$ in space, this method requires two sequential passes over the list.

## Approach 2: Slow and Fast Pointers (Optimal)

```kotlin
class MiddleNode {
    /**
     * @param head list head
     * @return     the middle node
     */
    fun middleNode(head: ListNode?): ListNode? {
        if (head == null) return null

        var slow = head
        var fast = head

        while (fast?.next != null) {
            slow = slow?.next
            fast = fast.next?.next
        }
        return slow
    }
}
```

```java
public class MiddleOfTheLinkedList {
    /**
     * @param head list head
     * @return     the middle node
     */
    public ListNode middleNode(ListNode head) {
        ListNode slow = head, fast = head;

        while (fast != null && fast.next != null) {
            slow = slow.next;
            fast = fast.next.next;
        }

        return slow;
    }
}
```

```cpp
class MiddleOfTheLinkedList {
public:
    /**
     * @param head list head
     * @return     the middle node
     */
    ListNode* middleNode(ListNode* head) {
        ListNode* slow = head;
        ListNode* fast = head;

        while (fast && fast->next) {
            slow = slow->next;
            fast = fast->next->next;
        }

        return slow;
    }
};
```

```python
def middle_node(head: Optional["ListNode"]) -> Optional["ListNode"]:
    """
    @param head: list head
    @return:     the middle node
    """
    slow = fast = head

    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next

    return slow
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

    fn middle_node(&self, head: Option<NodeIndex>) -> Option<NodeIndex> {
        let mut slow = head;
        let mut fast = head;

        while let Some(f) = fast {
            let Some(f1) = self.nodes[f].next else { break };
            slow = slow.and_then(|s| self.nodes[s].next);
            fast = self.nodes[f1].next;
        }

        slow
    }
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @return     the middle node
    pub fn middle_node(mut head: Option<Box<ListNode>>) -> Option<Box<ListNode>> {
        let mut len = 0;
        let mut curr = head.as_ref();

        while let Some(node) = curr {
            len += 1;
            curr = node.next.as_ref();
        }

        for _ in 0..(len / 2) {
            head = head.unwrap().next;
        }

        head
    }
}
```

## Step-by-Step Analysis of the Traversal

```kotlin
var slow = head
var fast = head
while (fast?.next != null) {
    slow = slow?.next
    fast = fast.next?.next
}
return slow
```

The traversal maintains the invariant $\text{dist}(\text{head}, \text{fast}) = 2 \cdot \text{dist}(\text{head}, \text{slow})$ at the start of every iteration. Each update `slow = slow?.next` increments the slow pointer's offset by one, while `fast = fast.next?.next` advances the fast pointer by two nodes. Because `fast` moves at twice the rate of `slow`, the existence of a valid two-step jump certifies that `slow` has not yet passed the midpoint.

The loop condition `fast?.next != null` also governs boundary behavior on short and even-length lists. In Kotlin, the safe-call operator `fast?.next` evaluates to `null` whenever `fast` itself becomes `null`, preventing a null-pointer dereference after the final jump on an even-length list (including a two-node list). In languages without null-safe chaining, the explicit conjunction `fast != null && fast.next != null` provides the same guard.

On `[1,2,3,4,5]`, `fast` visits nodes `1`, `3`, and `5` while `slow` visits `1`, `2`, and `3`; because `fast.next` is `null` at node `5`, the loop terminates and returns node `3`. On `[1,2,3,4,5,6]`, `fast` visits `1`, `3`, `5`, and `null` while `slow` visits `1`, `2`, `3`, and `4`, returning node `4` as the second middle.

## Dry Run

**Input:** `head = [1,2,3,4,5]` (odd).

```
slow=1, fast=1
fast.next != null: slow=2, fast=3
fast.next != null: slow=3, fast=5
fast.next == null -> stop.  return slow = 3 ✓

Input: head = [1,2,3,4,5,6] (even):
slow=1, fast=1 -> slow=2, fast=3 -> slow=3, fast=5 -> slow=4, fast=null.  return 4 ✓
```

Because `fast` covers two links per iteration, the odd-length case terminates with `fast` on the last node (`fast.next == null`) and `slow` at the unique center, whereas the even-length case terminates with `fast == null` and `slow` positioned at the second middle node as specified.

## Complexity

**Time.** The fast pointer traverses at most $n$ links in a single pass:

$$
T(n) = O(n)
$$

**Space.** Two pointer references require constant auxiliary storage:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Linked List Cycle ([4.2](linked-list-cycle.md)):** Uses the same slow-and-fast pointer pair, testing for pointer collision to detect cycles rather than waiting for list termination.
- **Palindrome Linked List ([4.9](palindrome-linked-list.md)):** Invokes middle-finding as its first phase before reversing the second half for symmetric comparison.
- **Selecting the first middle on even-length lists:** Changing the loop condition to `fast.next != null && fast.next.next != null` stops the traversal one iteration earlier on even-length lists, leaving `slow` at index $(n / 2) - 1$ (the first middle) while preserving the exact same $2:1$ pointer velocity.
