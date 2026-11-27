# 18.12 BST Iterator

> **Source:** [`src/main/kotlin/tree/bst/BSTIterator.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/BSTIterator.kt)
> **Pattern:** iterative inorder with a left-spine stack · **Core page**

## The Problem

Design an iterator over a binary search tree (BST) that yields node values in ascending inorder sequence (for every node, all values in its left subtree are strictly smaller and all values in its right subtree are strictly larger). The class `BSTIterator(root)` initializes the iterator before the smallest element in the tree and must support two methods:

- `next()`: advances the pointer and returns the next smallest integer in the BST (guaranteed to be called only when an unvisited node exists).
- `hasNext()`: returns `true` if at least one unvisited node remains in the traversal, and `false` otherwise.

Both operations must execute in $O(1)$ amortized time while consuming $O(h)$ auxiliary space, where $h$ denotes the height of the tree.

- Constraints: $1 \le n \le 10^5$ nodes; node values lie in $[0, 10^6]$; at most $10^5$ calls to `hasNext()` and `next()`.

## Examples

### Example 1

- **Input:**
  ```
  ["BSTIterator", "next", "next", "hasNext", "next", "hasNext", "next", "hasNext", "next", "hasNext"]
  [[[7, 3, 15, null, null, 9, 20]], [], [], [], [], [], [], [], [], []]
  ```
- **Output:** `[null, 3, 7, true, 9, true, 15, true, 20, false]`
- **Explanation:** The BST has root `7`, left child `3`, and right subtree rooted at `15` with children `9` and `20`. Its sorted inorder sequence is `[3, 7, 9, 15, 20]`.
  1. `BSTIterator([7, 3, 15, null, null, 9, 20])` initializes the iterator before `3` (`null`).
  2. `next()` returns `3`; `next()` returns `7`.
  3. `hasNext()` returns `true` because `9, 15, 20` remain.
  4. `next()` returns `9`; `hasNext()` returns `true`.
  5. `next()` returns `15`; `hasNext()` returns `true`.
  6. `next()` returns `20`; `hasNext()` returns `false` because all five nodes have been emitted.

### Example 2 (Left-Skewed Tree)

- **Input:**
  ```
  ["BSTIterator", "hasNext", "next", "next", "next", "hasNext"]
  [[[5, 3, null, 1]], [], [], [], [], []]
  ```
- **Output:** `[null, true, 1, 3, 5, false]`
- **Explanation:** Every node lies on the left spine (`5 -> 3 -> 1`), so the inorder sequence is `[1, 3, 5]`. Immediately after construction, `hasNext()` returns `true`. The three `next()` calls unwind the left spine from deepest to root (`1`, then `3`, then `5`), after which no nodes remain and `hasNext()` returns `false`.

<figure>
<img src="../figures/ch18_bst_iterator.svg" alt="BST Iterator diagram"/>
</figure>

## Intuition: The Iterative Inorder Traversal as a Stateful Iterator

Trace the example BST `[7, 3, 15, null, null, 9, 20]`. Starting at the root `7`, walking down left pointers pushes `[7, 3]` onto an explicit stack so the smallest value `3` sits on top. Calling `next()` pops `3` (which has no right child), leaving `[7]`. The second `next()` pops `7` and walks the left spine of its right child `15`, pushing `[15, 9]` so the next smallest value `9` immediately sits on top.

For a tree with $n$ nodes and height $h$, flattening the entire BST into an array inside the constructor delivers $O(1)$ `next()` and `hasNext()`, but allocates $\Theta(n)$ auxiliary memory and violates the $O(h)$ space contract. Standard recursive inorder traversal uses $O(h)$ stack frames, but cannot pause and resume across arbitrary external calls to `next()`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Suspending iterative inorder traversal (Section [5.7](../ch05-trees/binary-tree-inorder-traversal-iterative.md)) across method calls yields a pull-based iterator in $O(h)$ space. The explicit stack maintains one invariant: it always holds the **unvisited left spine** leading down to the smallest remaining node at the top. Popping that node and pushing the left spine of its right child advances to the exact inorder successor, visiting every node once for $O(1)$ amortized time.

</div>

<figure>
<img src="../figures/ch18_bst_iterator_trace.svg" alt="BST Iterator left-spine stack evolution diagram"/>
</figure>

The state table below traces the left-spine stack on `[7, 3, 15, null, null, 9, 20]`:

| Operation | Stack Before (Top on Right) | Right-Spine Push | Stack After (Top on Right) | Return |
|---|---|---|---|---|
| `init(7)` | `[]` | push `7 -> 3` | `[7, 3]` | void |
| `next()` | `[7, 3]` | `3.right` is `null` | `[7]` | `3` |
| `next()` | `[7]` | push `15 -> 9` | `[15, 9]` | `7` |
| `next()` | `[15, 9]` | `9.right` is `null` | `[15]` | `9` |
| `next()` | `[15]` | push `20` | `[20]` | `15` |
| `next()` | `[20]` | `20.right` is `null` | `[]` | `20` |

<div class="callout warn">
<span class="label">Amortized vs worst-case bound</span>

A single `next()` call can descend $O(h)$ links when `node.right` has a deep left spine, so `next()` is $O(1)$ **amortized** rather than $O(1)$ worst-case. Across all $n$ calls, each node is pushed once and popped once, bounding total stack work by $2n = \Theta(n)$.

</div>

```kotlin
class BSTIterator(root: TreeNode?) {
    private val stack = ArrayDeque<TreeNode>()

    init { pushAllLeftNodes(root) }

    private fun pushAllLeftNodes(node: TreeNode?) {
        var current = node
        while (current != null) {
            stack.addFirst(current)
            current = current.left
        }
    }

    fun next(): Int {
        val node = stack.removeFirst()
        pushAllLeftNodes(node.right)      // the right subtree's left spine
        return node.`val`
    }

    fun hasNext(): Boolean = stack.isNotEmpty()
}
```

**Height-bounded memory footprint.** At any instant, the stack contains at most one path descending from the root toward a leaf, namely the active left frontier. Consequently, peak memory usage is bounded by the tree height $h$ rather than the total node count $n$, preserving the space efficiency of the iterative traversal in Section [5.7](../ch05-trees/binary-tree-inorder-traversal-iterative.md) within a pull-based streaming API.

## Approach 1: Eager Inorder Flattening ($O(n)$ Space)

A straightforward baseline performs a full inorder traversal inside the constructor, storing all $n$ values in a contiguous array and advancing an index cursor on each call to `next()`. Although `next()` and `hasNext()` both run in worst-case $O(1)$ time, materializing the entire sequence upfront requires $\Theta(n)$ auxiliary memory and violates the $O(h)$ space bound.

## Approach 2: Left-Spine Stack Iterator (Optimal)

```kotlin
class BSTIterator(root: TreeNode?) {
    private val stack = ArrayDeque<TreeNode>()

    init {
        pushAllLeftNodes(root)
    }

    private fun pushAllLeftNodes(node: TreeNode?) {
        var current = node
        while (current != null) {
            stack.addFirst(current)
            current = current.left
        }
    }

    /**
     * @return the next smallest value
     */
    fun next(): Int {
        val node = stack.removeFirst()
        pushAllLeftNodes(node.right)
        return node.`val`
    }

    /**
     * @return true iff a next value exists
     */
    fun hasNext(): Boolean = stack.isNotEmpty()
}
```

```java
import java.util.*;

public class BSTIterator {
    private final Deque<TreeNode> stack = new ArrayDeque<>();

    public BSTIterator(TreeNode root) {
        pushLeft(root);
    }

    private void pushLeft(TreeNode node) {
        while (node != null) {
            stack.push(node);
            node = node.left;
        }
    }

    /**
     * @return the next smallest value
     */
    public int next() {
        TreeNode node = stack.pop();
        pushLeft(node.right);           // the right subtree's left spine
        return node.val;
    }

    /**
     * @return true iff a next value exists
     */
    public boolean hasNext() {
        return !stack.isEmpty();
    }
}
```

```cpp
#include <stack>

class BSTIterator {
    std::stack<TreeNode*> stack;

    void pushLeft(TreeNode* node) {
        while (node) {
            stack.push(node);
            node = node->left;
        }
    }

public:
    BSTIterator(TreeNode* root) { pushLeft(root); }

    /**
     * @return the next smallest value
     */
    int next() {
        TreeNode* node = stack.top(); stack.pop();
        pushLeft(node->right);          // the right subtree's left spine
        return node->val;
    }

    /**
     * @return true iff a next value exists
     */
    bool hasNext() {
        return !stack.empty();
    }
};
```

```python
class BSTIterator:
    """left-spine stack iterator"""

    def __init__(self, root: Optional["TreeNode"]):
        self.stack = []
        self._push_left(root)

    def _push_left(self, node):
        while node:
            self.stack.append(node)
            node = node.left

    def next(self) -> int:
        node = self.stack.pop()
        self._push_left(node.right)     # the right subtree's left spine
        return node.val

    def has_next(self) -> bool:
        return bool(self.stack)
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct TreeNode {
    val: i32,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
}

struct BSTIterator<'a> {
    nodes: &'a [TreeNode],
    stack: Vec<NodeIndex>,
}

