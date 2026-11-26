# 4.0 Pattern Primer: Pointer Manipulation

Linked list algorithms require careful pointer invariants and reduce to five fundamental techniques. Mastering these five primitives provides a systematic basis for solving most singly and doubly linked list problems.

<figure>
<img src="../figures/ch04_pattern_primer.svg" alt="Pattern Primer diagram"/>
</figure>

<div class="callout keyidea">
<span class="label">Key idea</span>

A linked list provides $O(1)$ local pointer rewiring at the cost of $O(n)$ positional access. Sentinel nodes eliminate head-boundary branches, while synchronized multi-pointer traversals recover structural positions (middle, $k$-th from end, cycle entry) in a single pass and $O(1)$ auxiliary space.

</div>

<div class="callout warn">
<span class="label">Pointer Safety and Ownership Invariant</span>

Every pointer mutation must preserve reachability of the unprocessed suffix before overwriting a `next` reference. In singly linked lists, losing the sole reference to a successor leaks the remaining chain; in cyclic lists, loop guards must terminate on reference equality or `fast != null && fast.next != null` to prevent infinite loops and null dereferences.

</div>

## Structural Trade-Offs and Primitive Selection

Because linked-list nodes reside at non-contiguous heap addresses, algorithms that rely on array indexing (such as copying values into an auxiliary buffer or scanning repeatedly from `head`) either waste $O(n)$ auxiliary memory or degrade to $O(n^2)$ time. The five primitives below replace random access with local pointer invariants that hold across every iteration:

| Primitive | Core Structural Invariant | Time / Aux Space | Representative Problems |
| :--- | :--- | :--- | :--- |
| Sentinel (Dummy) Node | Every real node, including `head`, has a non-null predecessor | $O(n)$ / $O(1)$ | [4.3](merge-two-sorted-lists.md), [4.4](remove-nth-node-from-end.md), [4.11](swap-nodes-in-pairs.md) |
| Fast and Slow Pointers | `fast` advances at $2\times$ speed of `slow`, yielding midpoint or cycle collision | $O(n)$ / $O(1)$ | [4.2](linked-list-cycle.md), [4.5](linked-list-cycle-ii.md), [4.8](middle-of-the-linked-list.md) |
| Three-Pointer Reversal | `prev` heads reversed prefix; `cur` heads unreversed suffix | $O(n)$ / $O(1)$ | [4.1](reverse-linked-list.md), [4.9](palindrome-linked-list.md), [4.12](reverse-nodes-in-k-groups.md) |
| Fixed-Offset Window | Leading pointer stays exactly $k$ hops ahead of trailing pointer | $O(n)$ / $O(1)$ | [4.4](remove-nth-node-from-end.md), [4.16](rotate-list.md) |
| Compare-and-Advance Merge | Minimum remaining element resides at one of the two current heads | $O(n + m)$ / $O(1)$ | [4.3](merge-two-sorted-lists.md) |

## Primitive 1: The Sentinel (Dummy) Node

When an operation may alter the head of the list (deletion, insertion, or merging), allocate a temporary sentinel node preceding `head`:

```
dummy -> head
result = dummy
... modify nodes starting from dummy.next ...
return dummy.next
```

The sentinel node eliminates special-case branches for an empty list or a deleted head, because every real node has a valid predecessor. This technique is applied in [4.3](merge-two-sorted-lists.md) and [4.4](remove-nth-node-from-end.md).

## Primitive 2: Fast and Slow Pointers (Tortoise and Hare)

Advance `slow` by one step and `fast` by two steps per iteration:

- **Cycle detection:** The pointers meet if and only if a cycle exists ([4.2](linked-list-cycle.md)).
- **Middle node:** When `fast` reaches the end of the list, `slow` references the middle node ([4.8](middle-of-the-linked-list.md)).
- **Entry point of a cycle:** After a collision, resetting one pointer to `head` and advancing both at unit speed locates the cycle start ([4.5](linked-list-cycle-ii.md)).

## Primitive 3: Recursive and Iterative Link Reversal

To reverse a list recursively, descend to the tail first and redirect links while unwinding the call stack:

```
reverse(head):
    if head.next is null: return head
    newHead = reverse(head.next)
    head.next.next = head      # redirect successor to current node
    head.next = null           # terminate current node as tail
    return newHead
```

Recursion defers pointer updates until the subproblem returns. The iterative counterpart ([4.1](reverse-linked-list.md)) performs the identical rewiring in a loop using a `prev` pointer, preserving the same semantics in $O(1)$ auxiliary space.

## Primitive 4: Two-Pointer Fixed Offset

For problems that locate the $k$-th node from the end or rotate a list by $k$ positions, advance a leading pointer by $k$ steps, then advance both pointers in lockstep. When the leading pointer reaches the end, the trailing pointer rests at the target node without requiring a separate length pass or backtracking ([4.4](remove-nth-node-from-end.md)).

## Primitive 5: Compare-and-Advance Merge

To merge two sorted lists, compare the two current heads, append the smaller node to a result tail, and advance that list. Because both inputs are sorted, the minimum remaining element is always at one of the two heads, yielding $O(1)$ work per node with no rescanning ([4.3](merge-two-sorted-lists.md)). This primitive underlies Merge K Sorted Lists and linked-list merge sort.

## Complexity Characteristics

Each primitive above runs in $O(n)$ time with $O(1)$ auxiliary space, except recursive reversal, which requires $O(n)$ call-stack space. Unlike contiguous arrays, linked lists do not support $O(1)$ random access; finding the middle or the $k$-th element from the end therefore requires $O(n)$ traversal rather than $O(1)$ index arithmetic.
