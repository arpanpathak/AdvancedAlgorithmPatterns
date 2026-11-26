# Chapter 4: Linked Lists

<img class="plate" src="../art/ch04-plate.svg" alt="Chapter 04 cover plate">

> **Source:** `src/main/kotlin/linkedlist/`
>
> **Central Principle:** Linked list algorithms rely on disciplined pointer manipulation. Most problems in this family reduce to a small set of primitives: sentinel nodes, two-pointer traversals, and recursive or iterative link reversal.
>
> **Prerequisites:** Familiarity with a singly linked `ListNode` containing a value field (`val`) and a successor reference (`next`).

## Problems at a Glance

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 4.1 | Reverse Linked List | recursion + iteration | $O(n)$ | [→](reverse-linked-list.md) |
| 4.2 | Linked List Cycle | Floyd's tortoise & hare | $O(n)$ | [→](linked-list-cycle.md) |
| 4.3 | Merge Two Sorted Lists | dummy node + two pointers | $O(n+m)$ | [→](merge-two-sorted-lists.md) |
| 4.4 | Remove Nth Node From End | dummy node + offset pointers | $O(n)$ | [→](remove-nth-node-from-end.md) |
| 4.5 | Linked List Cycle II | Floyd's with entry-point math | $O(n)$ | [→](linked-list-cycle-ii.md) |
| 4.6 | Find The Duplicate Number | Floyd on an implicit graph | $O(n)$ | [→](find-the-duplicate-number.md) |
| 4.7 | Add Two Numbers | digit-wise carry | $O(n)$ | [→](add-two-numbers.md) |
| 4.8 | Middle Of The Linked List | slow-fast pointers | $O(n)$ | [→](middle-of-the-linked-list.md) |
| 4.9 | Palindrome Linked List | middle + reverse + compare | $O(n)$ | [→](palindrome-linked-list.md) |
| 4.10 | Copy List With Random Pointer | node-map deep copy | $O(n)$ | [→](copy-list-with-random-pointer.md) |
| 4.11 | Swap Nodes In Pairs | dummy-head rewire | $O(n)$ | [→](swap-nodes-in-pairs.md) |
| 4.12 | Reverse Nodes In K Groups | block reversal | $O(n)$ | [→](reverse-nodes-in-k-groups.md) |
| 4.13 | Insert Into A Sorted Circular List | circular boundary insert | $O(n)$ | [→](insert-into-a-sorted-circular-linked-list.md) |
| 4.14 | Maximum Twin Sum | middle + reverse + pair | $O(n)$ | [→](maximum-twin-sum.md) |
| 4.15 | Odd Even Linked List | dual-thread relink | $O(n)$ | [→](odd-even-linked-list.md) |
| 4.16 | Rotate List | circularize + cut | $O(n)$ | [→](rotate-list.md) |
| 4.17 | Intersection Of Two Linked Lists | two-pointer switch | $O(n+m)$ | [→](intersection-of-two-linked-lists.md) |
| 4.18 | Delete Middle Node | fast/slow with prev | $O(n)$ | [→](delete-middle-node-of-linked-list.md) |

## Additional Implementations in `linkedlist/`

The [`src/main/kotlin/linkedlist/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/linkedlist/) directory contains over twenty additional solutions, including Merge K Sorted Lists (heap and iterative variants) and supplementary pointer-manipulation exercises. Core problems are cataloged in the table above; remaining implementations reside in the repository source tree.