impl<'a> BSTIterator<'a> {
    fn new(nodes: &'a [TreeNode], root: Option<NodeIndex>) -> Self {
        let mut it = Self { nodes, stack: Vec::new() };
        it.push_left(root);
        it
    }

    fn push_left(&mut self, mut node: Option<NodeIndex>) {
        while let Some(idx) = node {
            self.stack.push(idx);
            node = self.nodes[idx].left;
        }
    }

    fn next(&mut self) -> i32 {
        let idx = self.stack.pop().expect("next called on exhausted iterator");
        self.push_left(self.nodes[idx].right);
        self.nodes[idx].val
    }

    fn has_next(&self) -> bool {
        !self.stack.is_empty()
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

struct BSTIterator {
    stack: Vec<Rc<RefCell<TreeNode>>>,
}

impl BSTIterator {
    fn new(root: Option<Rc<RefCell<TreeNode>>>) -> Self {
        let mut it = Self { stack: Vec::new() };
        it.push_left(root);
        it
    }

    fn push_left(&mut self, mut node: Option<Rc<RefCell<TreeNode>>>) {
        while let Some(n) = node {
            self.stack.push(n.clone());
            node = n.borrow().left.clone();
        }
    }

    /// @return the next smallest value
    fn next(&mut self) -> i32 {
        let node = self.stack.pop().unwrap();
        let (val, right) = {
            let n = node.borrow();
            (n.val, n.right.clone())
        };
        self.push_left(right);   // the right subtree's left spine
        val
    }

    /// @return true iff a next value exists
    fn has_next(&self) -> bool {
        !self.stack.is_empty()
    }
}
```

## Dry run

**Input:** `root = [7,3,15,null,null,9,20]`.

```
init: pushLeft(7): stack [7,3].

next(): pop 3.  pushLeft(3.right = null).  return 3 ✓
next(): pop 7.  pushLeft(7.right = 15): stack [15, 9].  return 7 ✓
hasNext(): true ✓
next(): pop 9.  pushLeft(null).  return 9 ✓
next(): pop 15.  pushLeft(15.right = 20): stack [20].  return 15 ✓
next(): pop 20.  pushLeft(null).  return 20 ✓
hasNext(): false ✓
```

The pop-then-push-right rhythm governs the iterator's state transitions: each call to `next()` extracts the leftmost unvisited node, and the left spine of its right subtree replenishes the stack, realizing the iterative traversal from Section [5.7](../ch05-trees/binary-tree-inorder-traversal-iterative.md) as a resumable state machine. The emitted sequence is $3, 7, 9, 15, 20$, matching the exact inorder sequence of the tree.

## Complexity

**Time.** Each of the $n$ nodes is pushed onto the stack once and popped once, yielding amortized constant time per operation:

$$
T = O(1) \text{ amortized}
$$

**Space.** The explicit stack stores at most one root-to-leaf left spine at any time:

$$
S = O(h)
$$

## Variants & follow-ups

- **Binary Tree Inorder Traversal** ([5.7](../ch05-trees/binary-tree-inorder-traversal-iterative.md)): the one-shot iterative traversal that this iterator converts into a stateful streaming interface.
- **Peeking Iterator** ([18.3](peeking-iterator.md)): a related design pattern in the iterator-decorator family.
- **Interview follow-up (constant-time `hasNext()` without lookahead):** Because the stack invariant guarantees that the next smallest unvisited node always sits at the top of the stack, `hasNext()` reduces to a constant-time emptiness check with no auxiliary lookahead buffer. The amortized $O(1)$ bound on `next()` follows directly from the aggregate accounting argument that every node enters and leaves the stack at most once.
