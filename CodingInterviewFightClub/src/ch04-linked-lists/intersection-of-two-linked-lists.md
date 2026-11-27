# 4.17 Intersection Of Two Linked Lists

> **Source:** [`src/main/kotlin/linkedlist/IntersectionOfTwoLinkedList.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/IntersectionOfTwoLinkedList.kt)
> **Pattern:** Two-pointer length equalization · **Core page**

## The Problem

Given the heads of two acyclic singly linked lists `headA` and `headB`, return the node at which the two lists intersect by reference identity, or `null` if they share no common node.

- **Constraints:** $0 \le n, m \le 3 \times 10^4$; neither list contains a cycle.

## Examples

**Example 1:**
- **Input:** `listA = [4, 1, 8, 4, 5]`, `listB = [5, 6, 1, 8, 4, 5]` (intersecting at node `8`, with 2 unique prefix nodes in `listA` and 3 unique prefix nodes in `listB`)
- **Output:** Node with value `8` (head of the shared suffix `[8, 4, 5]`)
- **Explanation:** Although both lists contain a node with value `1` before `8`, those two `1` nodes are distinct objects in memory and do not qualify as an intersection. Node `8` is the first node shared by reference identity, after which both lists follow the identical chain `8 -> 4 -> 5 -> null`.

**Example 2:**
- **Input:** `listA = [2, 6, 4]`, `listB = [1, 5]` (disjoint lists)
- **Output:** `null`
- **Explanation:** Neither list shares any node reference with the other. After each pointer traverses its own list and switches to the opposite head, both pointers reach `null` simultaneously after $3 + 2 = 5$ node steps, returning `null`.

<figure>
<img src="../figures/ch04_intersection_of_two_linked_lists.svg" alt="Intersection Of Two Linked Lists diagram"/>
</figure>

## Intuition: Path Concatenation Equalizes Prefix Lengths

Consider `listA = [4, 1, 8, 4, 5]` ($2$ unique prefix nodes `4 -> 1` before the shared suffix `[8, 4, 5]`) and `listB = [5, 6, 1, 8, 4, 5]` ($3$ unique prefix nodes `5 -> 6 -> 1` before the same shared suffix `[8, 4, 5]`). Walking both lists together misses node `8` on the first pass because `pA` reaches `8` in $2$ hops while `pB` needs $3$ hops. However, if `pA` jumps to `headB` upon reaching `null` and `pB` jumps to `headA` upon reaching `null`, both pointers traverse the same total distance before entering `[8, 4, 5]` on the second pass: `pA` walks `5` nodes of `listA` + `null` + `3` unique nodes of `listB`, while `pB` walks `6` nodes of `listB` + `null` + `2` unique nodes of `listA`, arriving together at node `8`.

Let $n$ and $m$ denote the lengths of `listA` and `listB`. A hash-set baseline records every node reference from list A and scans list B for the first membership hit, running in $O(n + m)$ time but consuming $O(n)$ auxiliary memory. A brute-force nested scan achieves $O(1)$ space at the cost of $O(n \cdot m)$ time.

Formally, let $a$ denote the number of unique prefix nodes in list A, $b$ the number of unique prefix nodes in list B, and $c$ the number of nodes in their shared suffix ($c = 0$ if the lists are disjoint). Pointer `pA` traverses list A and, upon reaching `null`, jumps to `headB`; pointer `pB` traverses list B and, upon reaching `null`, jumps to `headA`:

```kotlin
var pA = headA
var pB = headB

while (pA != pB) {
    pA = if (pA == null) headB else pA.next
    pB = if (pB == null) headA else pB.next
}
return pA
```

**Algebraic synchronization invariant:**

- **Intersecting lists ($c > 0$):** Pointer `pA` reaches the intersection node after $(a + c) + b$ hops (plus the single `null` transition), and pointer `pB` reaches the same intersection node after $(b + c) + a$ hops (plus the single `null` transition). Because:

$$
(a + c) + b = (b + c) + a = a + b + c
$$

physically, switching heads absorbs the prefix-length mismatch $|a - b|$ so both pointers arrive at the first shared node on the exact same iteration.
- **Disjoint lists ($c = 0$):** After traversing all $a$ nodes of A, `null`, and all $b$ nodes of B (and symmetrically for `pB`), both `pA` and `pB` become `null` simultaneously after $a + b$ node transitions, satisfying `pA == pB` and exiting the loop with `null`.

This is the identical equalization principle used in Lowest Common Ancestor III ([5.29](../ch05-trees/lowest-common-ancestor-iii.md)).

<div class="callout keyidea">
<span class="label">Key idea</span>

Redirecting each pointer to the opposite list's head upon reaching `null` forces both pointers to traverse the exact same total distance $a + b$ before entering the shared suffix (or reaching `null` together when disjoint), achieving $O(n + m)$ time and $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Switch on `p == null`, Not `p.next == null`</span>

If a pointer switches heads when `p.next == null` instead of when `p == null`, two disjoint lists of different lengths will never share a `null` state simultaneously and will loop forever. Passing through `null` guarantees that disjoint lists always synchronize at `pA == pB == null` after at most $n + m + 1$ steps.

</div>

### State Progression

Tracing `listA = [4, 1, 8, 4, 5]` ($a = 2, c = 3$) and `listB = [5, 6, 1, 8, 4, 5]` ($b = 3, c = 3$):

| Step | `pA` | `pB` | Event |
| :--- | :--- | :--- | :--- |
| 0 | `4` | `5` | Start at `headA`, `headB` |
| 1..4 | `1 -> 8 -> 4 -> 5` | `6 -> 1 -> 8 -> 4` | Walk initial lists |
| 5 | `null` | `5` | `pA` hits end of A |
| 6 | `5` (`headB`) | `null` | `pA` switches to `headB`; `pB` hits end of B |
| 7 | `6` | `4` (`headA`) | `pB` switches to `headA` |
| 8 | `1` | `1` (list A) | Distinct nodes (reference inequality) |
| 9 | `8` | `8` | `pA == pB` (shared node `8`) -> return `8` |

## Approach 1: Hash Set ($O(n)$ Space)

Insert every node reference from list A into a hash set, then traverse list B and return the first node present in the set. This runs in $O(n + m)$ time but requires $O(n)$ auxiliary space.

## Approach 2: Two-Pointer Path Switch (Optimal)

```kotlin
class IntersectionOfTwoLinkedList {
    /**
     * @param headA first list
     * @param headB second list
     * @return      intersection node or null
     */
    fun getIntersectionNode(headA: ListNode?, headB: ListNode?): ListNode? {
        if (headA == null || headB == null) return null

        var pA = headA
        var pB = headB

        while (pA != pB) {
            pA = if (pA == null) headB else pA.next
            pB = if (pB == null) headA else pB.next
        }
        return pA
    }
}
```

```java
public class IntersectionOfTwoLinkedLists {
    /**
     * @param headA first list
     * @param headB second list
     * @return      intersection node or null
     */
    public ListNode getIntersectionNode(ListNode headA, ListNode headB) {
        if (headA == null || headB == null) return null;

        ListNode a = headA, b = headB;

        while (a != b) {
            a = a == null ? headB : a.next;
            b = b == null ? headA : b.next;
        }

        return a;
    }
}
```

```cpp
class IntersectionOfTwoLinkedLists {
public:
    /**
     * @param headA first list
     * @param headB second list
     * @return      intersection node or null
     */
    ListNode* getIntersectionNode(ListNode* headA, ListNode* headB) {
        if (!headA || !headB) return nullptr;

        ListNode* a = headA;
        ListNode* b = headB;

        while (a != b) {
            a = a ? a->next : headB;
            b = b ? b->next : headA;
        }

        return a;
    }
};
```

```python
def get_intersection_node(headA: Optional["ListNode"], headB: Optional["ListNode"]) -> Optional["ListNode"]:
    """
    @param headA: first list
    @param headB: second list
    @return:      intersection node or null
    """
    if not headA or not headB:
        return None

    a, b = headA, headB

    while a is not b:
        a = headB if a is None else a.next
        b = headA if b is None else b.next

    return a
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
    fn get_intersection_node(
        &self,
        head_a: Option<NodeIndex>,
        head_b: Option<NodeIndex>,
    ) -> Option<NodeIndex> {
        let (mut a, mut b) = (head_a, head_b);

        while a != b {
            a = match a {
                Some(idx) => self.nodes[idx].next,
                None => head_b,
            };
            b = match b {
                Some(idx) => self.nodes[idx].next,
                None => head_a,
            };
        }

        a
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param head_a first list
    /// @param head_b second list
    /// @return       intersection node or None
    pub fn get_intersection_node(
        head_a: Option<Rc<RefCell<ListNode>>>,
        head_b: Option<Rc<RefCell<ListNode>>>,
    ) -> Option<Rc<RefCell<ListNode>>> {
        let same_node = |x: &Option<Rc<RefCell<ListNode>>>, y: &Option<Rc<RefCell<ListNode>>>| {
            match (x, y) {
                (Some(a), Some(b)) => Rc::ptr_eq(a, b),
                (None, None) => true,
                _ => false,
            }
        };

        let (mut a, mut b) = (head_a.clone(), head_b.clone());

        while !same_node(&a, &b) {
            a = match a {
                Some(node) => node.borrow().next.clone(),
                None => head_b.clone(),
            };
            b = match b {
                Some(node) => node.borrow().next.clone(),
                None => head_a.clone(),
            };
        }

        a
    }
}
```

## Detailed Analysis

```kotlin
var pA = headA
var pB = headB
while (pA != pB) {
    pA = if (pA == null) headB else pA.next
    pB = if (pB == null) headA else pB.next
}
return pA
```

- **Prefix-length absorption:** When `pA` reaches the end of list A (`null`), it redirects to `headB`; when `pB` reaches the end of list B, it redirects to `headA`. After both switches, their remaining distances to the shared suffix are equal.
- **Disjoint lists:** If the lists do not intersect ($c = 0$), both pointers reach `null` simultaneously after $a + b$ steps. The loop condition `pA != pB` becomes false with `pA == pB == null`, returning `null` without a separate termination branch.
- **Guard clause:** Checking `headA == null || headB == null` returns immediately on degenerate empty inputs.

## Dry Run

**Input:** `listA = [4,1,8,4,5]` ($a = 2, c = 3$), `listB = [5,6,1,8,4,5]` ($b = 3, c = 3$); intersection at node `8`.

```
pA path: 4 -> 1 -> 8 -> 4 -> 5 -> null -> 5 -> 6 -> 1 -> 8   (8 transitions to node 8)
pB path: 5 -> 6 -> 1 -> 8 -> 4 -> 5 -> null -> 4 -> 1 -> 8   (8 transitions to node 8)
Both pointers reference node 8 simultaneously -> return node 8
```

## Complexity

**Time.** Each pointer traverses at most $n + m$ nodes:

$$
T(n, m) = O(n + m)
$$

**Space.** Two pointer references:

$$
S(n, m) = O(1)
$$

## Variants and Follow-Ups

- **Lowest Common Ancestor III ([5.29](../ch05-trees/lowest-common-ancestor-iii.md)):** Applies the identical path-switching traversal along tree parent pointers.
- **Termination proof:** Because both lists are acyclic, every pointer visits at most $n + m + 1$ states (`n` nodes in A, `m` nodes in B, plus `null`). Thus the loop always terminates either at the first shared node or at `null`.
