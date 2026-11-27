# 4.12 Reverse Nodes In K Groups

> **Source:** [`src/main/kotlin/linkedlist/ReverseNodesInKGroups.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/ReverseNodesInKGroups.kt)
> **Pattern:** Bounded block reversal with boundary stitching · **Core page**

## The Problem

Given the head of a singly linked list and a positive integer $k$, reverse the nodes of the list $k$ at a time by rewiring node links (rather than swapping node values) and return the modified head. When the count of remaining nodes at the end is strictly less than $k$, leave that trailing partial group in its original order.

- **Constraints:** $1 \le k \le n \le 5000$.

## Examples

**Example 1:**
- **Input:** `head = [1, 2, 3, 4, 5]`, `k = 2`
- **Output:** `[2, 1, 4, 3, 5]`
- **Explanation:** Partitioning the 5 nodes into contiguous groups of size $k = 2$ gives `[1, 2]`, `[3, 4]`, and trailing partial group `[5]`. Reversing the two complete groups produces `[2, 1]` and `[4, 3]`, while `[5]` has fewer than $2$ nodes and remains unchanged, yielding `[2, 1, 4, 3, 5]`.

**Example 2:**
- **Input:** `head = [1, 2, 3, 4, 5]`, `k = 3`
- **Output:** `[3, 2, 1, 4, 5]`
- **Explanation:** Only the first group `[1, 2, 3]` contains $k = 3$ full nodes, reversing to `[3, 2, 1]`. The remaining suffix `[4, 5]` has length $2 < 3$, so it stays in its original order, producing `[3, 2, 1, 4, 5]`.

<figure>
<img src="../figures/ch04_reverse_nodes_in_k_groups.svg" alt="Reverse Nodes In K Groups diagram"/>
</figure>

## Intuition: Probe, Reverse, and Stitch

Consider `head = [1, 2, 3, 4, 5]` with group size $k = 3$. Before rewiring any pointer, start from a sentinel `dummy` node preceding `1` and probe $3$ steps forward (`1 -> 2 -> 3`) to verify a full group exists and capture the seam `nextGroupStart = 4`. Reversing `[1, 2, 3]` yields `3 -> 2 -> 1`, stitching `dummy.next = 3` and `1.next = 4` produces `3 -> 2 -> 1 -> 4 -> 5`, and advancing the frame anchor to `1` prepares the next group. On the second probe, walking $3$ steps from `1` visits `4`, `5`, and hits `null` on step 3, immediately terminating so the short suffix `[4, 5]` stays intact without any rollback.

Let $n$ denote the number of nodes in the list. A baseline that reverses each $k$-node block recursively consumes $O(n / k)$ call-stack frames, failing strict $O(1)$-space requirements when $k$ is small. Reversing eagerly without first checking whether $k$ nodes remain is even worse: if a trailing block has fewer than $k$ nodes, the algorithm must reverse that partial block a second time to undo the mutation.

This problem generalizes full-list reversal ([4.1](reverse-linked-list.md)) and pairwise swapping ([4.11](swap-nodes-in-pairs.md)) to fixed-size contiguous blocks in $O(1)$ space. A sentinel `dummy` node precedes `head`, and two boundary pointers frame each candidate block: `start` points to the node immediately **before** the block, while `end` probes $k$ steps forward to locate the **final** node of the block:

```
dummy -> head.  start = end = dummy

while end.next != null:
    advance end k steps (or return if fewer than k nodes remain)
    nextGroupStart = end.next
    (newStart, newEnd) = reverse(start.next, end)   # reverse inside the group
    start.next = newStart                           # stitch front
    newEnd.next = nextGroupStart                    # stitch back
    start = end = newEnd
return dummy.next
```

<figure>
<img src="../figures/ch04_reverse_nodes_in_k_groups_stitch.svg" alt="Reverse Nodes in k-Groups lookahead probe and boundary stitching diagram"/>
</figure>

**Lookahead probing:** Advancing `end` by $k$ hops before mutating any pointer verifies that a complete $k$-node block exists. If `end` becomes `null` during the probe, fewer than $k$ nodes remain and the algorithm returns `dummy.next` immediately, leaving the trailing suffix untouched with zero rollback work.

**Boundary stitching with `(newStart, newEnd)`:** Saving `nextGroupStart = end.next` before reversing the subchain `[start.next, end]` preserves reachability of the remainder of the list. Reversing the block converts `end` into `newStart` and `start.next` into `newEnd`. Assigning `start.next = newStart` and `newEnd.next = nextGroupStart` reconnects both seams, and setting `start = end = newEnd` restores the framing invariant for the next block.

<div class="callout keyidea">
<span class="label">Key idea</span>

Framing each candidate block between `start` (predecessor) and `end` (the $k$-th node ahead) separates verification from mutation: lookahead probing guarantees $k$ full nodes before reversing, and returning `(newStart, newEnd)` stitches both seams in $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Seam Preservation and Termination Guard</span>

Always save `nextGroupStart = end.next` before calling `reverse(start.next, end)`, because reversing the block overwrites `end.next`. Inside `reverse`, terminate on `prev !== tail` (reference inequality) rather than `curr != null` so reversal stops strictly at the block boundary `tail`.

</div>

### State Progression

Tracing `head = [1, 2, 3, 4, 5]` with $k = 3$:

| Block | `start` | Probe `end` (3 hops) | `nextGroupStart` | Reversed `(newStart, newEnd)` | List from `dummy.next` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `dummy` | `3` (valid) | `4` | `(3, 1)` | `3 -> 2 -> 1 -> 4 -> 5` |
| 2 | `1` | `4 -> 5 -> null` (short) | `-` | None (exit immediately) | `3 -> 2 -> 1 -> 4 -> 5` |

## Approach 1: Recursive Group Reversal

A recursive formulation probes $k$ nodes ahead, reverses the current block, and sets the old head's `next` pointer to the recursive result on the remainder of the list. Although concise, it consumes $O(n / k)$ call-stack frames.

## Approach 2: Iterative Block Reversal (Optimal, $O(1)$ Space)

```kotlin
class ReverseNodesInKGroups {
    /**
     * @param head list head
     * @param k    group size
     * @return     head with each k-group reversed
     */
    fun reverseKGroup(head: ListNode?, k: Int): ListNode? {
        if (head == null || k == 1) return head

        val dummy = ListNode(0)
        dummy.next = head
        var start: ListNode? = dummy
        var end: ListNode? = dummy

        while (end?.next != null) {
            for (i in 0 until k) {                    // probe the group
                end = end?.next
                if (end == null) return dummy.next    // not enough nodes
            }

            val nextGroupStart = end?.next            // save the seam
            val (newStart, newEnd) = reverse(start?.next, end)

            start?.next = newStart                    // stitch front
            newEnd?.next = nextGroupStart             // stitch back

            start = newEnd
            end = newEnd
        }
        return dummy.next
    }

    private fun reverse(head: ListNode?, tail: ListNode?): Pair<ListNode?, ListNode?> {
        var prev: ListNode? = null
        var curr = head
        val newTail = head                            // the group's old head

        while (prev !== tail) {
            val next = curr?.next
            curr?.next = prev
            prev = curr
            curr = next
        }
        return prev to newTail                        // (newStart, newEnd)
    }
}
```

```java
public class ReverseNodesInKGroup {
    /**
     * @param head list head
     * @param k    group size
     * @return     head with each k-group reversed
     */
    public ListNode reverseKGroup(ListNode head, int k) {
        if (head == null || k == 1) return head;

        ListNode dummy = new ListNode(0);
        dummy.next = head;
        ListNode start = dummy, end = dummy;

        while (end.next != null) {
            for (int i = 0; i < k; i++) {
                end = end.next;
                if (end == null) return dummy.next;   // not enough nodes
            }

            ListNode nextGroup = end.next;
            ListNode[] rev = reverse(start.next, end);

            start.next = rev[0];                      // stitch front
            rev[1].next = nextGroup;                  // stitch back

            start = rev[1];
            end = rev[1];
        }

        return dummy.next;
    }

    private ListNode[] reverse(ListNode head, ListNode tail) {
        ListNode prev = null, cur = head;
        ListNode newTail = head;

        while (prev != tail) {
            ListNode next = cur.next;
            cur.next = prev;
            prev = cur;
            cur = next;
        }

        return new ListNode[]{prev, newTail};
    }
}
```

```cpp
class ReverseNodesInKGroup {
    std::pair<ListNode*, ListNode*> reverse(ListNode* head, ListNode* tail) {
        ListNode* prev = nullptr;
        ListNode* cur = head;
        ListNode* newTail = head;

        while (prev != tail) {
            ListNode* next = cur->next;
            cur->next = prev;
            prev = cur;
            cur = next;
        }

        return {prev, newTail};
    }

public:
    /**
     * @param head list head
     * @param k    group size
     * @return     head with each k-group reversed
     */
    ListNode* reverseKGroup(ListNode* head, int k) {
        if (!head || k == 1) return head;

        ListNode dummy(0);
        dummy.next = head;
        ListNode* start = &dummy;
        ListNode* end = &dummy;

        while (end->next) {
            for (int i = 0; i < k; i++) {
                end = end->next;
                if (!end) return dummy.next;         // not enough nodes
            }

            ListNode* nextGroup = end->next;
            auto [newStart, newEnd] = reverse(start->next, end);

            start->next = newStart;                  // stitch front
            newEnd->next = nextGroup;                // stitch back

            start = end = newEnd;
        }

        return dummy.next;
    }
};
```

```python
def reverse_k_group(head: Optional["ListNode"], k: int) -> Optional["ListNode"]:
    """
    @param head: list head
    @param k:    group size
    @return:     head with each k-group reversed
    """
    if not head or k == 1:
        return head

    dummy = ListNode(0)
    dummy.next = head
    start = end = dummy

    while end.next:
        for _ in range(k):
            end = end.next
            if not end:
                return dummy.next           # not enough nodes

        next_group = end.next

        # reverse [start.next, end]
        prev, cur = None, start.next
        new_tail = start.next

        while prev is not end:
            nxt = cur.next
            cur.next = prev
            prev, cur = cur, nxt

        start.next = prev                   # stitch front
        new_tail.next = next_group          # stitch back

        start = end = new_tail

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

    fn reverse_k_group(&mut self, head: Option<NodeIndex>, k: usize) -> Option<NodeIndex> {
        if head.is_none() || k <= 1 {
            return head;
        }

        let dummy = self.alloc(0, head);
        let mut start = dummy;

        loop {
            let mut end = Some(start);

            for _ in 0..k {
                end = end.and_then(|i| self.nodes[i].next);
                if end.is_none() {
                    return self.nodes[dummy].next;
                }
            }

            let tail = end.unwrap();
            let next_group = self.nodes[tail].next;
            let first = self.nodes[start].next.unwrap();

            let mut prev = None;
            let mut cur = Some(first);

            while prev != Some(tail) {
                let idx = cur.unwrap();
                let next = self.nodes[idx].next;
                self.nodes[idx].next = prev;
                prev = Some(idx);
                cur = next;
            }

            self.nodes[start].next = Some(tail);
            self.nodes[first].next = next_group;
            start = first;
        }
    }
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @param k    group size
    /// @return     head with each k-group reversed
    pub fn reverse_k_group(mut head: Option<Box<ListNode>>, k: i32) -> Option<Box<ListNode>> {
        let mut cur = &mut head;

        for _ in 0..k {
            if let Some(node) = cur {
                cur = &mut node.next;
            } else {
                return head;
            }
        }

        let mut prev = Self::reverse_k_group(cur.take(), k);

        for _ in 0..k {
            if let Some(mut node) = head {
                head = node.next.take();
                node.next = prev;
                prev = Some(node);
            }
        }

        prev
    }
}
```

## Dry Run

**Input:** `head = [1,2,3,4,5]`, `k = 3`.

```
Initial:   dummy -> 1 -> 2 -> 3 -> 4 -> 5 -> null,  start = end = dummy

