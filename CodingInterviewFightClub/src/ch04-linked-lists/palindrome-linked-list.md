# 4.9 Palindrome Linked List

> **Source:** [`src/main/kotlin/linkedlist/PalindromeLinkedList.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/PalindromeLinkedList.kt)
> **Pattern:** Middle-finding, in-place reversal, and half comparison · **Core page**

## The Problem

Given the head of a singly linked list, return `true` if the sequence of node values forms a palindrome (reads identically forward and backward), and `false` otherwise. The algorithm must run in $O(n)$ time and $O(1)$ auxiliary space.

- **Constraints:** $1 \le n \le 10^5$.

## Examples

**Example 1:**
- **Input:** `head = [1, 2, 2, 1]`
- **Output:** `true`
- **Explanation:** Reading the node values from head to tail gives `[1, 2, 2, 1]`, and reading them in reverse order also gives `[1, 2, 2, 1]`. Both mirrored pairs match (`1 == 1` at indices `0, 3` and `2 == 2` at indices `1, 2`), so the list is a palindrome.

**Example 2:**
- **Input:** `head = [1, 2]`
- **Output:** `false`
- **Explanation:** Reading forward gives `[1, 2]`, whereas reading backward gives `[2, 1]`. Because the mirrored pair at indices `0` and `1` differs (`1 != 2`), the function returns `false`.

<figure>
<img src="../figures/ch04_palindrome_linked_list.svg" alt="Palindrome Linked List diagram"/>
</figure>

## Intuition: Halving, Reversing, and Synchronized Comparison

Consider checking whether `1 -> 2 -> 2 -> 1` or `1 -> 2 -> 3 -> 2 -> 1` reads identically forward and backward without allocating extra memory. Because a singly linked list has no `prev` pointers, walking inward from the tail is impossible as given. However, reversing the back half `[2, 1]` in place turns it into `1 -> 2`, folding the list so two forward pointers can compare `1 == 1` and `2 == 2` in lockstep (leaving the unpaired center node `3` untouched on odd-length lists).

Formally, a list of length $n$ is a palindrome if and only if its first $\lfloor n / 2 \rfloor$ values match its last $\lfloor n / 2 \rfloor$ values in reverse order. A baseline that copies node values into an array or pushes the first half onto a stack runs in $O(n)$ time, but it allocates $O(n)$ auxiliary memory and fails the strict $O(1)$-space constraint.

The optimal algorithm composes three fundamental linked-list primitives: locating the **first** midpoint via slow-and-fast pointers ([4.8](middle-of-the-linked-list.md)), reversing the sublist starting at `slow.next` in place ([4.1](reverse-linked-list.md)), and comparing `firstHalf` against `secondHalf` node by node:

```kotlin
var slow = head; var fast = head
while (fast?.next != null && fast.next?.next != null) {
    slow = slow?.next; fast = fast.next?.next
}                                   // slow = middle (first middle for even)
var secondHalf = reverseList(slow?.next)
var firstHalf = head
while (secondHalf != null) {
    if (firstHalf?.`val` != secondHalf.`val`) return false
    firstHalf = firstHalf?.next
    secondHalf = secondHalf.next
}
return true
```

**Exact half-length invariant.** Guarding the midpoint loop with `fast?.next != null && fast.next?.next != null` stops `slow` at 0-based index $\lfloor (n - 1) / 2 \rfloor$ (index `1` for $n = 4$, index `2` for $n = 5$): the exact center for odd $n$, and the first middle node for even $n$. Consequently, the suffix starting at `slow.next` always contains exactly $\lfloor n / 2 \rfloor$ nodes. Letting $i$ denote the 0-based offset from `head`, iterating while `secondHalf != null` physically compares every mirrored pair $(i, n - 1 - i)$ for $0 \le i < \lfloor n / 2 \rfloor$ and terminates before touching the unpaired center node when $n$ is odd.

<div class="callout keyidea">
<span class="label">Key idea</span>

Reversing the second half in place converts backward tail-to-center traversal into forward pointer traversal. Stopping `slow` at the first midpoint guarantees that `reverseList(slow.next)` has length $\lfloor n / 2 \rfloor$, unifying odd and even list lengths in one comparison loop with $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Input Mutation and Restoration</span>

Reversing `slow.next` mutates the input list in place. In production systems or concurrent readers where callers expect the input list to remain unchanged after a read-only predicate, save the reversed head (`secondHalf`) and restore the original links with `slow.next = reverseList(secondHalf)` before returning the boolean verdict.

</div>

### State Progression

Tracing `head = [1, 2, 3, 2, 1]` ($n = 5$, odd length):

| Phase | Pointer / Sublist State | Observation |
| :--- | :--- | :--- |
| 1. Midpoint (`fast.next.next`) | `slow = 3` (idx 2), `fast = 1` (idx 4) | `slow.next` starts suffix `[2, 1]` ($\lfloor 5/2 \rfloor = 2$ nodes) |
| 2. Reverse `slow.next` | `secondHalf = 1 -> 2 -> null` | Reversed suffix has length $2$ |
| 3. Compare step 1 | `firstHalf = 1`, `temp = 1` | `1 == 1` (match) |
| 3. Compare step 2 | `firstHalf = 2`, `temp = 2` | `2 == 2` (match) |
| 3. Exit | `temp == null` | Unpaired center `3` skipped -> return `true` |

Achieving $O(1)$ auxiliary space distinguishes this method from array-based or stack-based palindrome checks such as [9.11](../ch09-strings/valid-palindrome.md), which require $O(n)$ extra memory.

## Approach 1: Auxiliary Array or Stack ($O(n)$ Space)

Copying all node values into a contiguous array (or pushing the first half onto an explicit stack) and applying a symmetric two-pointer comparison runs in $O(n)$ time, but violates the $O(1)$ auxiliary space constraint because it allocates $O(n)$ memory proportional to the list length.

## Approach 2: In-Place Middle-Find, Reversal, and Comparison (Optimal)

```kotlin
class PalindromeLinkedList {
    /**
     * @param head list head
     * @return     true iff the list reads the same forward and backward
     */
    fun isPalindrome(head: ListNode?): Boolean {
        if (head?.next == null) return true

        var slow = head
        var fast = head

        // Step 1: find the middle (first middle for even lengths)
        while (fast?.next != null && fast.next?.next != null) {
            slow = slow?.next
            fast = fast.next?.next
        }

        // Step 2: reverse the second half
        var secondHalf = reverseList(slow?.next)
        var firstHalf = head

        // Step 3: compare both halves
        var temp = secondHalf
        while (temp != null) {
            if (firstHalf?.`val` != temp.`val`) return false
            firstHalf = firstHalf?.next
            temp = temp.next
        }
        return true
    }

    private fun reverseList(head: ListNode?): ListNode? {
        var prev: ListNode? = null
        var curr = head
        while (curr != null) {
            val next = curr.next
            curr.next = prev
            prev = curr
            curr = next
        }
        return prev
    }
}
```

```java
public class PalindromeLinkedList {
    /**
     * @param head list head
     * @return     true iff the list reads the same forward and backward
     */
    public boolean isPalindrome(ListNode head) {
        if (head == null || head.next == null) return true;

        ListNode slow = head, fast = head;                 // step 1: middle

        while (fast.next != null && fast.next.next != null) {
            slow = slow.next;
            fast = fast.next.next;
        }

        ListNode second = reverse(slow.next);              // step 2: reverse second half
        ListNode first = head;                             // step 3: compare

        while (second != null) {
            if (first.val != second.val) return false;
            first = first.next;
            second = second.next;
        }

        return true;
    }

    private ListNode reverse(ListNode head) {
        ListNode prev = null;

        while (head != null) {
            ListNode next = head.next;
            head.next = prev;
            prev = head;
            head = next;
        }

        return prev;
    }
}
```

```cpp
class PalindromeLinkedList {
    ListNode* reverse(ListNode* head) {
        ListNode* prev = nullptr;

        while (head) {
            ListNode* next = head->next;
            head->next = prev;
            prev = head;
            head = next;
        }

        return prev;
    }

public:
    /**
     * @param head list head
     * @return     true iff the list reads the same forward and backward
     */
    bool isPalindrome(ListNode* head) {
        if (!head || !head->next) return true;

        ListNode* slow = head, *fast = head;               // step 1: middle

        while (fast->next && fast->next->next) {
            slow = slow->next;
            fast = fast->next->next;
        }

        ListNode* second = reverse(slow->next);            // step 2: reverse second half
        ListNode* first = head;                            // step 3: compare

        while (second) {
            if (first->val != second->val) return false;
            first = first->next;
            second = second->next;
        }

        return true;
    }
};
```

```python
def is_palindrome(head: Optional["ListNode"]) -> bool:
    """
    @param head: list head
    @return:     true iff the list reads the same forward and backward
    """
    if not head or not head.next:
        return True

    slow = fast = head                       # step 1: middle (first middle for even)

    while fast.next and fast.next.next:
        slow = slow.next
        fast = fast.next.next

    prev = None                              # step 2: reverse the second half
    curr = slow.next

    while curr:
        nxt = curr.next
        curr.next = prev
        prev = curr
        curr = nxt

    while prev:                              # step 3: compare halves
        if head.val != prev.val:
            return False
        head = head.next
        prev = prev.next

    return True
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

    fn reverse(&mut self, mut head: Option<NodeIndex>) -> Option<NodeIndex> {
        let mut prev = None;

        while let Some(curr) = head {
            let next = self.nodes[curr].next;
            self.nodes[curr].next = prev;
            prev = Some(curr);
            head = next;
        }

        prev
    }

    fn is_palindrome(&mut self, head: Option<NodeIndex>) -> bool {
        let Some(h) = head else { return true };
        if self.nodes[h].next.is_none() {
            return true;
        }

        // Step 1: locate the first middle node
        let mut slow = head;
        let mut fast = head;

        while let Some(f) = fast {
            let Some(f1) = self.nodes[f].next else { break };
            let Some(f2) = self.nodes[f1].next else { break };
            slow = slow.and_then(|s| self.nodes[s].next);
            fast = Some(f2);
        }

        // Step 2: reverse the second half starting at slow.next
        let second_start = slow.and_then(|s| self.nodes[s].next);
        let mut second = self.reverse(second_start);
        let mut first = head;

        // Step 3: compare both halves
        while let (Some(a), Some(b)) = (first, second) {
            if self.nodes[a].val != self.nodes[b].val {
                return false;
            }
            first = self.nodes[a].next;
            second = self.nodes[b].next;
        }

        true
    }
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @return     true iff the list reads the same forward and backward
    pub fn is_palindrome(mut head: Option<Box<ListNode>>) -> bool {
        let mut len = 0;
        let mut curr = head.as_ref();

        while let Some(node) = curr {
            len += 1;
            curr = node.next.as_ref();
        }
        if len <= 1 {
            return true;
        }

        // Split after the first ceil(len / 2) nodes in place
        let mut split = &mut head;

        for _ in 0..((len + 1) / 2) {
            split = &mut split.as_mut().unwrap().next;
        }
        let mut second = split.take();

        // Reverse the second half in place
        let mut prev = None;

        while let Some(mut node) = second {
            let next = node.next.take();
            node.next = prev;
            prev = Some(node);
            second = next;
        }

        // Compare the first half against the reversed second half
        let mut first = head.as_ref();
        let mut rev = prev.as_ref();

        while let (Some(a), Some(b)) = (first, rev) {
            if a.val != b.val {
                return false;
            }
            first = a.next.as_ref();
            rev = b.next.as_ref();
        }

        true
    }
}
```

## Dry Run

**Input:** `head = [1,2,2,1]`.

```
middle: slow=1, fast=1 -> slow=2, fast=2 -> slow=2 (first middle), fast=3... 
        fast.next?.next: at node 2 (index 1), fast.next=2 (index 2), fast.next.next=1 (index 3)
        -> move: slow=2 (index 1), fast=1 (index 3).  fast.next == null -> stop.
        slow = node 2 (index 1).  secondHalf starts at slow.next = node 2 (index 2).

