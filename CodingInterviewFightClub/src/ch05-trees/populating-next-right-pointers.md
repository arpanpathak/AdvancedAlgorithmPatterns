# 5.15 Populating Next Right Pointers In Each Node II

> **Source:** [`src/main/kotlin/tree/PopulateNextRightPointersInEachNode_II_Constant.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/PopulateNextRightPointersInEachNode_II_Constant.kt) (also `PopulateNextRightPointersInEachNode_II.kt` for the queue-based version)
> **Pattern:** Level-linking in $O(1)$ auxiliary space · **Core page**

## The Problem

Given a general binary tree (not necessarily perfect), populate each node's `next` pointer so that it points to its immediate **right neighbor** on the same level, or `null` if no right neighbor exists.

- Constraints: $0 \le n \le 6000$; auxiliary space must be $O(1)$ (no explicit queue).

## Examples

```
Example 1:
Input:  root = [1, 2, 3, 4, 5, null, 7]
Output: 1 -> null; 2 -> 3 -> null; 4 -> 5 -> 7 -> null
Explanation:
- Level 0 has only node 1, so 1.next = null.
- Level 1 links 2.next = 3 and 3.next = null.
- Level 2 links 4.next = 5, skips the missing left child of 3 to set 5.next = 7, and leaves 7.next = null.

Example 2:
Input:  root = [1, 2, 3, 4, null, null, 5]
Output: 1 -> null; 2 -> 3 -> null; 4 -> 5 -> null
Explanation:
- Level 1 links 2.next = 3 -> null.
- Level 2 bridges two missing interior children (2.right and 3.left) to link 4.next = 5 -> null.
```

<figure>
<img src="../figures/ch05_populating_next_right_pointers.svg" alt="Populating Next Right Pointers In Each Node II diagram"/>
</figure>

## Intuition: Traverse One Level While Linking the Next

Consider level `1` of the example tree `root = [1,2,3,4,5,null,7]`, which contains nodes `2` and `3`. Once `2.next = 3` has been established during the scan of root `1`, walking from `2` to `3` via `next` visits every parent on level `1` from left to right without any queue. While visiting `2`, its children `4` and `5` are stitched together as `4.next = 5`, leaving a tail cursor `prev` on `5` and recording `nextLevelStart = 4` as the leftmost node of level `2`. Stepping across `2.next` to `3`, node `3` has a `null` left child, so `prev` bridges the gap directly by setting `5.next = 7` when `3.right` is reached. When `node` falls off the end of level `1`, assigning `current = nextLevelStart` drops directly to `4` to begin scanning level `2`.

A standard breadth-first traversal instead stores the entire frontier of a given depth level $L$ in an explicit FIFO queue to connect adjacent nodes. On a balanced binary tree of $n$ nodes, the bottom level holds up to $\lceil n / 2 \rceil$ nodes, imposing $\Theta(n)$ auxiliary space and violating the $O(1)$ space constraint. Furthermore, the direct sibling shortcuts valid for perfect binary trees (`node.left.next = node.right` and `node.right.next = node.next.left`) break on general binary trees because an arbitrary sequence of nodes on level $L$ may have zero children, creating gaps of unbounded width between consecutive nodes on level $L + 1$.

The constant-space invariant threads level $L + 1$ while traversing level $L$. By induction on depth $L \ge 0$ (with the base case $L = 0$ satisfied trivially because the root alone forms a single-node list with `root.next = null`), level $L$ is already linked via `next` pointers before level $L$ is scanned. A cursor `node` walks level $L$ using those existing `next` links in left-to-right order. Simultaneously, `prev` appends every non-null child encountered on level $L + 1$ to the tail of the new list, while `nextLevelStart` records the leftmost node of level $L + 1$ for the subsequent outer iteration.

<div class="callout keyidea">
<span class="label">Key idea</span>

The `next` pointers constructed on level $L$ act as an implicit, zero-allocation queue for level $L$. Advancing along `node = node.next` while threading every existing child onto a single `prev` tail cursor establishes the complete left-to-right linked list of level $L + 1$ in $O(1)$ auxiliary space, bridging arbitrary missing-child gaps across non-sibling subtrees.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Two pointer-management errors cause subtle failures. First, `nextLevelStart` and `prev` must be reset to `null` at the start of every outer iteration; preserving a stale `nextLevelStart` from level $L$ causes an infinite loop once the algorithm reaches a level with no children. Second, initializing `nextLevelStart` to `current.left` or `current.right` fails whenever the leftmost nodes on level $L$ are leaves while a rightward node on level $L$ has children; `nextLevelStart` must capture the first non-null child discovered anywhere along level $L$.

</div>

Tracing `root = [1,2,3,4,5,null,7]` demonstrates how the inner loop bridges the missing left child of node `3`:

| Step | Level $L$ | Parent `node` | Children Visited | `nextLevelStart` | `prev` After | Link Established |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `1` | `2`, `3` | `2` | `3` | `2.next = 3` |
| 2 | `0` | `null` | none | `2` | `3` | Set `current = 2` |
| 3 | `1` | `2` | `4`, `5` | `4` | `5` | `4.next = 5` |
| 4 | `1` | `3` | `7` (`left` is `null`) | `4` | `7` | `5.next = 7` |
| 5 | `1` | `null` | none | `4` | `7` | Set `current = 4` |
| 6 | `2` | `4`, `5`, `7` | none | `null` | `null` | Set `current = null`, halt |

```kotlin
var current: Node? = root

while (current != null) {
    var nextLevelStart: Node? = null
    var prev: Node? = null
    var node = current

    while (node != null) {                    // walk level L
        if (node.left != null) {
            if (prev != null) prev.next = node.left
            prev = node.left
            if (nextLevelStart == null) nextLevelStart = node.left
        }
        if (node.right != null) {             // same threading for the right child
            if (prev != null) prev.next = node.right
            prev = node.right
            if (nextLevelStart == null) nextLevelStart = node.right
        }
        node = node.next                      // level L's own links
    }
    current = nextLevelStart                  // descend to L+1
}
```

**Eliminating the queue:** Because level $L$'s `next` pointers are already linked before level $L$ is scanned, advancing via `node = node.next` visits every node on level $L$ without extra storage. The linked list formed by `next` pointers replaces the BFS queue used in [5.2](binary-tree-level-order-traversal.md).

**Tracking `nextLevelStart`:** The outer loop requires the head of level $L + 1$, whereas `prev` tracks the tail being extended. Maintaining both `prev` (tail of level $L + 1$) and `nextLevelStart` (head of level $L + 1$) suffices to represent the entire traversal state.

## Approach 1: Breadth-First Search with a Queue

A level-fenced breadth-first traversal links adjacent nodes popped within each level. This approach is straightforward and correct, but requires $O(n)$ auxiliary space for the queue.

## Approach 2: Constant-Space Level Threading (Optimal)

By reusing the `next` pointers already established on the current level, the algorithm links the subsequent level in a single linear pass using $O(1)$ auxiliary memory.

```kotlin
class PopulateNextRightPointersInEachNode_II_Constant {
    /**
     * @param root tree root
     * @return     root with next pointers filled
     */
    fun connect(root: Node?): Node? {
        var current: Node? = root

        while (current != null) {
            var nextLevelStart: Node? = null
            var prev: Node? = null
            var node = current

            while (node != null) {
                if (node.left != null) {
                    if (prev != null) prev.next = node.left
                    prev = node.left
                    if (nextLevelStart == null) nextLevelStart = node.left
                }
                if (node.right != null) {
                    if (prev != null) prev.next = node.right
                    prev = node.right
                    if (nextLevelStart == null) nextLevelStart = node.right
                }
                node = node.next
            }
            current = nextLevelStart
        }
        return root
    }
}
```

```java
public class PopulatingNextRightPointers {
    /**
     * @param root tree root
     * @return     root with next pointers filled
     */
    public Node connect(Node root) {
        Node current = root;

        while (current != null) {
            Node nextStart = null, prev = null;
            Node node = current;

            while (node != null) {
                if (node.left != null) {
                    if (prev != null) prev.next = node.left;
                    prev = node.left;
                    if (nextStart == null) nextStart = node.left;
                }
                if (node.right != null) {
                    if (prev != null) prev.next = node.right;
                    prev = node.right;
                    if (nextStart == null) nextStart = node.right;
                }
                node = node.next;
            }
            current = nextStart;
        }

        return root;
    }
}
```

```cpp
class PopulatingNextRightPointers {
public:
    /**
     * @param root tree root
     * @return     root with next pointers filled
     */
    Node* connect(Node* root) {
        Node* current = root;

        while (current) {
            Node* nextStart = nullptr;
            Node* prev = nullptr;
            Node* node = current;

            while (node) {
                if (node->left) {
                    if (prev) prev->next = node->left;
                    prev = node->left;
                    if (!nextStart) nextStart = node->left;
                }
                if (node->right) {
                    if (prev) prev->next = node->right;
                    prev = node->right;
                    if (!nextStart) nextStart = node->right;
                }
                node = node->next;
            }
            current = nextStart;
        }

        return root;
    }
};
```

```python
def connect(root: "Optional[Node]") -> "Optional[Node]":
    """
    @param root: tree root
    @return:     root with next pointers filled
    """
    current = root

    while current:
        next_start = None
        prev = None
        node = current

        while node:
            for child in (node.left, node.right):
                if child:
                    if prev:
                        prev.next = child
                    prev = child
                    if next_start is None:
                        next_start = child
            node = node.next

        current = next_start

    return root
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
    next: Option<NodeIndex>,
}

