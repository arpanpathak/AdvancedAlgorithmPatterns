# 18.19 Convert BST To Sorted Doubly Linked List

> **Source**: [`src/main/kotlin/tree/bst/ConvertBInarySearchTreeToSortedDoublyLinkedList.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/ConvertBInarySearchTreeToSortedDoublyLinkedList.kt)
> **Pattern**: inorder threading · **Core page**

## The Problem

Convert a binary search tree (BST) in place into a **sorted circular doubly-linked list**, repurposing each node's `left` pointer as `prev` (predecessor) and its `right` pointer as `next` (successor). In the resulting list, values must appear in ascending inorder sequence, the smallest node (`head`) must satisfy `head.left == tail`, and the largest node (`tail`) must satisfy `tail.right == head`. Return a reference to `head`, or `null` if the input tree is empty.

- Constraints: $0 \le n \le 10^4$ nodes; node values are distinct integers; the transformation must occur in place without allocating new list nodes.

## Examples

### Example 1

- **Input:** `root = [4, 2, 5, 1, 3]`
- **Output:** Circular doubly-linked list `1 <-> 2 <-> 3 <-> 4 <-> 5`, returning node `1` as `head` (with `1.left = 5` and `5.right = 1`).
- **Explanation:** An inorder traversal visits the BST nodes in sorted order `1, 2, 3, 4, 5`. Linking each adjacent pair sets `1.right = 2` and `2.left = 1`, `2.right = 3` and `3.left = 2`, `3.right = 4` and `4.left = 3`, and `4.right = 5` and `5.left = 4`. Finally, closing the ring connects the endpoints via `5.right = 1` and `1.left = 5`, and node `1` (the minimum element) is returned.

### Example 2 (Single-Node Tree)

- **Input:** `root = [10]`
- **Output:** Circular doubly-linked list `10` (self-loop), returning node `10` as `head` (with `10.left = 10` and `10.right = 10`).
- **Explanation:** With a single node, both the smallest element (`first`) and the largest element (`last`) are node `10`. Closing the circular invariant points both `10.left` and `10.right` to node `10` itself, so traversing forward or backward from `head` stays on `10`.

<figure>
<img src="../figures/ch18_convert_bst_to_sorted_doubly_linked_list.svg" alt="Convert BST To Sorted Doubly Linked List diagram"/>
</figure>

## Intuition: Threading Predecessor and Successor Links During Inorder Traversal

Trace the example BST `[4, 2, 5, 1, 3]`, whose inorder sequence is `1, 2, 3, 4, 5`. When recursion first reaches `1`, both `first` and `last` lock onto `1`. Next, upon visiting `2`, the traversal wires `1.right = 2` and `2.left = 1` and advances `last` to `2`. Continuing through `3`, `4`, and `5` stitches `1 <-> 2 <-> 3 <-> 4 <-> 5` in place, and one final step links `1.left = 5` and `5.right = 1` to close the circular ring.

For a BST with $n$ nodes, collecting all nodes into an auxiliary array during an inorder pass and then wiring `left`/`right` links between adjacent array entries requires $\Theta(n)$ extra memory beyond the recursion stack. Because every BST node already carries two pointer slots (`left` and `right`), the tree can be rewired into a doubly-linked list directly in place during the inorder traversal itself.

<div class="callout keyidea">
<span class="label">Key idea</span>

Maintain two boundary pointers across the inorder recursion: `first` (the smallest node, set once on the very first visit) and `last` (the most recently visited node). Upon visiting `node`, its left subtree is already completely processed, so overwriting `node.left = last` and `last.right = node` threads the sorted chain safely without corrupting any unvisited child pointer. After recursion finishes, linking `first.left = last` and `last.right = first` closes the circular ring.

</div>

The state progression below traces in-place threading on `root = [4, 2, 5, 1, 3]`:

| Inorder Visit | `first` | `last` Before | Rewired Links | Threaded Prefix |
|---|---|---|---|---|
| Visit `1` | `1` | `null` | set `first = 1` | `1` |
| Visit `2` | `1` | `1` | `1.right = 2`, `2.left = 1` | `1 <-> 2` |
| Visit `3` | `1` | `2` | `2.right = 3`, `3.left = 2` | `1 <-> 2 <-> 3` |
| Visit `4` | `1` | `3` | `3.right = 4`, `4.left = 3` | `1 <-> 2 <-> 3 <-> 4` |
| Visit `5` | `1` | `4` | `4.right = 5`, `5.left = 4` | `1 <-> 2 <-> 3 <-> 4 <-> 5` |
| Close ring | `1` | `5` | `1.left = 5`, `5.right = 1` | Circular `1 <-> ... <-> 5 <-> 1` |

<div class="callout warn">
<span class="label">Boundary trap</span>

Guard against `root == null` before starting DFS; otherwise closing the ring dereferences `first` and `last` while both are `null`. For a single-node tree (`first == last == root`), closing the ring sets `root.left = root` and `root.right = root`, which is the valid 1-node circular doubly-linked list.

</div>

```kotlin
var first: Node? = null
var last: Node? = null

fun dfs(node: Node?) {
    if (node == null) return

    dfs(node.left)                     // inorder: left first

    if (last != null) {
        last.right = node              // forward link
        node.left = last               // backward link
    } else {
        first = node                   // the smallest
    }
    last = node

    dfs(node.right)
}

// close the circle
first.left = last
last.right = first
```

**Why pointer relabeling is safe during traversal.** Because the inorder recursion finishes exploring `node.left` before mutating `node.left` to point to `last`, and reads `node.right` only after updating `last.right` (where `last` is a strictly earlier node whose right subtree is either empty or already in the process of being traversed), no unvisited child pointer is prematurely overwritten. Each tree node already contains two structural references (`left` and `right`), so transforming the BST into a doubly-linked list requires zero node allocations.

## Approach 1: Collect Nodes and Rewire ($O(n)$ Extra Space)

A baseline approach performs an inorder traversal to append all node references into an auxiliary array, then iterates through the array to wire `left` and `right` pointers between consecutive elements and close the ends. While logically straightforward, storing all $n$ references in an external list requires $\Theta(n)$ auxiliary memory beyond the recursion stack.

## Approach 2: In-Place Inorder Threading (Optimal)

```kotlin
class ConvertBInarySearchTreeToSortedDoublyLinkedList {
    class Node(var `val`: Int) {
        var left: Node? = null
        var right: Node? = null
    }

    /**
     * @param root BST root
     * @return     head of the sorted circular doubly-linked list
     */
    fun treeToDoublyList(root: Node?): Node? {
        if (root == null) return null

        var first: Node? = null
        var last: Node? = null

        fun dfs(node: Node?) {
            if (node == null) return

            dfs(node.left)

            if (last != null) {
                last!!.right = node
                node.left = last
            } else {
                first = node
            }
            last = node

            dfs(node.right)
        }

        dfs(root)

        first?.left = last
        last?.right = first
        return first
    }
}
```

```java
public class ConvertBSTToSortedDoublyLinkedList {
    static class Node {
        int val;
        Node left, right;
        Node(int v) { val = v; }
    }

    private Node first = null, last = null;

    private void dfs(Node node) {
        if (node == null) return;

        dfs(node.left);

        if (last != null) {
            last.right = node;
            node.left = last;
        } else {
            first = node;
        }
        last = node;

        dfs(node.right);
    }

    /**
     * @param root BST root
     * @return     head of the sorted circular doubly-linked list
     */
    public Node treeToDoublyList(Node root) {
        if (root == null) return null;
        first = last = null;

        dfs(root);

        first.left = last;
        last.right = first;
        return first;
    }
}
```

```cpp
class ConvertBSTToSortedDoublyLinkedList {
    Node* first = nullptr;
    Node* last = nullptr;

    void dfs(Node* node) {
        if (!node) return;

        dfs(node->left);

        if (last) {
            last->right = node;
            node->left = last;
        } else {
            first = node;
        }
        last = node;

        dfs(node->right);
    }

public:
    /**
     * @param root BST root
     * @return     head of the sorted circular doubly-linked list
     */
    Node* treeToDoublyList(Node* root) {
        if (!root) return nullptr;
        first = last = nullptr;

        dfs(root);

        first->left = last;
        last->right = first;
        return first;
    }
};
```

```python
def tree_to_doubly_list(root: "Optional[Node]") -> "Optional[Node]":
    """
    @param root: BST root
    @return:     head of the sorted circular doubly-linked list
    """
    if not root:
        return None

    first = last = None

    def dfs(node):
        nonlocal first, last
        if not node:
            return

        dfs(node.left)

        if last:
            last.right = node
            node.left = last
        else:
            first = node
        last = node

        dfs(node.right)

    dfs(root)

    first.left = last
    last.right = first
    return first
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
}

