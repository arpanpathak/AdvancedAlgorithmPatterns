# 4.11 Swap Nodes In Pairs

> **Source:** [`src/main/kotlin/linkedlist/SwapNodesInPairs.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/SwapNodesInPairs.kt)
> **Pattern:** Sentinel-head local pointer rewiring · **Core page**

## The Problem

Given the head of a singly linked list of length $n$, swap every two adjacent nodes and return the new head. The transformation must rewire the node links themselves rather than exchanging values inside existing nodes. When $n$ is odd, the final unpaired node remains at the end untouched; empty and single-node lists are returned unchanged.

- **Constraints:** $0 \le n \le 100$.

## Examples

**Example 1:**
- **Input:** `head = [1, 2, 3, 4]`
- **Output:** `[2, 1, 4, 3]`
- **Explanation:** Partitioning into adjacent pairs gives `(1, 2)` and `(3, 4)`. Rewiring links transforms `(1, 2)` into `2 -> 1` and `(3, 4)` into `4 -> 3`, with `1` linked to `4`, yielding `[2, 1, 4, 3]`.

**Example 2:**
- **Input:** `head = []`
- **Output:** `[]`
- **Explanation:** An empty list contains zero pairs, so no links are modified and `null` is returned.

**Example 3:**
- **Input:** `head = [1]`
- **Output:** `[1]`
- **Explanation:** A single-node list has no complete adjacent pair, so node `1` remains untouched and is returned as the head.

<figure>
<img src="../figures/ch04_swap_nodes_in_pairs.svg" alt="Swap Nodes In Pairs diagram"/>
</figure>

## Intuition: Sentinel Predecessor and Local Three-Edge Rewiring

Consider swapping adjacent pairs in `1 -> 2 -> 3 -> 4 -> null`. Turning the first pair `(1, 2)` into `2 -> 1 -> 3 -> 4` requires updating **three** outgoing links: the incoming link before `1` must point to `2`, node `1` must jump over `2` to point to `3`, and node `2` must point back to `1`. Prepending a sentinel `dummy` node before `1` gives the first pair `(1, 2)` the exact same predecessor pointer `prev` that node `1` provides for the next pair `(3, 4)`.

Swapping node values violates the problem contract, and a recursive formulation consumes $O(n)$ call-stack frames proportional to the number of pairs (where $n$ is the list length). Performing the swap iteratively in $O(1)$ space starts from the local chain `prev -> node1 -> node2 -> rest` and applies three ordered pointer assignments to transform it into `prev -> node2 -> node1 -> rest` without losing reachability of `rest`:

1. `prev.next = node2` attaches the predecessor to the new first node of the pair.
2. `node1.next = node2.next` links `node1` forward to `rest` before `node2.next` is overwritten.
3. `node2.next = node1` completes the local swap.

Advancing `prev = node1` then places `prev` immediately before `rest`, restoring the exact loop invariant for the next pair:

```kotlin
val dummy = ListNode(0).apply { next = head }
var prev: ListNode? = dummy

while (prev?.next != null && prev.next?.next != null) {
    val (node1, node2) = prev.next to prev.next?.next

    prev.next = node2               // connect the pair's front
    node1?.next = node2?.next       // node1 jumps to the next pair
    node2?.next = node1             // node2 lands before node1

    prev = node1                    // prev now sits before the next pair
}
return dummy.next
```

**Role of the sentinel node:** Because swapping the first pair promotes the second node to become the new head of the list, prepending a sentinel `dummy` node supplies a uniform predecessor `prev` for the initial pair and a fixed return anchor `dummy.next`, following the sentinel discipline introduced in [4.0](pattern-primer.md).

<div class="callout keyidea">
<span class="label">Key idea</span>

Prepending a sentinel `dummy` node and maintaining `prev` immediately before each candidate pair `(node1, node2)` reduces pairwise swapping to three deterministic edge updates (`prev.next`, `node1.next`, `node2.next`) followed by `prev = node1`, achieving $O(n)$ time and $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Edge-Update Order and Odd-Length Tail</span>

Assign `node1.next = node2.next` **before** `node2.next = node1`; reversing those two statements creates a self-cycle between `node1` and `node2` and leaks the rest of the list. Guarding the loop with `prev.next != null && prev.next.next != null` leaves any trailing unpaired node untouched on odd-length inputs.

</div>

### State Progression

Tracing `head = [1, 2, 3, 4]`:

| Iteration | `prev` | `(node1, node2)` | Resulting List from `dummy.next` | Next `prev` |
| :--- | :--- | :--- | :--- | :--- |
| Init | `dummy` | `(1, 2)` | `1 -> 2 -> 3 -> 4` | `dummy` |
| 1 | `dummy` | `(1, 2)` | `2 -> 1 -> 3 -> 4` | `1` |
| 2 | `1` | `(3, 4)` | `2 -> 1 -> 4 -> 3` | `3` |
| Exit | `3` | `prev.next == null` | `2 -> 1 -> 4 -> 3` (return `dummy.next`) | `-` |

## Approach 1: Recursive Pair Swapping

A recursive implementation captures `newHead = head.next`, assigns `head.next = swapPairs(newHead.next)`, and sets `newHead.next = head`. While compact, it consumes $O(n)$ call-stack space proportional to the number of pairs.

## Approach 2: Iterative Sentinel Rewiring (Optimal, $O(1)$ Space)

```kotlin
class SwapNodesInPairs {
    /**
     * @param head list head
     * @return     head with adjacent pairs swapped
     */
    fun swapPairs(head: ListNode?): ListNode? {
        val dummy = ListNode(0).apply { next = head }
        var prev: ListNode? = dummy

        while (prev?.next != null && prev.next?.next != null) {
            val (node1, node2) = prev.next to prev.next?.next

            prev.next = node2
            node1?.next = node2?.next
            node2?.next = node1

            prev = node1
        }
        return dummy.next
    }
}
```

```java
public class SwapNodesInPairs {
    /**
     * @param head list head
     * @return     head with adjacent pairs swapped
     */
    public ListNode swapPairs(ListNode head) {
        ListNode dummy = new ListNode(0);
        dummy.next = head;
        ListNode prev = dummy;

        while (prev.next != null && prev.next.next != null) {
            ListNode n1 = prev.next;
            ListNode n2 = prev.next.next;

            prev.next = n2;              // connect the pair's front
            n1.next = n2.next;           // n1 jumps to the next pair
            n2.next = n1;                // n2 lands before n1

            prev = n1;
        }

        return dummy.next;
    }
}
```

```cpp
class SwapNodesInPairs {
public:
    /**
     * @param head list head
     * @return     head with adjacent pairs swapped
     */
    ListNode* swapPairs(ListNode* head) {
        ListNode dummy(0);
        dummy.next = head;
        ListNode* prev = &dummy;

        while (prev->next && prev->next->next) {
            ListNode* n1 = prev->next;
            ListNode* n2 = prev->next->next;

            prev->next = n2;             // connect the pair's front
            n1->next = n2->next;         // n1 jumps to the next pair
            n2->next = n1;               // n2 lands before n1

            prev = n1;
        }

        return dummy.next;
    }
};
```

```python
def swap_pairs(head: Optional["ListNode"]) -> Optional["ListNode"]:
    """
    @param head: list head
    @return:     head with adjacent pairs swapped
    """
    dummy = ListNode(0)
    dummy.next = head
    prev = dummy

    while prev.next and prev.next.next:
        n1 = prev.next
        n2 = prev.next.next

        prev.next = n2              # connect the pair's front
        n1.next = n2.next           # n1 jumps to the next pair
        n2.next = n1                # n2 lands before n1

        prev = n1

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

    fn swap_pairs(&mut self, head: Option<NodeIndex>) -> Option<NodeIndex> {
        let dummy = self.alloc(0, head);
        let mut prev = dummy;

        while let Some(n1) = self.nodes[prev].next {
            let Some(n2) = self.nodes[n1].next else {
                break;
            };
            self.nodes[prev].next = Some(n2);
            self.nodes[n1].next = self.nodes[n2].next;
            self.nodes[n2].next = Some(n1);
            prev = n1;
        }
        self.nodes[dummy].next
    }
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @return     head with adjacent pairs swapped
    pub fn swap_pairs(head: Option<Box<ListNode>>) -> Option<Box<ListNode>> {
        let mut dummy = Box::new(ListNode { val: 0, next: head });
        let mut prev = &mut dummy;

        while let Some(mut n1) = prev.next.take() {
            if let Some(mut n2) = n1.next.take() {
                n1.next = n2.next.take();
                n2.next = Some(n1);
                prev.next = Some(n2);
                prev = prev.next.as_mut().unwrap().next.as_mut().unwrap();
            } else {
                prev.next = Some(n1);
                break;
            }
        }
        dummy.next
    }
}
```

## Dry Run

**Input:** `head = 1 -> 2 -> 3 -> 4 -> null`.

```
Initial:   dummy -> 1 -> 2 -> 3 -> 4 -> null,  prev = dummy
Pair (1,2): prev.next = 2, 1.next = 3, 2.next = 1
            list: dummy -> 2 -> 1 -> 3 -> 4 -> null,  prev = 1
