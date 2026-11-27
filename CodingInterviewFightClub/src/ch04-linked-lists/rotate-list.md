# 4.16 Rotate List

> **Source:** [`src/main/kotlin/linkedlist/RotateList.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/RotateList.kt)
> **Pattern:** Circularization and modular split · **Core page**

## The Problem

Given the head of a singly linked list of length $n$ and a non-negative integer $k$, rotate the list to the right by $k$ places and return the new head. Each single right rotation moves the current tail node to the front of the list; rotating by $k$ places repeats this shift $k$ times, equivalently moving the last $k \bmod n$ nodes as an intact block to the front. If the list is empty (`null`), has one node, or $k \bmod n = 0$, return `head` unchanged.

- **Constraints:** $0 \le n \le 500$; $0 \le k \le 2 \times 10^9$.

## Examples

**Example 1:**
- **Input:** `head = [1, 2, 3, 4, 5]`, `k = 2`
- **Output:** `[4, 5, 1, 2, 3]`
- **Explanation:** Rotating right once moves `5` to the front (`[5, 1, 2, 3, 4]`), and rotating a second time moves `4` to the front (`[4, 5, 1, 2, 3]`). Equivalently, the final $2 \bmod 5 = 2$ nodes `[4, 5]` move ahead of `[1, 2, 3]`.

**Example 2:**
- **Input:** `head = [0, 1, 2]`, `k = 4`
- **Output:** `[2, 0, 1]`
- **Explanation:** Because the list has length $n = 3$, every $3$ right rotations restore the original sequence `[0, 1, 2]`. Thus $k = 4$ reduces to $4 \bmod 3 = 1$ effective right rotation, moving the tail node `2` to the front to yield `[2, 0, 1]`.

<figure>
<img src="../figures/ch04_rotate_list.svg" alt="Rotate List diagram"/>
</figure>

## Intuition: Forming a Ring and Cutting at the Rotation Point

Consider rotating `head = [1, 2, 3, 4, 5]` to the right by $k = 2$ places. Moving the last $2$ nodes `[4, 5]` to the front yields `[4, 5, 1, 2, 3]`: if we close the list into a ring by linking `5 -> 1`, that entire shift reduces to making one cut immediately after node `3` (the $5 - 2 = 3$rd node), turning `4` into `newHead` and `3` into `newTail`. Likewise, on `head = [0, 1, 2]` with $k = 4$, every $3$ right-rotations return to the starting order, so only $4 \bmod 3 = 1$ effective shift is needed, cutting after node `1` to produce `[2, 0, 1]`.

Let $n$ (also denoted $L$ below for list length) be the number of nodes in the list. A baseline that moves the tail node to the front one step at a time scans $O(n)$ nodes per rotation, requiring $O(n \cdot k)$ time; with $k \le 2 \times 10^9$, this times out immediately. Even after reducing $k \bmod n$, repeated single-step shifts still take $O(n^2)$ time.

Let $r = k \bmod L$ denote the effective right shift ($0 \le r \le L - 1$). Rotating a list of length $L$ to the right by $k$ positions moves the final $r$ nodes as an intact block to the front. Because a singly linked list lacks random access, the optimal algorithm performs this block move in two linear passes by closing the list into a ring and cutting it at the exact split boundary:

1. **Measure and locate `tail`:** Walk from `head` to `tail` to compute `length` ($L$) in one pass.
2. **Modular reduction:** Compute `rotations = k % length` ($r$). If $r = 0$, the list is unchanged and returns `head` immediately.
3. **Circularize and cut:** Link `tail.next = head` to form a cycle of length $L$. Because the final $r$ nodes move to the front, the new tail resides at 0-based index $L - r - 1$ from `head`, requiring `length - rotations - 1` hops. Physically, advancing `newTail` to that index, saving `newHead = newTail.next`, and severing `newTail.next = null` restores a valid acyclic list rotated by $r$ positions:

```kotlin
var length = 1
var tail = head
while (tail?.next != null) { tail = tail.next; length++ }

val rotations = k % length
if (rotations == 0) return head

tail.next = head                  // circularize
var steps = length - rotations
var newTail = head
while (steps > 1) { newTail = newTail?.next; steps-- }

val newHead = newTail?.next
newTail?.next = null              // cut
return newHead
```

**Modular reduction invariant:** Every $L$ right-rotations restore the exact original ordering, analogous to modular array rotation in [Chapter 3](../ch03-arrays/pattern-primer.md). Reducing $k \bmod L$ bounds the effective shift to $[0, L - 1]$ and guarantees that the second traversal visits strictly fewer than $L$ nodes, keeping total work $O(L)$ independent of $k$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Linking `tail.next = head` turns right rotation by $r = k \bmod L$ into a single ring cut after $L - r$ nodes: `newTail` sits at offset $L - r - 1$, `newHead = newTail.next`, and `newTail.next = null` completes the rotation in $O(n)$ time and $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Empty List, `rotations == 0`, and Forgetting to Cut</span>

Guard `head == null` (and optionally `head.next == null`) before computing `k % length` to prevent division by zero. Check `rotations == 0` **before** linking `tail.next = head`; otherwise a full-revolution shift would leave the list permanently cyclic. Always sever `newTail.next = null` after capturing `newHead`.

</div>

### State Progression

Tracing `head = [1, 2, 3, 4, 5]` with $k = 2$ ($L = 5$, $r = 2 \bmod 5 = 2$, `steps = 5 - 2 = 3`):

| Phase | State / Pointer Position | List Topology |
| :--- | :--- | :--- |
| 1. Measure | `length = 5`, `tail = 5` | `1 -> 2 -> 3 -> 4 -> 5 -> null` |
| 2. Reduce | `rotations = 2 % 5 = 2` (non-zero) | Proceed to circularize |
| 3. Circularize | `5.next = 1` | Ring `1 -> 2 -> 3 -> 4 -> 5 -> 1` |
| 4. Locate `newTail` | Advance `steps - 1 = 2` hops from `1` -> `newTail = 3` | `newHead = 3.next = 4` |
| 5. Cut | `3.next = null` | `4 -> 5 -> 1 -> 2 -> 3 -> null` |

## Approach 1: Repeated Single-Step Tail Movement ($O(n \cdot k)$)

Moving the tail node to the front one position at a time for $k$ iterations requires scanning to the penultimate node on each step. Without modular reduction, this takes $O(n \cdot k)$ time and times out for large $k$; even with modular reduction, it degrades to $O(n^2)$ in the worst case.

## Approach 2: Circularize and Cut (Optimal, $O(n)$)

```kotlin
class RotateList {
    /**
     * @param head list head
     * @param k    rotations
     * @return     rotated list head
     */
    fun rotateRight(head: ListNode?, k: Int): ListNode? {
        if (head == null) return null

        var length = 1
        var tail = head
        while (tail?.next != null) {
            tail = tail.next
            length++
        }

        val rotations = k % length
        if (rotations == 0) return head

        tail.next = head
        var steps = length - rotations
        var newTail = head
        while (steps > 1) { newTail = newTail?.next; steps-- }

        val newHead = newTail?.next
        newTail?.next = null
        return newHead
    }
}
```

```java
public class RotateList {
    /**
     * @param head list head
     * @param k    rotations
     * @return     rotated list head
     */
    public ListNode rotateRight(ListNode head, int k) {
        if (head == null || head.next == null) return head;

        int length = 1;
        ListNode tail = head;

        while (tail.next != null) { tail = tail.next; length++; }

        int rotations = k % length;
        if (rotations == 0) return head;

        tail.next = head;                     // circularize

        int steps = length - rotations;
        ListNode newTail = head;

        while (steps > 1) { newTail = newTail.next; steps--; }

        ListNode newHead = newTail.next;
        newTail.next = null;                  // cut
        return newHead;
    }
}
```

```cpp
class RotateList {
public:
    /**
     * @param head list head
     * @param k    rotations
     * @return     rotated list head
     */
    ListNode* rotateRight(ListNode* head, int k) {
        if (!head || !head->next) return head;

        int length = 1;
        ListNode* tail = head;

        while (tail->next) { tail = tail->next; length++; }

        int rotations = k % length;
        if (rotations == 0) return head;

        tail->next = head;                    // circularize

        int steps = length - rotations;
        ListNode* newTail = head;

        while (steps > 1) { newTail = newTail->next; steps--; }

        ListNode* newHead = newTail->next;
        newTail->next = nullptr;              // cut
        return newHead;
    }
};
```

```python
def rotate_right(head: Optional["ListNode"], k: int) -> Optional["ListNode"]:
    """
    @param head: list head
    @param k:    rotations
    @return:     rotated list head
    """
    if not head or not head.next:
        return head

    length = 1
    tail = head

    while tail.next:
        tail = tail.next
        length += 1

    rotations = k % length
    if rotations == 0:
        return head

    tail.next = head                 # circularize

    steps = length - rotations
    new_tail = head

    while steps > 1:
        new_tail = new_tail.next
        steps -= 1

    new_head = new_tail.next
    new_tail.next = None             # cut
    return new_head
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
    fn rotate_right(&mut self, head: Option<NodeIndex>, k: usize) -> Option<NodeIndex> {
        let head_idx = head?;
        let mut length = 1;
        let mut tail = head_idx;

        while let Some(next) = self.nodes[tail].next {
            tail = next;
            length += 1;
        }

        let rotations = k % length;
        if rotations == 0 {
            return Some(head_idx);
        }

        self.nodes[tail].next = Some(head_idx);
        let mut new_tail = head_idx;

        for _ in 1..(length - rotations) {
            new_tail = self.nodes[new_tail].next.unwrap();
        }

        let new_head = self.nodes[new_tail].next;
        self.nodes[new_tail].next = None;
        new_head
    }
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @param k    rotations
    /// @return     rotated list head
    pub fn rotate_right(mut head: Option<Box<ListNode>>, k: i32) -> Option<Box<ListNode>> {
        let mut len = 0;
        let mut cur = head.as_ref();

        while let Some(node) = cur {
            len += 1;
            cur = node.next.as_ref();
        }
        if len <= 1 {
            return head;
        }

        let rotations = (k as usize) % len;
        if rotations == 0 {
            return head;
        }

        let mut split = &mut head;

        for _ in 1..(len - rotations) {
            split = &mut split.as_mut().unwrap().next;
        }
        let mut new_head = split.as_mut().unwrap().next.take();

        let mut tail = &mut new_head;

        while let Some(node) = tail {
            if node.next.is_none() {
                node.next = head;
                break;
            }
            tail = &mut node.next;
        }

        new_head
    }
}
```

## Dry Run

**Input:** `head = [1,2,3,4,5]`, `k = 2`.

```
Pass 1:     length = 5, tail = 5
Modulo:     rotations = 2 % 5 = 2
Link ring:  5.next = 1  (circular: 1 -> 2 -> 3 -> 4 -> 5 -> 1 -> ...)
Walk cut:   steps = 5 - 2 = 3; newTail advances from 1 -> 2 -> 3 (steps: 3 -> 2 -> 1)
Split:      newHead = 3.next = 4; 3.next = null
Output:     4 -> 5 -> 1 -> 2 -> 3 -> null
```

Linking the original tail `5` to `1` eliminates the need to maintain separate references to both the prefix and suffix during traversal. Stopping at node `3` separates the list into the rotated head `4 -> 5 -> 1 -> 2 -> 3` with zero node allocations.

## Complexity

**Time.** One full traversal to find the length and tail, followed by at most $n - 1$ steps to reach the new tail:

$$
T(n) = O(n)
$$

**Space.** Only a constant number of integer counters and node pointers are maintained:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Rotate Array:** Performs the equivalent cyclic shift on contiguous memory using three in-place sub-array reversals in $O(n)$ time and $O(1)$ space.
- **Importance of modular reduction:** Because $k$ may exceed $n$ by several orders of magnitude, omitting `k % length` causes redundant traversals around the ring. Computing the remainder reduces the cut walk to strictly fewer than $n$ steps regardless of how large $k$ is.