reverse [2,1] -> [1,2].  secondHalf = 1 -> 2.
compare: firstHalf 1 == 1 ✓;  firstHalf 2 == 2 ✓.  secondHalf exhausted -> true ✓

Input: [1,2]: middle slow=1, fast.next.next == null -> stop.  secondHalf = reverse([2]) = 2.
compare: firstHalf 1 != 2 -> false ✓
```

The `fast.next != null && fast.next.next != null` stopping condition aligns the two halves: for `[1,2,2,1]`, the reversed second half `[1,2]` has length $2$ and matches the prefix `[1,2]` node by node. Reversing `secondHalf` again and reattaching it to `slow.next` restores the original list structure when callers expect non-destructive validation.

## Complexity

**Time.** Finding the midpoint, reversing the second half, and comparing both halves each traverse at most $n / 2$ nodes, resulting in linear total time:

$$
T(n) = O(n)
$$

**Space.** All pointer updates occur in place using a constant number of auxiliary pointer variables:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Middle of the Linked List ([4.8](middle-of-the-linked-list.md)):** Isolates the slow-and-fast midpoint search used as the first phase of this algorithm.
- **Reverse Linked List ([4.1](reverse-linked-list.md)):** Provides the in-place pointer reversal subroutine applied to the second half.
- **Valid Palindrome ([9.11](../ch09-strings/valid-palindrome.md)):** Solves the analogous symmetry test on contiguous random-access arrays where two indices can converge directly from both ends.
- **Reversing the second half rather than the entire list:** Reversing the entire list in place would destroy the original forward traversal order needed for comparison. Reversing starting at `slow.next` preserves the first half intact while making the suffix traversable from tail to center, and stopping on `fast.next != null && fast.next.next != null` guarantees that both halves align for odd and even list lengths alike.