Pair (3,4): prev.next = 4, 3.next = null, 4.next = 3
            list: dummy -> 2 -> 1 -> 4 -> 3 -> null,  prev = 3
Stop:       prev.next == null

Output:    2 -> 1 -> 4 -> 3 -> null
```

Each iteration performs the exact same pointer updates: `prev.next` adopts `node2`, `node1.next` links to the start of the remaining suffix, `node2.next` points back to `node1`, and `prev` advances to `node1` to sit directly before the next pair. On an odd-length list such as `[1,2,3]`, swapping `(1,2)` leaves `prev = 1` with `prev.next = 3` and `prev.next.next = null`, terminating the loop cleanly with `[2,1,3]`.

## Complexity

**Time.** Each node is visited once in a single linear traversal:

$$
T(n) = O(n)
$$

**Space.** Only the sentinel node and a constant number of local pointers are allocated:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Reverse Nodes in $k$-Groups ([4.12](reverse-nodes-in-k-groups.md)):** Generalizes adjacent pair swapping to arbitrary block sizes $k \ge 2$.
- **Reverse Linked List ([4.1](reverse-linked-list.md)):** Supplies the core pointer-reversal operation executed on each two-node block.
- **Ordering of pointer assignments:** Assigning `node1.next = node2.next` before `node2.next = node1` is mandatory because overwriting `node2.next` first would discard the only reference to the remaining suffix of the list. Preserving the successor link prior to reversing an edge is the same invariant established in [4.1](reverse-linked-list.md).