struct TreeArena {
    nodes: Vec<Node>,
}

impl TreeArena {
    /// Converts the BST rooted at `root` in place into a sorted circular doubly-linked list.
    /// Returns the index of the head (minimum-value node).
    fn tree_to_doubly_list(&mut self, root: Option<NodeIndex>) -> Option<NodeIndex> {
        root?;
        let mut first: Option<NodeIndex> = None;
        let mut last: Option<NodeIndex> = None;

        self.dfs(root, &mut first, &mut last);

        if let (Some(f), Some(l)) = (first, last) {
            self.nodes[f].left = Some(l);
            self.nodes[l].right = Some(f);
        }

        first
    }

    fn dfs(
        &mut self,
        node: Option<NodeIndex>,
        first: &mut Option<NodeIndex>,
        last: &mut Option<NodeIndex>,
    ) {
        let Some(idx) = node else { return };
        let left = self.nodes[idx].left;
        let right = self.nodes[idx].right;

        self.dfs(left, first, last);

        if let Some(prev) = *last {
            self.nodes[prev].right = Some(idx);
            self.nodes[idx].left = Some(prev);
        } else {
            *first = Some(idx);
        }
        *last = Some(idx);

        self.dfs(right, first, last);
    }
}
```

```rust
// LeetCode Rust Signature
use std::rc::Rc;
use std::cell::RefCell;

