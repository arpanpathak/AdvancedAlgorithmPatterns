# 4.14 Maximum Twin Sum Of A Linked List

> **Source:** [`src/main/kotlin/linkedlist/MaximumTwinSumOfALinkedList.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/MaximumTwinSumOfALinkedList.kt)
> **Pattern:** Middle-finding, in-place reversal, and paired traversal · **Core page**

## The Problem

Given the head of a singly linked list of even length $n$, the twin of the node at $0$-indexed position $i$ (for $0 \le i < n / 2$) is defined as the node at position $n - 1 - i$. The twin sum of a pair is the sum of the values of a node and its twin. Return the maximum twin sum over all $n / 2$ pairs in the list.

- **Constraints:** $n$ is even, with $2 \le n \le 10^5$.

## Examples

**Example 1:**
- **Input:** `head = [5, 4, 2, 1]`
- **Output:** `6`
- **Explanation:** The list has even length $n = 4$, forming $n / 2 = 2$ twin pairs: node `0` (`5`) pairs with node `3` (`1`) for a twin sum of $5 + 1 = 6$, and node `1` (`4`) pairs with node `2` (`2`) for a twin sum of $4 + 2 = 6$. The maximum over $\{6, 6\}$ is `6`.

**Example 2:**
- **Input:** `head = [4, 2, 2, 3]`
- **Output:** `7`
- **Explanation:** With $n = 4$, node `0` (`4`) pairs with node `3` (`3`) for a twin sum of $4 + 3 = 7$, and node `1` (`2`) pairs with node `2` (`2`) for a twin sum of $2 + 2 = 4$. The maximum over $\{7, 4\}$ is `7`.

<figure>
<img src="../figures/ch04_maximum_twin_sum.svg" alt="Maximum Twin Sum of a Linked List diagram"/>
</figure>

## Intuition: Folding the List with Middle, Reversal, and Paired Traversal

Consider `head = [5, 4, 2, 1]` ($n = 4$), whose two twin pairs are `(5, 1)` (sum `6`) and `(4, 2)` (sum `6`). Because a singly linked list has no backward links, node `5` cannot jump directly to node `1`. Reversing the second half `[2, 1]` in place into `1 -> 2` folds the list so `5` aligns with `1` and `4` aligns with `2`, allowing two forward pointers (`first` and `second`) to evaluate every twin sum in one pass without an auxiliary array.

A baseline that copies all $n$ node values into an array or pushes the first half onto a stack computes `max(arr[i] + arr[n - 1 - i])` in $O(n)$ time, but it allocates $O(n)$ auxiliary memory. To reach $O(1)$ auxiliary space, the algorithm composes three primitives: locating the midpoint via slow-and-fast pointers ([4.8](middle-of-the-linked-list.md)), reversing the second half in place ([4.1](reverse-linked-list.md)), and walking both halves in lockstep to track the maximum sum, mirroring the structure of [4.9](palindrome-linked-list.md):

```kotlin
val middle = findMiddle(head)     // first middle
val reversed = reverse(middle)    // second half, reversed
var maxSum = 0
var first = head
var second = reversed

while (second != null) {
    maxSum = maxOf(maxSum, first!!.`val` + second.`val`)
    first = first.next
    second = second.next
}
return maxSum
```

**Index-alignment invariant.** Let $m = n / 2$ be the number of twin pairs in the even-length list ($n = 2m$), and let $i \in [0, m - 1]$ denote the 0-based offset from `head`. Reversing the suffix starting at index $m$ (or starting at `middle` when `findMiddle` stops at index $m - 1$, which places index $m - 1$ at the tail of the reversed chain) places original node $n - 1 - i$ at offset $i$ from `reversed`. Physically, advancing `first` and `second` together by one hop per iteration visits every twin pair $(i, n - 1 - i)$ in a single linear sweep using $O(1)$ auxiliary memory.

<div class="callout keyidea">
<span class="label">Key idea</span>

Reversing the back half of an even-length linked list aligns position $n - 1 - i$ at offset $i$ from the reversed head. A single synchronized scan over the front and reversed back halves computes the maximum twin sum in $O(n)$ time and $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Midpoint Boundary and Extra Center Iteration</span>

In the Kotlin reference implementation, `findMiddle` stops at the first middle (index $m - 1$) and reverses from `middle`, so `reversed` has $m + 1$ nodes ending at `middle` (whose `next` is `null`); when `second` reaches `middle` on step $m$, `first` has also reached `middle` via the original unsevered link, evaluating `middle.val + middle.val` only if `middle` is included. In Java, C++, Python, and Rust, starting reversal at `slow` (second middle, index $m$, via `fast != null && fast.next != null`) gives exactly $m$ nodes in `reversed` and evaluates strictly the $m$ valid twin pairs.

</div>

### State Progression

Tracing `head = [5, 4, 2, 1]` ($n = 4$, twin pairs `(5, 1)` and `(4, 2)`):

| Phase / Step | `first` | `second` | Twin Sum | `maxSum` |
| :--- | :--- | :--- | :--- | :--- |
| Split & Reverse | `5 -> 4 -> ...` | `1 -> 2 -> ...` | `-` | `0` |
| Pair $i = 0$ | `5` (idx 0) | `1` (orig idx 3) | `5 + 1 = 6` | `6` |
| Pair $i = 1$ | `4` (idx 1) | `2` (orig idx 2) | `4 + 2 = 6` | `6` |
| Exit | `-` | `null` | `-` | Return `6` |

## Approach 1: Copying Values to an Array ($O(n)$ Space)

Traversing the list once to copy all node values into a contiguous array permits random-access pairing of index $i$ with index $n - 1 - i$ for $0 \le i < n / 2$. Although this strategy runs in $O(n)$ time and leaves the input list unmodified, it allocates $O(n)$ auxiliary memory rather than operating in place.

## Approach 2: In-Place Second-Half Reversal (Optimal)

```kotlin
class MaximumTwinSumOfALinkedList {
    /**
     * @param head list head
     * @return     max twin sum
     */
    fun pairSum(head: ListNode?): Int {
        val middle = findMiddle(head)
        val reversed = reverse(middle)

        var maxSum = 0
        var first = head
        var second = reversed

        while (second != null) {
            maxSum = maxOf(maxSum, first!!.`val` + second.`val`)
            first = first.next
            second = second.next
        }
        return maxSum
    }

    private fun findMiddle(head: ListNode?): ListNode? {
        var slow = head
        var fast = head
        while (fast?.next != null && fast.next?.next != null) {
            slow = slow?.next
            fast = fast.next?.next
        }
        return slow
    }

    private fun reverse(head: ListNode?): ListNode? {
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
public class MaximumTwinSumOfALinkedList {
    /**
     * @param head list head
     * @return     max twin sum
     */
    public int pairSum(ListNode head) {
        ListNode slow = head, fast = head;

        while (fast.next != null && fast.next.next != null) { slow = slow.next; fast = fast.next.next; }

        ListNode prev = null, cur = slow.next;

        while (cur != null) { ListNode next = cur.next; cur.next = prev; prev = cur; cur = next; }

        int best = 0;
        ListNode first = head, second = prev;

        while (second != null) {
            best = Math.max(best, first.val + second.val);
            first = first.next;
            second = second.next;
        }

        return best;
    }
}
```

```cpp
class MaximumTwinSumOfALinkedList {
public:
    /**
     * @param head list head
     * @return     max twin sum
     */
    int pairSum(ListNode* head) {
        ListNode* slow = head, *fast = head;

        while (fast->next && fast->next->next) { slow = slow->next; fast = fast->next->next; }

        ListNode* prev = nullptr, *cur = slow->next;

        while (cur) { ListNode* next = cur->next; cur->next = prev; prev = cur; cur = next; }

        int best = 0;
        ListNode* first = head;
        ListNode* second = prev;

        while (second) {
            best = std::max(best, first->val + second->val);
            first = first->next;
            second = second->next;
        }

        return best;
    }
};
```

```python
def pair_sum(head: Optional["ListNode"]) -> int:
    """
    @param head: list head
    @return:     max twin sum
    """
    slow = fast = head

    while fast.next and fast.next.next:
        slow = slow.next
        fast = fast.next.next

    prev, cur = None, slow.next

    while cur:
        nxt = cur.next
        cur.next = prev
        prev, cur = cur, nxt

    best = 0
    first, second = head, prev

    while second:
        best = max(best, first.val + second.val)
        first = first.next
        second = second.next

    return best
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

    fn pair_sum(&mut self, head: Option<NodeIndex>) -> i32 {
        let mut slow = head;
        let mut fast = head;

        while let Some(f) = fast {
            let Some(f1) = self.nodes[f].next else { break };
            let Some(f2) = self.nodes[f1].next else { break };
            slow = slow.and_then(|s| self.nodes[s].next);
            fast = Some(f2);
        }

        let second_start = slow.and_then(|s| self.nodes[s].next);
        let mut second = self.reverse(second_start);
        let mut first = head;
        let mut best = 0;

        while let (Some(a), Some(b)) = (first, second) {
            best = best.max(self.nodes[a].val + self.nodes[b].val);
            first = self.nodes[a].next;
            second = self.nodes[b].next;
        }

        best
    }
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @return     max twin sum
    pub fn pair_sum(mut head: Option<Box<ListNode>>) -> i32 {
        let mut len = 0;
        let mut curr = head.as_ref();

        while let Some(node) = curr {
            len += 1;
            curr = node.next.as_ref();
        }

        // Split the list at the midpoint in place without cloning nodes
        let mut split = &mut head;

        for _ in 0..(len / 2) {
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

        let mut best = 0;
        let mut first = head.as_ref();
        let mut rev = prev.as_ref();

        while let (Some(a), Some(b)) = (first, rev) {
            best = best.max(a.val + b.val);
            first = a.next.as_ref();
            rev = b.next.as_ref();
        }

        best
    }
}
```

## Dry Run

**Input:** `head = [5,4,2,1]`.

```
middle: slow stops at node 4 (index 1).  reverse [2,1] -> [1,2].
paired walk: 5+1 = 6.  4+2 = 6.  best = 6 ✓
Input: [4,2,2,3]: 4+3 = 7.  2+2 = 4.  best = 7 ✓
```

For `[5,4,2,1]`, `slow` terminates at index $1$ (value `4`), so `slow.next` points to `[2,1]`. Reversing this second half yields `[1,2]`, and the paired scan evaluates $5 + 1 = 6$ and $4 + 2 = 6$, returning $6$. For `[4,2,2,3]`, reversing `[2,3]` produces `[3,2]`, yielding twin sums $4 + 3 = 7$ and $2 + 2 = 4$, for a maximum of $7$.

## Complexity

**Time.** Locating the midpoint takes $O(n / 2)$ steps, reversing the second half takes $O(n / 2)$ steps, and scanning the paired halves takes $O(n / 2)$ steps, yielding linear total work:

$$
T(n) = O(n)
$$

**Space.** Pointer manipulation modifies node links in place using a constant number of local variables:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Palindrome Linked List ([4.9](palindrome-linked-list.md)):** Uses the exact same midpoint-and-reversal decomposition, checking equality across paired nodes rather than maximizing their sum.
- **Reversing from `slow.next` rather than `slow`:** When the slow-and-fast loop terminates on `fast.next != null && fast.next.next != null`, `slow` rests on the last node of the first half (index $n / 2 - 1$). Reversing starting at `slow.next` isolates the exact $n / 2$ nodes of the second half while leaving the first half intact for the paired traversal.
- **Restoring the original list:** If callers require the input list to remain structurally unchanged, reversing the second half a second time and reattaching it to `slow.next` restores the original pointer topology in $O(n)$ time and $O(1)$ auxiliary space.
