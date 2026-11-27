# 4.3 Merge Two Sorted Lists

> **Source:** [`src/main/kotlin/linkedlist/MergeTwoSortedLIst.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/MergeTwoSortedLIst.kt)
> **Pattern:** Sentinel node with compare-and-advance merge · **Core page**

## The Problem

Given the heads of two singly linked lists whose node values are sorted in non-decreasing order, merge the two lists into a single sorted linked list by splicing together the nodes of the original lists, and return the head of the merged list.

- **Constraints:** $0 \le n, m \le 50$, where both input lists are sorted in ascending order.

## Examples

**Example 1:**
- **Input:** `list1 = [1, 2, 4]`, `list2 = [1, 3, 4]`
- **Output:** `[1, 1, 2, 3, 4, 4]`
- **Explanation:** Comparing the two active heads step by step splices `1` (from `list1`), `1` (from `list2`), `2` (from `list1`), `3` (from `list2`), and `4` (from `list1`). Once `list1` is exhausted, the remaining node `4` of `list2` is attached directly to form `1 -> 1 -> 2 -> 3 -> 4 -> 4`.

**Example 2:**
- **Input:** `list1 = []`, `list2 = [0]`
- **Output:** `[0]`
- **Explanation:** Because `list1` is empty (`null`), the comparison loop performs zero iterations and the entire non-empty remainder `list2` (`[0]`) is attached directly after the sentinel node, returning `[0]`.

**Example 3:**
- **Input:** `list1 = []`, `list2 = []`
- **Output:** `[]`
- **Explanation:** Both input lists are empty (`null`), so no nodes are spliced and the returned head is `null`.

<figure>
<img src="../figures/ch04_merge_two_sorted_lists.svg" alt="Merge Two Sorted Lists diagram"/>
</figure>

## Intuition: Selecting the Smaller Head at Each Step

Consider merging `list1 = 1 -> 2 -> 4` and `list2 = 1 -> 3 -> 4`. Because both lists are already sorted in non-decreasing order, the smallest remaining value across all unmerged nodes must sit at the front of either `list1` or `list2`: initially `1` vs. `1` (append `list1`'s `1`), then `2` vs. `1` (append `list2`'s `1`), then `2` vs. `3` (append `2`), and so on. Once `list1` runs out after `4`, the remaining suffix `4` of `list2` is already sorted and greater than or equal to every merged node, so attaching it by a single pointer assignment finishes the merge immediately.

Let $n$ and $m$ denote the lengths of `list1` and `list2`. A baseline that copies both lists into an array, sorts or merges the array, and allocates fresh `ListNode` instances runs in $O(n + m)$ time (or $O((n + m) \log(n + m))$ if re-sorted) and wastes $O(n + m)$ heap space. Instead, comparing the two current heads (`a` and `b`), splicing the smaller node onto a running `tail` pointer, and advancing only that list's head implements the compare-and-advance merge pattern introduced in [4.0](pattern-primer.md). Allocating a sentinel (`dummy`) node before the loop ensures `tail` is always non-null, eliminating special-case branches for empty inputs or choosing the initial head.

<figure>
<img src="../figures/ch04_merge_two_sorted_lists_trace.svg" alt="Merge Two Sorted Lists sentinel-head splicing state progression diagram"/>
</figure>

**Loop invariant and $O(1)$ suffix attachment.** At the start of every iteration, the chain from `dummy.next` through `tail` is sorted in non-decreasing order, and every node remaining in `a` or `b` satisfies $\text{val} \ge \text{tail.val}$. Physically, each iteration appends the minimum of `a.val` and `b.val` onto `tail.next` and advances that single list pointer by one node. Once either `a` or `b` reaches `null`, assigning `tail.next = a ?: b` splices the entire non-empty remainder in $O(1)$ time without traversing its nodes.

<div class="callout keyidea">
<span class="label">Key idea</span>

Two sorted heads expose the exact global minimum of all remaining nodes in $O(1)$ time. Combining a sentinel `dummy` node with direct pointer splicing merges both lists in place using $O(1)$ auxiliary space, and attaching the non-empty tail by reference avoids iterating through residual elements.

</div>

<div class="callout warn">
<span class="label">Stability and Empty-List Boundary</span>

Using `<=` (`a.val <= b.val`) preserves relative stability by selecting from `list1` on ties. When both lists are empty, the `while` loop executes zero iterations, `tail.next` is set to `null`, and `dummy.next` returns `null` without any extra guard clauses.

</div>

### State Progression

Tracing `list1 = [1, 2, 4]` and `list2 = [1, 3, 4]` shows each splice and the final $O(1)$ tail attachment:

| Step | `a` (`list1`) | `b` (`list2`) | Comparison | Spliced Node | Merged Chain (`dummy.next`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `1` | `1` | `1 <= 1` | `1` (from `a`) | `1` |
| 2 | `2` | `1` | `2 > 1` | `1` (from `b`) | `1 -> 1` |
| 3 | `2` | `3` | `2 <= 3` | `2` (from `a`) | `1 -> 1 -> 2` |
| 4 | `4` | `3` | `4 > 3` | `3` (from `b`) | `1 -> 1 -> 2 -> 3` |
| 5 | `4` | `4` | `4 <= 4` | `4` (from `a`) | `1 -> 1 -> 2 -> 3 -> 4` |
| Exit | `null` | `4` | `a == null` | Attach `b` (`4`) | `1 -> 1 -> 2 -> 3 -> 4 -> 4` |

## Approach 1: Array Extraction and Reconstruction ($O(n + m)$ Space)

Copying both lists into contiguous arrays, running a standard two-pointer array merge, and allocating a new linked list from the merged array executes in $O(n + m)$ time. However, this approach consumes $O(n + m)$ auxiliary space and allocates $n + m$ new nodes, whereas direct pointer splicing achieves the identical ordering in $O(1)$ auxiliary space.

## Approach 2: Sentinel-Node Pointer Merge (Optimal)

```kotlin
/**
 * @param list1 head of the first sorted list
 * @param list2 head of the second sorted list
 * @return      head of the merged sorted list
 */
fun mergeTwoLists(list1: ListNode?, list2: ListNode?): ListNode? {
    val dummy = ListNode(0)        // sentinel: no head special cases
    var tail = dummy

    var a = list1
    var b = list2

    while (a != null && b != null) {
        if (a.`val` <= b.`val`) {
            tail.next = a          // take from list1
            a = a.next
        } else {
            tail.next = b          // take from list2
            b = b.next
        }
        tail = tail.next
    }

    tail.next = a ?: b             // append the remainder by reference
    return dummy.next
}
```

```java
public class MergeTwoSortedLists {
    /**
     * @param list1 head of the first sorted list
     * @param list2 head of the second sorted list
     * @return      head of the merged sorted list
     */
    public ListNode mergeTwoLists(ListNode list1, ListNode list2) {
        ListNode dummy = new ListNode(0), tail = dummy;

        while (list1 != null && list2 != null) {
            if (list1.val <= list2.val) {
                tail.next = list1;
                list1 = list1.next;
            } else {
                tail.next = list2;
                list2 = list2.next;
            }
            tail = tail.next;
        }
        tail.next = list1 != null ? list1 : list2;
        return dummy.next;
    }
}
```

```cpp
struct ListNode {
    int val;
    ListNode* next;
    ListNode(int x) : val(x), next(nullptr) {}
};

class MergeTwoSortedLists {
public:
    /**
     * @param list1 head of the first sorted list
     * @param list2 head of the second sorted list
     * @return      head of the merged sorted list
     */
    ListNode* mergeTwoLists(ListNode* list1, ListNode* list2) {
        ListNode dummy(0);
        ListNode* tail = &dummy;

        while (list1 && list2) {
            if (list1->val <= list2->val) {
                tail->next = list1;
                list1 = list1->next;
            } else {
                tail->next = list2;
                list2 = list2->next;
            }
            tail = tail->next;
        }
        tail->next = list1 ? list1 : list2;
        return dummy.next;
    }
};
```

```python
def merge_two_lists(list1: ListNode | None, list2: ListNode | None) -> ListNode | None:
    """
    @param list1: head of the first sorted list
    @param list2: head of the second sorted list
    @return:      head of the merged sorted list
    """
    dummy = tail = ListNode(0)          # sentinel: no head special cases

    while list1 and list2:
        if list1.val <= list2.val:
            tail.next = list1           # take from list1
            list1 = list1.next
        else:
            tail.next = list2           # take from list2
            list2 = list2.next
        tail = tail.next
    tail.next = list1 or list2          # append the remainder by reference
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
    fn new() -> Self {
        Self { nodes: Vec::new() }
    }

    fn alloc(&mut self, val: i32) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node { val, next: None });
        idx
    }

    fn merge_two_lists(
        &mut self,
        mut a: Option<NodeIndex>,
        mut b: Option<NodeIndex>,
    ) -> Option<NodeIndex> {
        let dummy = self.alloc(0);
        let mut tail = dummy;

        while let (Some(ia), Some(ib)) = (a, b) {
            if self.nodes[ia].val <= self.nodes[ib].val {
                self.nodes[tail].next = Some(ia);
                a = self.nodes[ia].next;
                tail = ia;
            } else {
                self.nodes[tail].next = Some(ib);
                b = self.nodes[ib].next;
                tail = ib;
            }
        }

        self.nodes[tail].next = a.or(b);
        self.nodes[dummy].next
    }
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param list1 head of the first sorted list
    /// @param list2 head of the second sorted list
    /// @return      head of the merged sorted list
    pub fn merge_two_lists(
        list1: Option<Box<ListNode>>,
        list2: Option<Box<ListNode>>,
    ) -> Option<Box<ListNode>> {
        let mut dummy = Box::new(ListNode::new(0));
        let mut tail = &mut dummy;

        let (mut a, mut b) = (list1, list2);

        while a.is_some() && b.is_some() {
            if a.as_ref().unwrap().val <= b.as_ref().unwrap().val {
                tail.next = a;
                a = tail.next.as_mut().unwrap().next.take();
            } else {
                tail.next = b;
                b = tail.next.as_mut().unwrap().next.take();
            }
            tail = tail.next.as_mut().unwrap();
        }
        tail.next = a.or(b);
        dummy.next
    }
}
```

In the boxed-node Rust implementation, calling `take()` detaches the remaining suffix before ownership moves into `tail.next`, preserving strict single-ownership guarantees while executing the identical pointer-splicing algorithm.

## Dry Run

**Input:** `list1 = 1 -> 2 -> 4`, `list2 = 1 -> 3 -> 4`

```
dummy -> null
a=1, b=1: 1 <= 1 -> take a's 1.  tail: dummy->1.  a=2
a=2, b=1: 2 <= 1? no -> take b's 1.  tail: ...->1.  b=3
a=2, b=3: 2 <= 3 -> take a's 2.  a=4
a=4, b=3: 4 <= 3? no -> take b's 3.  b=4
a=4, b=4: 4 <= 4 -> take a's 4.  a=null
b=4 remains -> tail.next = b (the 4)
Result: dummy.next = 1 -> 1 -> 2 -> 3 -> 4 -> 4 ✓
```

When two nodes hold equal keys (such as `1 <= 1`), the non-strict inequality selects the node from `list1` before `list2`. This tie-breaking convention preserves relative input ordering across equal elements, which guarantees merge stability when the routine serves as a subroutine inside merge sort.

## Complexity

**Time.** Each iteration of the loop advances either `a` or `b` by one node, so at most $n + m$ comparisons occur before one list is exhausted:

$$
T(n, m) = O(n + m)
$$

**Space.** Existing nodes are relinked in place and only a single sentinel node and constant pointer state are allocated:

$$
S(n, m) = O(1)
$$

## Variants and Follow-Ups

- **Merge $k$ Sorted Lists ([`src/main/kotlin/linkedlist/MergeKSortedList.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/MergeKSortedList.kt)):** Iteratively invoking two-way merge $k - 1$ times yields $O(k^2 n)$ time in the worst case, whereas a min-heap or divide-and-conquer pairwise merge reduces total time to $O(nk \log k)$.
- **Add Two Numbers ([4.7](add-two-numbers.md)):** Employs the same sentinel-and-tail construction loop, computing each output node's value from digit addition and carry propagation rather than selecting an existing input node.
- **Recursive formulation:** Defining `merge(a, b)` to compare `a.val <= b.val`, recursively assign `a.next = merge(a.next, b)` (or symmetrically for `b`), and return the smaller head expresses the recurrence concisely, at the cost of $O(n + m)$ call-stack space.
- **Safety of reference splicing:** Because the unconsumed suffix of the non-empty list is already sorted, disjoint from all previously appended nodes, and bounded below by the current tail value, assigning `tail.next` directly to the remaining head is both correct and $O(1)$.
