# 7.11 Merge K Sorted Lists

> **Source:** [`src/main/kotlin/linkedlist/MergeKSortedListHeap.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/MergeKSortedListHeap.kt) (heap) · [`MergeKSortedList.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/MergeKSortedList.kt) (divide & conquer, **top-down**) · [`MergeKSortedListIterative.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/MergeKSortedListIterative.kt) (divide & conquer, **bottom-up**)
> **Pattern:** k-way heap merge / divide & conquer · **Core page**

## The Problem

Given an array `lists` of `k` singly linked lists, where each individual linked list is already sorted in **non-decreasing (ascending)** order, merge all `k` linked lists into one sorted singly linked list and return its head node. The `lists` array may be empty (`k = 0`), and individual entries in `lists` may be `null` (empty lists); if no nodes exist across all input lists, return `null`. Duplicate values within or across lists must all be preserved in the merged output.

- Constraints: $0 \le k \le 10^4$; $0 \le \text{lists}[i].\text{length} \le 500$; $-10^4 \le \text{node.val} \le 10^4$; total number of nodes across all lists $N \le 10^4$.

## Examples

**Example 1:**
```
Input:  lists = [[1, 4, 5], [1, 3, 4], [2, 6]]
Output: [1, 1, 2, 3, 4, 4, 5, 6]
```
**Explanation:** The three input lists represent `1 -> 4 -> 5`, `1 -> 3 -> 4`, and `2 -> 6` (`8` nodes in total). Merging all nodes in non-decreasing order while preserving duplicate values `1` and `4` produces the single linked list `1 -> 1 -> 2 -> 3 -> 4 -> 4 -> 5 -> 6`.

**Example 2:**
```
Input:  lists = [[], [-3, 0, 5], [], [-3, 2]]
Output: [-3, -3, 0, 2, 5]
```
**Explanation:** Empty (`null`) lists contribute no nodes and are skipped. Merging the two non-empty sorted lists `-3 -> 0 -> 5` and `-3 -> 2` yields `-3 -> -3 -> 0 -> 2 -> 5`. If all entries are empty (`lists = []` or `[[]]`), the output is `null` (`[]`).

<figure>
<img src="../figures/ch07_merge_k_sorted_lists.svg" alt="Merge K Sorted Lists diagram"/>
</figure>

## Intuition: Maintaining a Min-Heap Over k Active Frontiers

Consider `lists = [[1,4,5], [1,3,4], [2,6]]` ($k = 3$ sorted lists). Because each list is already sorted in non-decreasing order, the smallest unmerged node anywhere in the input must be one of the three current head nodes: `1` (from `L0`), `1` (from `L1`), or `2` (from `L2`). Placing only those `3` active fronts into a min-heap immediately surfaces `1` from `L0`; appending `1` to the output and pushing `L0`'s next node `4` into the heap keeps the frontier at size `3` (`[1(L1), 2(L2), 4(L0)]`) until every list drains.

More generally, let $k$ be the number of input lists and $N$ be the total number of nodes across all lists. Merging $k$ sorted linked lists generalizes the two-list merge of [Chapter 4](../ch04-linked-lists/pattern-primer.md) from two active fronts to $k$ active fronts. Two direct baselines fail to scale as $k$ grows: scanning all $k$ active heads linearly at each output position requires $O(N \cdot k)$ comparisons across $N$ total nodes, and merging lists sequentially one by one (`(((L0 + L1) + L2) + ...)`) re-traverses earlier nodes up to $k - 1$ times, also degrading to $O(N \cdot k)$.

Storing only the $k$ active heads in a **min-heap** exposes the global minimum in $O(1)$ time and replaces it with its successor in $O(\log k)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Bounded k-way frontier invariant:** At every iteration, the min-heap contains exactly one node from each non-exhausted input list, so its size never exceeds $k$. Physically, `pq.poll()` extracts the globally smallest node `smallest`, appends it to `current.next`, and pushes `smallest.next` (when non-null) back into `pq` in $O(\log k)$ time. Across $N$ total nodes, total work is strictly $O(N \log k)$ with $O(k)$ auxiliary space.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Empty input lists (`null` entries in `lists`) must be filtered before heap insertion so null references never enter the priority queue. In languages whose heap compares tuples or custom structs (such as Python's `heapq` or Rust's `BinaryHeap`), equal node values require either a tie-breaker index `(node.val, list_idx, node)` or an explicit `Ord` implementation so the runtime never attempts to compare unorderable node pointers directly.

</div>

Tracing the min-heap frontier on `lists = [[1,4,5], [1,3,4], [2,6]]` demonstrates how the heap size stays bounded by $k = 3$ throughout the merge:

| Step | Popped Node | Pushed Successor | Heap Frontier After | Merged Output Prefix |
| :---: | :---: | :---: | :--- | :--- |
| Init | None | `1(L0), 1(L1), 2(L2)` | `[1(L0), 1(L1), 2(L2)]` | `[]` |
| 1 | `1(L0)` | `4(L0)` | `[1(L1), 2(L2), 4(L0)]` | `[1]` |
| 2 | `1(L1)` | `3(L1)` | `[2(L2), 3(L1), 4(L0)]` | `[1, 1]` |
| 3 | `2(L2)` | `6(L2)` | `[3(L1), 4(L0), 6(L2)]` | `[1, 1, 2]` |
| 4 | `3(L1)` | `4(L1)` | `[4(L0), 4(L1), 6(L2)]` | `[1, 1, 2, 3]` |
| 5..8 | `4, 4, 5, 6` | `5(L0)`, then none | `[]` | `[1, 1, 2, 3, 4, 4, 5, 6]` |

<figure>
<img src="../figures/ch07_merge_k_sorted_lists_trace.svg" alt="Merge K Sorted Lists K-Way Min-Heap Frontier Trace"/>
</figure>

```kotlin
val pq = PriorityQueue<ListNode>(compareBy { it.`val` })
for (list in lists) list?.let { pq.offer(it) }

val dummy = ListNode(0)
var current = dummy

while (pq.isNotEmpty()) {
    val smallest = pq.poll()
    current.next = smallest
    current = smallest

    smallest.next?.let { pq.offer(it) }     // refill with the popped list's next
}
return dummy.next
```

Refilling the heap with the popped node's successor uses the same priority-queue discipline introduced in [7.1](top-k-frequent-elements.md), while an alternative divide-and-conquer pairwise merge achieves the same $O(N \log k)$ bound with $O(1)$ extra heap space (bottom-up).

## Approach 1: Sequential Pairwise Merge ($O(n \cdot k)$ Baseline)

Merging `lists[0]` with `lists[1]`, then merging the accumulated result with `lists[2]`, and continuing sequentially through `lists[k - 1]` causes the intermediate result to grow at every step. Consequently, the number of comparisons grows linearly with the step index:

- Merging `L0 + L1` produces a list of size `s0 + s1`.
- Merging `(L0 + L1) + L2` produces a list of size `s0 + s1 + s2`.
- Merging `(L0 + L1 + L2) + L3` continues to re-traverse all earlier nodes.

When every list has length $s$, step $j$ merges an accumulated list of size $j \cdot s$ with a list of size $s$, performing approximately $(j + 1) \cdot s$ comparisons. Summing over $j = 1, \dots, k - 1$ yields:

```
total ≈ s·(2 + 3 + … + k)  ≈  s·k²/2  =  O(n·k)      (since n = k·s)
```

For a concrete comparison, consider $1000$ lists containing $1$ node each. Sequential pairwise merging performs roughly $1 + 2 + 3 + \dots + 999 \approx 499{,}500$ comparisons. Divide and conquer performs roughly $10 \times 1000 = 10{,}000$ comparisons across $\lceil \log_2 1000 \rceil = 10$ levels of the merge tree, where each node is compared once per level. This $50\times$ gap scales linearly with $k$ because the asymptotic factor improves from $k$ to $\log k$.

## Approach 2: Min-Heap Merge (Optimal)

```kotlin
import java.util.*

class MergeKSortedListHeap {
    /**
     * @param lists k sorted linked lists
     * @return      merged sorted list
     */
    fun mergeKLists(lists: Array<ListNode?>): ListNode? {
        val dummy = ListNode(0)
        var current = dummy
        val pq = PriorityQueue<ListNode>(compareBy { it.`val` })

        for (list in lists) list?.let { pq.offer(it) }

        while (pq.isNotEmpty()) {
            val smallest = pq.poll()
            current.next = smallest
            current = smallest

            smallest.next?.let { pq.offer(it) }
        }
        return dummy.next
    }
}
```

```java
import java.util.*;

public class MergeKSortedLists {
    /**
     * @param lists k sorted linked lists
     * @return      merged sorted list
     */
    public ListNode mergeKLists(ListNode[] lists) {
        PriorityQueue<ListNode> pq = new PriorityQueue<>((a, b) -> a.val - b.val);

        for (ListNode list : lists) if (list != null) pq.offer(list);

        ListNode dummy = new ListNode(0);
        ListNode cur = dummy;

        while (!pq.isEmpty()) {
            ListNode smallest = pq.poll();
            cur.next = smallest;
            cur = smallest;

            if (smallest.next != null) pq.offer(smallest.next);
        }

        return dummy.next;
    }
}
```

```cpp
#include <queue>
#include <vector>

class MergeKSortedLists {
    struct Cmp {
        bool operator()(ListNode* a, ListNode* b) { return a->val > b->val; }
    };

public:
    /**
     * @param lists k sorted linked lists
     * @return      merged sorted list
     */
    ListNode* mergeKLists(std::vector<ListNode*>& lists) {
        std::priority_queue<ListNode*, std::vector<ListNode*>, Cmp> pq;

        for (ListNode* list : lists) if (list) pq.push(list);

        ListNode dummy(0);
        ListNode* cur = &dummy;

        while (!pq.empty()) {
            ListNode* smallest = pq.top(); pq.pop();
            cur->next = smallest;
            cur = smallest;

            if (smallest->next) pq.push(smallest->next);
        }

        return dummy.next;
    }
};
```

```python
import heapq

def merge_k_lists(lists: list[Optional["ListNode"]]) -> Optional["ListNode"]:
    """
    @param lists: k sorted linked lists
    @return:      merged sorted list
    """
    heap = [(head.val, i, head) for i, head in enumerate(lists) if head]
    heapq.heapify(heap)

    dummy = ListNode(0)
    cur = dummy

    while heap:
        _, i, node = heapq.heappop(heap)
        cur.next = node
        cur = node

        if node.next:
            heapq.heappush(heap, (node.next.val, i, node.next))

    return dummy.next
```

```rust
// Idiomatic Rust (Arena / Simplified)
use std::cmp::Reverse;
use std::collections::BinaryHeap;

type NodeIndex = usize;

struct Node {
    val: i32,
    next: Option<NodeIndex>,
}

struct ListArena {
    nodes: Vec<Node>,
}

impl ListArena {
    /// Merges k sorted lists represented by head indices inside a contiguous arena.
    pub fn merge_k_lists(&mut self, heads: &[Option<NodeIndex>]) -> Option<NodeIndex> {
        let mut heap: BinaryHeap<Reverse<(i32, NodeIndex)>> = BinaryHeap::new();

        for &head in heads {
            if let Some(idx) = head {
                heap.push(Reverse((self.nodes[idx].val, idx)));
            }
        }

        let mut merged_head: Option<NodeIndex> = None;
        let mut tail: Option<NodeIndex> = None;

        while let Some(Reverse((_, idx))) = heap.pop() {
            if let Some(next_idx) = self.nodes[idx].next {
                heap.push(Reverse((self.nodes[next_idx].val, next_idx)));
            }
            self.nodes[idx].next = None;

            match tail {
                Some(t) => self.nodes[t].next = Some(idx),
                None => merged_head = Some(idx),
            }
            tail = Some(idx);
        }

        merged_head
    }
}
```

```rust
// LeetCode Rust Signature
use std::cmp::Ordering;
use std::collections::BinaryHeap;

impl PartialOrd for ListNode {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for ListNode {
    fn cmp(&self, other: &Self) -> Ordering {
        other.val.cmp(&self.val)
    }
}

impl PartialEq for ListNode {
    fn eq(&self, other: &Self) -> bool {
        self.val == other.val
    }
}

impl Eq for ListNode {}

impl Solution {
    /// @param lists k sorted linked lists
    /// @return      merged sorted list
    pub fn merge_k_lists(lists: Vec<Option<Box<ListNode>>>) -> Option<Box<ListNode>> {
        let mut heap: BinaryHeap<Box<ListNode>> = BinaryHeap::new();

        for list in lists.into_iter().flatten() {
            heap.push(list);
        }

        let mut dummy = Box::new(ListNode::new(0));
        let mut cur = &mut dummy;

        while let Some(mut smallest) = heap.pop() {
            if let Some(next) = smallest.next.take() {
                heap.push(next);
            }
            cur.next = Some(smallest);
            if let Some(ref mut next_cur) = cur.next {
                cur = next_cur;
            }
        }
        dummy.next
    }
}
```

## Approach 3: Divide and Conquer, Top-Down (Recursive; `MergeKSortedList.kt`)

### Reducing k-Way Merging to Logarithmic Two-Way Merges

Whereas the heap algorithm compares all $k$ active fronts simultaneously, divide and conquer avoids priority-queue bookkeeping by repeatedly pairing lists through the standard two-list merge until a single sorted list remains. Structurally, this is merge sort operating on lists as atomic base units:

> `mergeKLists(lists) = mergeTwoLists( mergeKLists(left half), mergeKLists(right half) )`

The array of list heads is bisected at the midpoint, each half is merged recursively into a single sorted list, and the two resulting lists are combined with `mergeTwoLists`. Recursion terminates at a single list (which is already sorted by precondition) and unwinds through a balanced binary merge tree of height $\lceil \log_2 k \rceil$.

Halving is the exact mechanism that improves the complexity from $O(n \cdot k)$ to $O(n \log k)$. In sequential pairwise merging (Approach 1), nodes from the first list participate in $k - 1$ merge operations and are examined $O(k)$ times. In balanced divide and conquer, every node participates in at most one merge per level of the tree, bounding its total examinations by $\lceil \log_2 k \rceil$.

```kotlin
class MergeKSortedList {
    fun mergeTwoLists(list1: ListNode?, list2: ListNode?): ListNode? {
        val head = ListNode(0) // dummy node
        var ptr = head

        var ptr1 = list1
        var ptr2 = list2

        while (ptr1 != null && ptr2 != null) {
            if (ptr1.`val` < ptr2.`val`) {
                ptr.next = ListNode(ptr1.`val`)
                ptr1 = ptr1.next
            } else {
                ptr.next = ListNode(ptr2.`val`)
                ptr2 = ptr2.next
            }
            ptr = ptr.next!!
        }

        ptr.next = ptr1 ?: ptr2

        return head.next
    }

    fun mergeKLists(lists: Array<ListNode?>): ListNode? {
        if (lists.isEmpty())
            return null

        fun merge(start: Int, end: Int): ListNode? {
            if (start == end)
                return lists[start]                     // one list left: already sorted
            val mid = start + (end - start) / 2
            val left = merge(start, mid)                // sorted merge of the left half
            val right = merge(mid + 1, end)             // sorted merge of the right half

            return mergeTwoLists(left, right)           // combine the two halves
        }

        return merge(0, lists.lastIndex)
    }
}
```

```python
def merge_two_lists(l1, l2):
    dummy = ListNode(0)
    cur = dummy

    while l1 and l2:
        if l1.val < l2.val:
            cur.next, l1 = l1, l1.next
        else:
            cur.next, l2 = l2, l2.next
        cur = cur.next
    cur.next = l1 or l2
    return dummy.next

def merge_k_lists(lists):
    def merge(lo, hi):
        if lo == hi:            # single list -> already sorted
            return lists[lo]
        mid = (lo + hi) // 2
        return merge_two_lists(merge(lo, mid), merge(mid + 1, hi))

    return merge(0, len(lists) - 1) if lists else None
```

```java
public class MergeKSortedLists {
    /**
     * @param lists k sorted linked lists
     * @return      merged sorted list (divide & conquer, top-down)
     */
    public ListNode mergeKLists(ListNode[] lists) {
        if (lists.length == 0) return null;
        return merge(lists, 0, lists.length - 1);
    }

    private ListNode merge(ListNode[] lists, int lo, int hi) {
        if (lo == hi) return lists[lo];                    // one list left
        int mid = lo + (hi - lo) / 2;
        return mergeTwoLists(merge(lists, lo, mid), merge(lists, mid + 1, hi));
    }

    private ListNode mergeTwoLists(ListNode a, ListNode b) {
        ListNode dummy = new ListNode(0), cur = dummy;

        while (a != null && b != null) {
            if (a.val < b.val) { cur.next = a; a = a.next; }
            else               { cur.next = b; b = b.next; }
            cur = cur.next;
        }
        cur.next = (a != null) ? a : b;
        return dummy.next;
    }
}
```

```cpp
class MergeKSortedLists {
public:
    /**
     * @param lists k sorted linked lists
     * @return      merged sorted list (divide & conquer, top-down)
     */
    ListNode* mergeKLists(std::vector<ListNode*>& lists) {
        if (lists.empty()) return nullptr;
        return merge(lists, 0, (int)lists.size() - 1);
    }

private:
    ListNode* merge(std::vector<ListNode*>& lists, int lo, int hi) {
        if (lo == hi) return lists[lo];
        int mid = lo + (hi - lo) / 2;
        return mergeTwoLists(merge(lists, lo, mid), merge(lists, mid + 1, hi));
    }

    ListNode* mergeTwoLists(ListNode* a, ListNode* b) {
        ListNode dummy(0);
        ListNode* cur = &dummy;

        while (a && b) {
            if (a->val < b->val) { cur->next = a; a = a->next; }
            else                 { cur->next = b; b = b->next; }
            cur = cur->next;
        }
        cur->next = a ? a : b;
        return dummy.next;
    }
};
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
    fn merge_two(
        &mut self,
        mut a: Option<NodeIndex>,
        mut b: Option<NodeIndex>,
    ) -> Option<NodeIndex> {
        let mut head: Option<NodeIndex> = None;
        let mut tail: Option<NodeIndex> = None;

        while let (Some(ia), Some(ib)) = (a, b) {
            let chosen = if self.nodes[ia].val < self.nodes[ib].val {
                a = self.nodes[ia].next;
                ia
            } else {
                b = self.nodes[ib].next;
                ib
            };
            self.nodes[chosen].next = None;
            match tail {
                Some(t) => self.nodes[t].next = Some(chosen),
                None => head = Some(chosen),
            }
            tail = Some(chosen);
        }

        let remaining = a.or(b);
        match tail {
            Some(t) => self.nodes[t].next = remaining,
            None => head = remaining,
        }

        head
    }

    fn merge_range(
        &mut self,
        heads: &[Option<NodeIndex>],
        lo: usize,
        hi: usize,
    ) -> Option<NodeIndex> {
        if lo == hi {
            return heads[lo];
        }
        let mid = lo + (hi - lo) / 2;
        let left = self.merge_range(heads, lo, mid);
        let right = self.merge_range(heads, mid + 1, hi);
        self.merge_two(left, right)
    }

    /// Merges k sorted lists using top-down divide and conquer in the arena.
    pub fn merge_k_lists(&mut self, heads: &[Option<NodeIndex>]) -> Option<NodeIndex> {
        if heads.is_empty() {
            return None;
        }
        self.merge_range(heads, 0, heads.len() - 1)
    }
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param lists k sorted linked lists
    /// @return      merged sorted list (divide & conquer, top-down)
    pub fn merge_k_lists(mut lists: Vec<Option<Box<ListNode>>>) -> Option<Box<ListNode>> {
        fn merge_two(
            mut a: Option<Box<ListNode>>,
            mut b: Option<Box<ListNode>>,
        ) -> Option<Box<ListNode>> {
            let mut dummy = Box::new(ListNode::new(0));
            let mut cur = &mut dummy;

            while let (Some(na), Some(nb)) = (a.as_ref(), b.as_ref()) {
                let mut chosen = if na.val < nb.val {
                    let mut node = a.take()?;
                    a = node.next.take();
                    node
                } else {
                    let mut node = b.take()?;
                    b = node.next.take();
                    node
                };
                chosen.next = None;
                cur.next = Some(chosen);
                if let Some(ref mut next_cur) = cur.next {
                    cur = next_cur;
                }
            }
            cur.next = a.or(b);
            dummy.next
        }

        fn merge(
            lists: &mut [Option<Box<ListNode>>],
            lo: usize,
            hi: usize,
        ) -> Option<Box<ListNode>> {
            if lo == hi {
                return lists[lo].take();
            }
            let mid = lo + (hi - lo) / 2;
            let left = merge(lists, lo, mid);
            let right = merge(lists, mid + 1, hi);
            merge_two(left, right)
        }

        if lists.is_empty() {
            None
        } else {
            let last = lists.len() - 1;
            merge(&mut lists, 0, last)
        }
    }
}
```

### Structural Walkthrough

The core primitive is `mergeTwoLists` (the two-pointer merge of [4.3](../ch04-linked-lists/merge-two-sorted-lists.md)), which uses a sentinel head, repeatedly links the smaller active front, and splices the non-empty tail via `ptr.next = ptr1 ?: ptr2` once either list is exhausted. All remaining code in the top-down implementation orchestrates this primitive over index ranges.

The base case `if (start == end) return lists[start]` terminates recursion on a singleton segment, which is already sorted by problem precondition. Computing the midpoint as `mid = start + (end - start) / 2` avoids signed integer overflow for large indices (following the binary-search convention of [1.0](../ch01-binary-search/pattern-primer.md)). Both recursive subproblems `left` and `right` resolve completely in post-order before `mergeTwoLists(left, right)` combines them, producing a balanced binary call tree with $k$ leaves. Finally, the entry point guards against an empty input array before invoking `merge(0, lists.lastIndex)`.

### Dry Run

**Input:** `lists = [[1,4,5],[1,3,4],[2,6]]`, so `k = 3`.

```
merge(0, 2)  ── mid = 1
├─ merge(0, 1) ── mid = 0
│  ├─ merge(0, 0) = [1,4,5]
│  └─ merge(1, 1) = [1,3,4]
│  └─ mergeTwoLists([1,4,5], [1,3,4]) = [1,1,3,4,4,5]
└─ merge(2, 2) = [2,6]
└─ mergeTwoLists([1,1,3,4,4,5], [2,6]) = [1,1,2,3,4,4,5,6]

Output: [1,1,2,3,4,4,5,6] ✓
```

The merge tree has height $\lceil \log_2 3 \rceil = 2$: every node participates in at most two merge operations rather than $k$, demonstrating the $O(\log k)$ factor directly.

### Correctness Proof (Top-Down)

**Lemma (Two-List Merge).** For any two sorted lists $A$ and $B$, `mergeTwoLists(A, B)` returns the sorted list containing the multiset union $A \cup B$.

*Proof by loop invariant.* After each iteration of the merge loop, the output chain from `dummy.next` to `ptr` is sorted, contains all elements consumed from $A$ and $B$ so far, and satisfies the property that every unconsumed element in $A$ and $B$ is greater than or equal to the value at `ptr`. Because both input lists are sorted, selecting the smaller of the two current heads chooses the minimum of all remaining elements, preserving sortedness and the invariant. When one list becomes empty, splicing the remaining tail preserves sortedness because every node in that tail is greater than or equal to the last appended node. Every element is appended once, establishing completeness. $\blacksquare$

**Theorem (Top-Down Correctness).** For every valid index range `lo <= hi`, `merge(lo, hi)` returns the sorted merge of `lists[lo..hi]`.

*Proof by strong induction on segment length* $m = \text{hi} - \text{lo} + 1$ (the number of lists in `lists[lo..hi]`).
For the base case $m = 1$, `merge(lo, lo)` returns `lists[lo]`, which is sorted by the problem specification. For the inductive step $m > 1$, both subsegments `lists[lo..mid]` and `lists[mid + 1..hi]` have strictly smaller length than $m$; by the induction hypothesis, `merge(lo, mid)` and `merge(mid + 1, hi)` return their respective sorted merges. Applying the Two-List Merge Lemma establishes that `mergeTwoLists` produces the sorted merge of `lists[lo..hi]`. Evaluating at `lo = 0, hi = k - 1` yields the sorted merge of all $k$ lists. Physically, halving $m$ at each call ensures that every node passes through at most $\lceil \log_2 k \rceil$ calls to `mergeTwoLists`. $\blacksquare$

## Approach 4: Divide and Conquer, Bottom-Up (Iterative; `MergeKSortedListIterative.kt`)

### Eliminating the Recursion Stack via Interval Doubling

Whereas top-down divide and conquer traverses the merge tree depth-first using a recursion stack, bottom-up divide and conquer constructs the exact same binary merge tree level by level from the leaves upward via **interval doubling**:

> Round 1 merges adjacent pairs `(0, 1), (2, 3), (4, 5), ...` into `lists[0], lists[2], lists[4], ...`. Round 2 merges `(0, 2), (4, 6), ...`, where `lists[0]` already holds the merged result of original lists 0 and 1, and `lists[2]` holds the merged result of 2 and 3. After $\lceil \log_2 k \rceil$ rounds, `lists[0]` contains the complete merged list.

Each round doubles the span of original lists represented at each active slot. Traversing the tree breadth-first in place eliminates the $O(\log k)$ call stack and requires $O(1)$ auxiliary space beyond the input array.

```kotlin
class MergeKSortedListIterative {
    fun mergeKLists(lists: Array<ListNode?>): ListNode? {
        if (lists.isEmpty()) return null

        var interval = 1
        val n = lists.size
        while (interval < n) {
            for (i in 0 until n - interval step interval * 2) {
                lists[i] = mergeTwoLists(lists[i], lists[i + interval])
            }
            interval *= 2
        }

        return lists[0]
    }

    fun mergeTwoLists(list1: ListNode?, list2: ListNode?): ListNode? {
        val head = ListNode(0) // Dummy node
        var ptr = head

        var ptr1 = list1
        var ptr2 = list2

        while (ptr1 != null && ptr2 != null) {
            if (ptr1.`val` < ptr2.`val`) {
                ptr.next = ptr1
                ptr1 = ptr1.next
            } else {
                ptr.next = ptr2
                ptr2 = ptr2.next
            }
            ptr = ptr.next!!
        }

        ptr.next = ptr1 ?: ptr2

        return head.next
    }
}
```

```python
def merge_k_lists(lists):
    if not lists:
        return None
    interval = 1
    n = len(lists)

    while interval < n:
        for i in range(0, n - interval, interval * 2):
            lists[i] = merge_two_lists(lists[i], lists[i + interval])
        interval *= 2

    return lists[0]
```

```java
public class MergeKSortedListsIterative {
    /**
     * @param lists k sorted linked lists
     * @return      merged sorted list (divide & conquer, bottom-up)
     */
    public ListNode mergeKLists(ListNode[] lists) {
        if (lists.length == 0) return null;

        int interval = 1;

        while (interval < lists.length) {
            for (int i = 0; i < lists.length - interval; i += interval * 2) {
                lists[i] = mergeTwoLists(lists[i], lists[i + interval]);
            }
            interval *= 2;
        }

        return lists[0];
    }

    private ListNode mergeTwoLists(ListNode a, ListNode b) {
        ListNode dummy = new ListNode(0), cur = dummy;

        while (a != null && b != null) {
            if (a.val < b.val) { cur.next = a; a = a.next; }
            else               { cur.next = b; b = b.next; }
            cur = cur.next;
        }
        cur.next = (a != null) ? a : b;
        return dummy.next;
    }
}
```

```cpp
class MergeKSortedListsIterative {
public:
    /**
     * @param lists k sorted linked lists
     * @return      merged sorted list (divide & conquer, bottom-up)
     */
    ListNode* mergeKLists(std::vector<ListNode*>& lists) {
        if (lists.empty()) return nullptr;

        int interval = 1;

        while (interval < (int)lists.size()) {
            for (int i = 0; i < (int)lists.size() - interval; i += interval * 2) {
                lists[i] = mergeTwoLists(lists[i], lists[i + interval]);
            }
            interval *= 2;
        }

        return lists[0];
    }

private:
    ListNode* mergeTwoLists(ListNode* a, ListNode* b) {
        ListNode dummy(0);
        ListNode* cur = &dummy;

        while (a && b) {
            if (a->val < b->val) { cur->next = a; a = a->next; }
            else                 { cur->next = b; b = b->next; }
            cur = cur->next;
        }
        cur->next = a ? a : b;
        return dummy.next;
    }
};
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
    fn merge_two(
        &mut self,
        mut a: Option<NodeIndex>,
        mut b: Option<NodeIndex>,
    ) -> Option<NodeIndex> {
        let mut head: Option<NodeIndex> = None;
        let mut tail: Option<NodeIndex> = None;

        while let (Some(ia), Some(ib)) = (a, b) {
            let chosen = if self.nodes[ia].val < self.nodes[ib].val {
                a = self.nodes[ia].next;
                ia
            } else {
                b = self.nodes[ib].next;
                ib
            };
            self.nodes[chosen].next = None;
            match tail {
                Some(t) => self.nodes[t].next = Some(chosen),
                None => head = Some(chosen),
            }
            tail = Some(chosen);
        }

        let remaining = a.or(b);
        match tail {
            Some(t) => self.nodes[t].next = remaining,
            None => head = remaining,
        }

        head
    }

    /// Merges k sorted lists in place using bottom-up interval doubling.
    pub fn merge_k_lists(&mut self, heads: &mut [Option<NodeIndex>]) -> Option<NodeIndex> {
        if heads.is_empty() {
            return None;
        }
        let n = heads.len();
        let mut interval = 1;

        while interval < n {
            let mut i = 0;

            while i + interval < n {
                heads[i] = self.merge_two(heads[i], heads[i + interval]);
                i += interval * 2;
            }
            interval *= 2;
        }
        heads[0]
    }
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param lists k sorted linked lists
    /// @return      merged sorted list (divide & conquer, bottom-up)
    pub fn merge_k_lists(mut lists: Vec<Option<Box<ListNode>>>) -> Option<Box<ListNode>> {
        if lists.is_empty() {
            return None;
        }

        fn merge_two(
            mut a: Option<Box<ListNode>>,
            mut b: Option<Box<ListNode>>,
        ) -> Option<Box<ListNode>> {
            let mut dummy = Box::new(ListNode::new(0));
            let mut cur = &mut dummy;

            while let (Some(na), Some(nb)) = (a.as_ref(), b.as_ref()) {
                let mut chosen = if na.val < nb.val {
                    let mut node = a.take()?;
                    a = node.next.take();
                    node
                } else {
                    let mut node = b.take()?;
                    b = node.next.take();
                    node
                };
                chosen.next = None;
                cur.next = Some(chosen);
                if let Some(ref mut next_cur) = cur.next {
                    cur = next_cur;
                }
            }
            cur.next = a.or(b);
            dummy.next
        }

        let mut interval = 1;
        let n = lists.len();

        while interval < n {
            let mut i = 0;

            while i + interval < n {
                let right = lists[i + interval].take();
                let left = lists[i].take();
                lists[i] = merge_two(left, right);
                i += interval * 2;
            }
            interval *= 2;
        }
        lists[0].take()
    }
}
```

### Structural Walkthrough

In the iterative loop, `interval` denotes the span of original lists represented by each active block at the start of the current round. Beginning with `interval = 1`, adjacent original lists are merged; with `interval = 2`, pairs of two-list merges are combined, and doubling continues while `interval < n`. The inner loop advances `i` by `interval * 2`, visiting the exact starting indices `0, 2 * interval, 4 * interval, ...` of each pair, while the guard `i < n - interval` guarantees that `lists[i + interval]` is a valid partner within bounds. Every merge folds its pair into the lower index via `lists[i] = mergeTwoLists(lists[i], lists[i + interval])`, making `lists[i]` the sorted merge of original lists `i .. i + 2 * interval - 1`. Slots that are not multiples of `2 * interval` are never read again in subsequent rounds, ensuring safe in-place reuse. Once `interval >= n`, the span starting at index `0` covers all original lists, and `lists[0]` holds the complete result (with a single-list input bypassing the loop altogether).

### Index Arithmetic of Interval Doubling

The three loop parameters (`interval`, `i + interval`, and `interval * 2`) follow directly from viewing each round as folding pairs of adjacent contiguous blocks from left to right:

```kotlin
var interval = 1
while (interval < n) {
    for (i in 0 until n - interval step interval * 2) {
        lists[i] = mergeTwoLists(lists[i], lists[i + interval])
    }
    interval *= 2
}
```

Three invariants govern the index progression across rounds. First, `interval` equals the block size (measured in original lists) at the start of the round: round 1 operates on 1-list blocks, round 2 on 2-list blocks, and round 3 on 4-list blocks, so `interval *= 2` records the doubling of block span. Second, `i` marks the start of the left block in each pair, and the stride is `interval * 2` because each merge consumes two adjacent blocks (`i .. i + interval - 1` and `i + interval .. i + 2 * interval - 1`), placing the next pair `2 * interval` indices to the right. Third, the loop guard `i < n - interval` verifies that block `i` has a valid right partner at `i + interval`. Whenever `i + interval >= n`, the trailing block has no partner in the current round and carries forward unmodified until a later round pairs it with a preceding block (or, at index `0`, it becomes the final answer).

**Worked trace for 6 lists:** `L0=[1,5], L1=[2,6], L2=[3,7], L3=[4,8], L4=[9], L5=[10]` ($n = 6$):

```
Round 1, interval = 1   (each block = 1 original list; pairs: (0,1) (2,3) (4,5))
  i = 0: lists[0] = merge([1,5], [2,6])      = [1,2,5,6]
  i = 2: lists[2] = merge([3,7], [4,8])      = [3,4,7,8]
  i = 4: lists[4] = merge([9],   [10])       = [9,10]
  array: [ [1,2,5,6]  ✗  [3,4,7,8]  ✗  [9,10]  ✗ ]     (✗ = stale, never read again)
         indices     0    1      2    3    4    5