struct TreeArena {
    nodes: Vec<Node>,
}

impl TreeArena {
    pub fn connect(&mut self, root: Option<NodeIndex>) -> Option<NodeIndex> {
        let mut current = root;

        while let Some(level_head) = current {
            let mut next_level_start: Option<NodeIndex> = None;
            let mut prev: Option<NodeIndex> = None;
            let mut cursor = Some(level_head);

            while let Some(idx) = cursor {
                let left = self.nodes[idx].left;
                let right = self.nodes[idx].right;
                let next_in_level = self.nodes[idx].next;

                for child in [left, right].into_iter().flatten() {
                    if let Some(p) = prev {
                        self.nodes[p].next = Some(child);
                    }
                    prev = Some(child);
                    if next_level_start.is_none() {
                        next_level_start = Some(child);
                    }
                }
                cursor = next_in_level;
            }
            current = next_level_start;
        }

        root
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     root with next pointers filled
    pub fn connect(root: Option<Rc<RefCell<Node>>>) -> Option<Rc<RefCell<Node>>> {
        let mut current = root.clone();

        while let Some(level_head) = current {
            let mut next_start: Option<Rc<RefCell<Node>>> = None;
            let mut prev: Option<Rc<RefCell<Node>>> = None;
            let mut cursor = Some(level_head);

            while let Some(node) = cursor {
                let (left, right, next_in_level) = {
                    let borrowed = node.borrow();
                    (
                        borrowed.left.clone(),
                        borrowed.right.clone(),
                        borrowed.next.clone(),
                    )
                };

                for child in [left, right].into_iter().flatten() {
                    if let Some(p) = prev {
                        p.borrow_mut().next = Some(child.clone());
                    }
                    if next_start.is_none() {
                        next_start = Some(child.clone());
                    }
                    prev = Some(child);
                }
                cursor = next_in_level;
            }
            current = next_start;
        }

        root
    }
}
```

## Dry Run

**Input:** `root = [1,2,3,4,5,null,7]`.

```
outer: current = 1
  inner (level 1): node=1: children 2, 3:
    prev=null -> 2 becomes prev, next_start=2.  2.next = 3.  prev=3, next_start stays 2.
  current = 2

outer: current = 2
  inner (level 2): node=2: children 4, 5: prev=4, next_start=4.  4.next=5.  prev=5.
                   node=3: child 7: 5.next=7.  prev=7.
  current = 4

outer: current = 4: level 3 has no children -> next_start = null -> exit.

Output: 1->null, 2->3, 3->null, 4->5, 5->7, 7->null
```

During the first outer iteration, `prev`-threading establishes `2.next = 3`. On the next iteration, the inner loop follows `node = node.next` from `2` to `3`, enabling `5` to link across subtrees to its non-sibling right neighbor `7`. Assigning `current = nextLevelStart` advances to the next depth with no queue or recursion stack.

## Complexity

**Time.** For a binary tree of $n$ nodes, each node is visited once when linked as a child and once when scanned as a parent:

$$
T(n) = O(n)
$$

Every `next` assignment and cursor advance (`node = node.next`) executes in $O(1)$ time, so total work scales linearly with $n$.

**Space.** Only a constant number of pointer variables (`current`, `nextLevelStart`, `prev`, `node`) are maintained:

$$
S(n) = O(1)
$$

Reusing the tree's own `next` pointers as the traversal frontier eliminates both the BFS queue and any recursion stack.

## Variants and Follow-Ups

- **Binary Tree Level Order Traversal** ([5.2](binary-tree-level-order-traversal.md)): The queue-based level-order traversal that this constant-space method replaces.
- **Follow-up question:** *Why does this algorithm generalize from perfect binary trees (Part I) to arbitrary binary trees (Part II)?* Tracking `prev` across the entire level does not assume sibling symmetry or completeness; it links whichever children exist in left-to-right scan order. The perfect-tree variant can rely on direct shortcuts such as `node.left.next = node.right`, whereas general binary trees require `prev`-threading to bridge arbitrary gaps.