impl Solution {
    /// @param root BST root
    /// @return     head of the sorted circular doubly-linked list
    pub fn tree_to_doubly_list(root: Option<Rc<RefCell<Node>>>) -> Option<Rc<RefCell<Node>>> {
        if root.is_none() { return None; }

        let mut first: Option<Rc<RefCell<Node>>> = None;
        let mut last: Option<Rc<RefCell<Node>>> = None;

        fn dfs(node: Option<Rc<RefCell<Node>>>, first: &mut Option<Rc<RefCell<Node>>>,
               last: &mut Option<Rc<RefCell<Node>>>) {
            if let Some(n) = node {
                dfs(n.borrow().left.clone(), first, last);

                if let Some(l) = last.clone() {
                    l.borrow_mut().right = Some(n.clone());
                    n.borrow_mut().left = Some(l);
                } else {
                    *first = Some(n.clone());
                }
                *last = Some(n.clone());

                dfs(n.borrow().right.clone(), first, last);
            }
        }

        dfs(root.clone(), &mut first, &mut last);

        if let (Some(f), Some(l)) = (first.clone(), last.clone()) {
            f.borrow_mut().left = Some(l.clone());
            l.borrow_mut().right = Some(f);
        }

        first
    }
}
```

## Dry run

**Input:** `root = [4,2,5,1,3]`.

```
inorder: 1, 2, 3, 4, 5
dfs(1): first = 1.  last = 1.
dfs(2): last(1).right = 2.  2.left = 1.  last = 2.
dfs(3): 2.right = 3.  3.left = 2.  last = 3.
dfs(4): 3.right = 4.  4.left = 3.  last = 4.
dfs(5): 4.right = 5.  5.left = 4.  last = 5.

close: 1.left = 5.  5.right = 1.

Output: head 1: 1 <-> 2 <-> 3 <-> 4 <-> 5 (circular) ✓
```

The inorder visitation sequence matches the sorted doubly-linked list order: each step threads one bidirectional `prev`/`next` pair, and the `first` and `last` boundary pointers close the ring once the traversal finishes. No new nodes are allocated because the tree's `left` and `right` fields are directly repurposed as `prev` and `next`.

## Complexity

**Time.** Every node is visited and linked exactly once during a single inorder traversal:

$$
T(n) = O(n)
$$

**Space.** The recursive call stack is bounded by the tree height $h$ (reducible to $O(1)$ auxiliary space using Morris traversal):

$$
S(n) = O(h)
$$

## Variants & follow-ups

- **Binary Tree Inorder Traversal** ([5.7](../ch05-trees/binary-tree-inorder-traversal-iterative.md)): the underlying inorder walk that this algorithm threads in place.
- **Interview follow-up (in-place pointer reuse):** Because every BST node already stores two child references, converting the tree into a doubly-linked list requires only relabeling `left` as `prev` and `right` as `next` during the sorted traversal. The only additional state required is the pair of boundary references `first` and `last` (plus the $O(h)$ recursion stack).