Round 2, interval = 2   (each block = 2 originals; pairs: (0,2))
  i = 0: lists[0] = merge(lists[0]=[1,2,5,6], lists[2]=[3,4,7,8]) = [1,2,3,4,5,6,7,8]
  array: [ [1..8]  ✗  ✗  ✗  [9,10]  ✗ ]
  (i = 4 is skipped: 4 >= 6 - 2, so block 4 has no partner at index 6)

Round 3, interval = 4   (each block = 4 originals; pairs: (0,4))
  i = 0: lists[0] = merge([1..8], lists[4]=[9,10]) = [1,2,3,4,5,6,7,8,9,10]

Round 4: interval = 8 >= 6 → exit.  Return lists[0] ✓
```

Three structural properties stand out in this trace. In any round with `interval = d`, the written indices are precisely the multiples `0, 2d, 4d, ...`, while all other indices hold stale references that are never accessed again. Furthermore, the trailing block `lists[4] = [9, 10]` passes untouched through round 2 (because `4 >= 6 - 2`) and automatically becomes the right partner of `lists[0]` in round 3, handling non-power-of-two counts without special-case branching. Finally, because every merge writes into the lower index `i` rather than `i + interval`, no live block is overwritten before being consumed. The resulting pairing sequence `(0,1)(2,3)(4,5) -> (0,2) -> (0,4)` evaluates the exact same merge tree as top-down recursion, flattened into breadth-first order without a call stack.

### Dry Run

**Input:** `lists = [[1,4,5],[1,3,4],[2,6]]`, so `n = 3`.

```
interval = 1:
  i = 0: lists[0] = merge([1,4,5], [1,3,4]) = [1,1,3,4,4,5]
  i = 2: lists[2] = merge([2,6], null)      = [2,6]