Group 1:   probe 3 steps -> end = 3, nextGroupStart = 4
           reverse [1,2,3] -> newStart = 3, newEnd = 1  (3 -> 2 -> 1)
           stitch: start.next = 3, 1.next = 4
           list:   dummy -> 3 -> 2 -> 1 -> 4 -> 5 -> null
           advance: start = end = 1

Group 2:   probe step 1 -> end = 4
           probe step 2 -> end = 5
           probe step 3 -> end = null -> fewer than 3 nodes remain, return dummy.next

Output:    3 -> 2 -> 1 -> 4 -> 5
```

Each iteration follows a probe-then-reverse cycle: advancing `end` by $k$ nodes simultaneously locates the group tail and validates that a complete group exists. Reversing the bounded segment returns its new head and tail, which are spliced between `start` and `nextGroupStart`. For `k = 2` on the same list, the blocks `[1,2]` and `[3,4]` are reversed while the single trailing node `5` remains unchanged, yielding `[2,1,4,3,5]`.

## Complexity

**Time.** Each node is visited once during the $k$-step probe and at most once during the in-place reversal:

$$
T(n) = O(n)
$$

**Space.** The iterative algorithm uses a constant number of pointer variables:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Swap Nodes in Pairs ([4.11](swap-nodes-in-pairs.md)):** The specialized case where $k = 2$.
- **Reverse Linked List ([4.1](reverse-linked-list.md)):** The underlying pointer-reversal loop applied to each bounded block.
- **Termination condition `prev !== tail`:** The helper function must halt immediately after reversing the group's tail rather than continuing to the end of the entire list. Comparing node identity (`prev !== tail` rather than value equality) restricts reversal to the exact $k$-node segment, while retaining the original head as `newEnd` provides the attachment point for `nextGroupStart`.