interval = 2:
  i = 0: lists[0] = merge([1,1,3,4,4,5], [2,6]) = [1,1,2,3,4,4,5,6]
interval = 4: 4 < 3? no -> exit.

Output: lists[0] = [1,1,2,3,4,4,5,6] ✓
```

Even when $k = 3$ differs from a power of two, the bound `n - interval` naturally preserves the unpaired block `lists[2]` until round 2 merges it into `lists[0]`.

### Correctness Proof (Bottom-Up)

**Loop Invariant.** Let $n$ be the number of input lists and let $d = \text{interval}$ denote the current block span (measured in original lists) at the start of a round. For every index `i` that is a multiple of `d` (and in particular every multiple of `2d`), `lists[i]` holds the sorted merge of the original lists in the range `i .. min(n - 1, i + d - 1)`.

For the base case $d = 1$, every index `i` holds the original `lists[i]`, which is the sorted merge of the singleton range `i .. i`. For the inductive step, during the round with `interval = d`, each write position `i` (a multiple of `2d`) merges `lists[i]` (the sorted merge of `i .. i + d - 1` by the invariant) with `lists[i + d]` (the sorted merge of `i + d .. min(n - 1, i + 2d - 1)` by the invariant, since `i + d` is a multiple of `d`). By the Two-List Merge Lemma, the assignment `lists[i] = mergeTwoLists(lists[i], lists[i + interval])` stores the sorted merge of `i .. min(n - 1, i + 2d - 1)` back into slot `i`. Any trailing multiple `i` of `2d` with `i + d >= n` already satisfies `min(n - 1, i + d - 1) = n - 1 = min(n - 1, i + 2d - 1)`, so leaving it unmodified preserves the invariant for `interval = 2d`. $\blacksquare$

**Termination and Conclusion.** Because `interval` doubles in each round, after $\lceil \log_2 n \rceil$ rounds `interval >= n` and the outer loop terminates. Applying the loop invariant at `i = 0` guarantees that `lists[0]` holds the sorted merge of `0 .. n - 1`, which is the complete answer. $\blacksquare$

## Asymptotic Comparison: Divide and Conquer vs. Sequential Pairwise Merging

All three optimal algorithms (min-heap, top-down divide and conquer, and bottom-up divide and conquer) run in $O(n \log k)$ time, whereas sequential pairwise merging requires $O(n \cdot k)$ time. Counting the number of merge operations experienced by a single node exposes the exact source of this separation.

Assume $k$ lists of equal length $s$, so that the total node count is $n = k \cdot s$, and track the first node of list $1$. Under **sequential pairwise merging**, step 1 merges list 1 with list 2, step 2 merges the accumulated result with list 3, and so on across $k - 1$ steps. Every node in list 1 is examined $k - 1$ times, and summing the work across all $k - 1$ merges gives:

$$
\text{seq} \;=\; \underset{\text{step 1}}{\underbrace{2s}} + \underset{\text{step 2}}{\underbrace{3s}} + \cdots + \underset{\text{step k−1}}{\underbrace{ks}} \;\approx\; \frac{s\,k^2}{2} \;=\; O(nk)
$$

Physically, this quadratic sum reflects the pointer loop re-walking the entire growing prefix list from start to finish on every newly added list.

Under **divide and conquer** (either top-down or bottom-up), every node participates in one merge at level 1, one merge at level 2, and so forth up a balanced tree of height $\lceil \log_2 k \rceil$. Every node is therefore examined at most $\lceil \log_2 k \rceil$ times regardless of which list it originated from:

$$
\text{dc} \;=\; n \cdot \lceil \log_2 k \rceil \;=\; O(n \log k)
$$

Physically, each doubling round (or recursion level) touches every node once across disjoint pairs of lists, capping the total pointer visits per node at $\lceil \log_2 k \rceil$.

For $k = 1000$ single-node lists, sequential merging performs roughly $499{,}500$ comparisons whereas divide and conquer performs roughly $10{,}000$ comparisons. Halving reduces the dependence on $k$ from linear to logarithmic, delivering an asymptotic speedup that widens linearly as $k$ grows.

## Dry Run (Min-Heap Merge)

**Input:** `lists = [[1,4,5],[1,3,4],[2,6]]`.

```
heap: (1, l1), (1, l2), (2, l3)
pop 1 (l1): append.  push l1.next = 4.  heap: (1,l2), (2,l3), (4,l1)
pop 1 (l2): append.  push l2.next = 3.  heap: (2,l3), (3,l2), (4,l1)
pop 2 (l3): append.  push l3.next = 6.  heap: (3,l2), (4,l1), (6,l3)
pop 3 (l2): append.  push l2.next = 4.  heap: (4,l1), (4,l2), (6,l3)
pop 4 (l1): append.  push l1.next = 5.  heap: (4,l2), (5,l1), (6,l3)
pop 4 (l2): append.  no next.
pop 5 (l1): append.  pop 6 (l3): append.

Output: 1 -> 1 -> 2 -> 3 -> 4 -> 4 -> 5 -> 6 ✓
```

At every step, the min-heap maintains one frontier node per non-empty list. Each pop-and-refill cycle advances the merged output by one node in $O(\log k)$ time, yielding $O(n \log k)$ total work across all $n$ nodes.

## Complexity

All four approaches are summarized below, where $n$ is the total number of nodes and $k$ is the number of input lists:

| Approach | Time | Extra Space | Notes |
|---|---|---|---|
| 1. Sequential pairwise | $O(nk)$ | $O(1)$ | Early nodes are re-examined $O(k)$ times |
| 2. Heap merge | $O(n \log k)$ | $O(k)$ | One pop and push per node; heap holds at most $k$ heads |
| 3. Divide and conquer (top-down) | $O(n \log k)$ | $O(\log k)$ (call stack) | Balanced recursion tree of height $\lceil \log_2 k \rceil$ |
| 4. Divide and conquer (bottom-up) | $O(n \log k)$ | $O(1)$ | In-place interval doubling with no heap or recursion stack |

All three optimal algorithms attain $O(n \log k)$ time because each node traverses $\lceil \log_2 k \rceil$ logical levels of comparison, whether realized via a binary heap (Approach 2), a recursive merge tree (Approach 3), or iterative interval doubling (Approach 4). In practice, divide and conquer frequently exhibits lower constant factors because two-way pointer comparisons avoid heap sift-down overhead.

$$
T(n, k) = O(n \log k), \qquad S(n, k) = O(k) \text{ (heap) / } O(\log k) \text{ (top-down) / } O(1) \text{ (bottom-up)}
$$

## Variants and Follow-Ups

**Merge Two Sorted Lists** ([4.3](../ch04-linked-lists/merge-two-sorted-lists.md)) is the $k = 2$ base case that supplies the `mergeTwoLists` building block for Approaches 3 and 4. **Kth Smallest Element in a Sorted Matrix** (`matrix/`) applies the identical $k$-way min-heap frontier to sorted matrix rows rather than linked lists. In systems engineering, **external merge sort** relies directly on bottom-up interval doubling (or $k$-way heap merging over buffered disk runs) when datasets exceed main memory capacity, merging runs of size $B$, $2B$, $4B$, and so forth across disk passes.

Several architectural questions arise frequently in technical interviews. When comparing heaps against divide and conquer, the min-heap ($O(k)$ space) generalizes cleanly to streaming or generator-backed iterators, top-down divide and conquer ($O(\log k)$ stack) avoids heap bookkeeping, and bottom-up divide and conquer ($O(1)$ extra space) is optimal when $k$ is large and the input array may be mutated in place. In-place mutation in `MergeKSortedListIterative.kt` is safe because each write position `i` merges two completed spans into a strictly lower index, ensuring that no unread partner is overwritten before consumption. Finally, the worst-case recursion depth of top-down divide and conquer is strictly $\lceil \log_2 k \rceil$, independent of individual list lengths; by contrast, a linear recursion of the form `merge(lists[0], mergeKLists(rest))` has depth $k$ and degrades to the $O(nk)$ sequential pairwise baseline.
