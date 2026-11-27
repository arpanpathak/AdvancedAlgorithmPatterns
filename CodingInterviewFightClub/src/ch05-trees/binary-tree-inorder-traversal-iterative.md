# 5.6 Binary Tree Inorder Traversal (Iterative)

> **Source:** [`src/main/kotlin/tree/BInaryTreeInOrderTraversalIterative.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/BInaryTreeInOrderTraversalIterative.kt)
> **Pattern:** Explicit stack simulation · **Core page**

## The Problem

Given the root of a binary tree, return the **in-order traversal** of its node values (left subtree, node, right subtree) **without recursion**.

- Constraints: $0 \le n \le 100$ in standard benchmark inputs, though the primary motivation is handling large or skewed trees where an $O(h)$ call stack risks stack overflow.

## Examples

```
Example 1:
Input:      1
             \
              2
             /
            3
Output: [1, 3, 2]
Explanation:
- Root 1 has an empty left subtree, so visit 1 first, then descend to right child 2.
- At node 2, visit left child 3 first, then visit 2 itself, producing [1, 3, 2].

Example 2:
Input:  root = []
Output: []
Explanation:
- The tree has no nodes, so the in-order traversal is an empty list.

Example 3:
Input:  root = [1]
Output: [1]
Explanation:
- Node 1 has no left or right children, so visiting left (empty), node (1), right (empty) yields [1].
```

<figure>
<img src="../figures/ch05_binary_tree_inorder_traversal_iterative.svg" alt="Binary Tree Inorder Traversal (Iterative) diagram"/>
</figure>

## Intuition: Replacing the Call Stack with an Explicit Stack

Walking the example tree `1 -> right 2 -> left 3` without recursion shows how an explicit stack replaces active function calls: starting at `1`, push `1` onto the stack and step left into `null`; pop `1`, append `1` to `result`, and step right to `2`; push `2`, step left and push `3`, and step left into `null`; finally pop and append `3`, then pop and append `2`, yielding `[1, 3, 2]`.

Let $n$ denote the number of nodes in the tree and $h$ denote its height. Recursive in-order traversal follows the definition `inorder(node) = inorder(node.left); visit(node); inorder(node.right)`, delegating ancestor retention to the runtime call stack. Each active recursive frame occupies fixed stack space, so on a degenerate skewed tree of height $h = n \approx 10^5$, the bounded thread call stack exhausts its limit and terminates with a stack overflow (`StackOverflowError` or segmentation fault). In addition, recursion cannot pause and resume lazily between visits without coroutine support.

An iterative implementation relocates that exact activation state onto a heap-allocated stack. The governing invariant is that `stack` stores the active left spine of ancestors whose left subtrees are currently being explored and whose own values and right subtrees remain unvisited. At the start of every outer loop iteration (`while (current != null || stack.isNotEmpty())`), every node strictly to the left of `current` (when `current != null`) or strictly to the left of the top of `stack` (when `current == null`) has already been appended to `result`. Pushing each node while descending along `left` pointers defers visitation until a null left child is reached; popping the top node then guarantees its entire left subtree has been processed, permitting immediate recording of its value and transition to `current.right`. As summarized in the [traversal reference](pattern-primer.md), in-order traversal processes the left spine before the node and then the right spine.

<div class="callout keyidea">
<span class="label">Key idea</span>

An explicit heap-allocated stack simulates the recursive call stack by retaining the active left spine of unvisited ancestors. Alternating between a left-spine descent phase (pushing without visiting) and a visit-and-turn-right phase (popping, recording, and advancing to `current.right`) pushes and pops every node exactly once in $O(n)$ time and $O(h)$ heap space.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

The outer loop guard requires both clauses: `current != null || stack.isNotEmpty()`. Checking `stack.isNotEmpty()` alone fails on entry before the root is pushed, and it fails again immediately after popping the root when `stack` becomes empty while `current` points to `root.right`. On an empty tree (`root == null`), both clauses are false on entry and the loop terminates immediately with an empty list.

</div>

Tracing the explicit stack on the example tree (`1 -> right 2 -> left 3`) shows how the two phases alternate until both `current` and `stack` are exhausted:

| Step | Phase | `current` before | `stack` (bottom to top) | `result` | `current` after |
| --- | --- | --- | --- | --- | --- |
| 0 | Init | `1` | `[]` | `[]` | `1` |
| 1 | Descend left | `1` | `[1]` | `[]` | `null` |
| 2 | Pop and visit | `null` | `[]` | `[1]` | `2` (`1.right`) |
| 3 | Descend left | `2` | `[2, 3]` | `[1]` | `null` |
| 4 | Pop and visit | `null` | `[2]` | `[1, 3]` | `null` (`3.right`) |
| 5 | Pop and visit | `null` | `[]` | `[1, 3, 2]` | `null` (`2.right`) |

**Two-phase loop structure:** The outer loop `while (current != null || stack.isNotEmpty())` alternates between a *descent* phase (pushing nodes while moving left) and a *visit* phase (popping a node, recording its value, and stepping right). Each node is pushed once and popped once, guaranteeing $O(n)$ total time.

## Approach 1: Recursion (Baseline for Contrast)

```kotlin
fun inorder(root: TreeNode?): List<Int> = root?.let {
    inorder(it.left) + listOf(it.`val`) + inorder(it.right)
} ?: emptyList()
```

Although concise and direct, the recursive implementation consumes $O(h)$ call-stack frames, which overflows on a skewed tree of approximately $10^5$ nodes. The iterative formulation below preserves the exact visitation order while relocating the stack to heap memory.

## Approach 2: Explicit-Stack Simulation (Optimal)

```kotlin
class BInaryTreeInOrderTraversalIterative {
    /**
     * @param root the root of the binary tree
     * @return     the in-order (left, node, right) node values
     */
    fun inorderTraversal(root: TreeNode?): List<Int> {
        val stack = ArrayDeque<TreeNode>()
        val result = mutableListOf<Int>()
        var current = root

        while (current != null || stack.isNotEmpty()) {
            // Traverse to the leftmost node
            while (current != null) {
                stack.addLast(current)
                current = current.left
            }

            // Visit the node
            current = stack.removeLast()
            result.add(current.`val`)

            // Move to the right subtree
            current = current.right
        }
        return result
    }
}
```

```java
import java.util.*;

public class BinaryTreeInorderTraversalIterative {
    /**
     * @param root the root of the binary tree
     * @return     the in-order (left, node, right) node values
     */
    public List<Integer> inorderTraversal(TreeNode root) {
        Deque<TreeNode> stack = new ArrayDeque<>();
        List<Integer> result = new ArrayList<>();
        TreeNode current = root;

        while (current != null || !stack.isEmpty()) {
            while (current != null) {            // descend the left spine
                stack.push(current);
                current = current.left;
            }
            current = stack.pop();               // leftmost unvisited node
            result.add(current.val);             // visit
            current = current.right;             // now its right subtree
        }

        return result;
    }
}
```

```cpp
#include <vector>
#include <stack>

class BInaryTreeInOrderTraversalIterative {
public:
    /**
     * @param root the root of the binary tree
     * @return     the in-order (left, node, right) node values
     */
    std::vector<int> inorderTraversal(TreeNode* root) {
        std::vector<int> result;
        std::stack<TreeNode*> st;
        TreeNode* current = root;

        while (current != nullptr || !st.empty()) {
            while (current != nullptr) {         // descend the left spine
                st.push(current);
                current = current->left;
            }
            current = st.top();
            st.pop();
            result.push_back(current->val);      // visit
            current = current->right;            // now its right subtree
        }

        return result;
    }
};
```

```python
def inorder_traversal(root: TreeNode | None) -> list[int]:
    """
    @param root: the root of the binary tree
    @return:     the in-order (left, node, right) node values
    """
    stack: list[TreeNode] = []
    result: list[int] = []
    current = root

    while current is not None or stack:
        while current is not None:       # descend the left spine
            stack.append(current)
            current = current.left
        current = stack.pop()            # leftmost unvisited node
        result.append(current.val)       # visit
        current = current.right          # now its right subtree

    return result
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
    /// Returns the in-order traversal of node values without recursion.
    pub fn inorder_traversal(&self, root: Option<NodeIndex>) -> Vec<i32> {
        let mut stack = Vec::new();
        let mut result = Vec::new();
        let mut current = root;

        while current.is_some() || !stack.is_empty() {
            while let Some(idx) = current {
                stack.push(idx);
                current = self.nodes[idx].left;
            }

            if let Some(idx) = stack.pop() {
                result.push(self.nodes[idx].val);
                current = self.nodes[idx].right;
            }
        }

        result
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root the root of the binary tree
    /// @return     the in-order (left, node, right) node values
    pub fn inorder_traversal(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<i32> {
        let mut stack: Vec<Rc<RefCell<TreeNode>>> = Vec::new();
        let mut result = Vec::new();
        let mut current = root;

        while current.is_some() || !stack.is_empty() {
            while let Some(node) = current {
                stack.push(Rc::clone(&node));
                current = node.borrow().left.clone();
            }

            if let Some(node) = stack.pop() {
                result.push(node.borrow().val);
                current = node.borrow().right.clone();
            }
        }

        result
    }
}
```

> **Rust note:** In the LeetCode signature, `stack` stores `Rc` handles (incrementing reference counts on push and dropping them after pop), so each node resides on the stack at most once, matching the memory profile of the other implementations.

## Dry Run

**Input:** the tree above (`1 -> right 2 -> left 3`).

```
stack=[], current=1, result=[]
  descend: push 1, current=null        stack=[1]
  visit:   pop 1, result=[1], current=2
  descend: push 2, current=3; push 3, current=null   stack=[2,3]
  visit:   pop 3, result=[1,3], current=null
  visit:   pop 2, result=[1,3,2], current=null
  stack empty, current=null -> stop
Output: [1, 3, 2]
```

On a binary search tree, in-order traversal produces the keys in non-decreasing sorted order, which makes in-order output the standard validation criterion for BST ordering invariants.

## Complexity

Let $n$ denote the number of nodes in the tree and $h$ denote its height.

**Time.** Each node is pushed once and popped once:

$$
T(n) = O(n)
$$

Because the inner descent loop pushes each node onto `stack` at most once and the visit step pops each node at most once, the total work across both nested loops is strictly linear in $n$.

**Space.** The explicit stack holds at most one left spine at any instant; the worst case occurs on a skewed tree:

$$
S(n) = O(h) \text{ on the heap (no call-stack risk)}, \quad h \in [\log n, n]
$$

At any step, `stack` stores only the unvisited ancestors along the current root-to-node path, ranging from $\log n$ entries on a balanced tree to $n$ entries on a left-skewed chain. Although the asymptotic bounds match recursion, storing the stack on the heap allows a $10^5$-node skewed tree to be traversed safely where a recursive implementation would trigger a `StackOverflowError`.

## Variants and Follow-Ups

- **Iterative pre-order and post-order traversal:** Uses the same explicit-stack skeleton with different visitation points: pre-order records a node upon pushing, whereas post-order tracks whether the right subtree has been processed (using either a previous-node pointer or a reversed pre-order pass).
- **Morris Traversal:** Achieves $O(1)$ auxiliary space by temporarily threading the rightmost node of each left subtree back to its in-order successor, then restoring the pointer upon return.
- **BST Iterator** ([`src/main/kotlin/tree/bst/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/tree/bst/)): Adapts this exact loop into `hasNext()` and `next()` operations; the explicit stack preserves iterator state between calls, and each `next()` performs one descent-and-visit step.
- **Kth Smallest Element In A BST:** Runs this iterative traversal and terminates immediately on the $k$-th popped node.
- **Follow-up question:** How does the recursive version compare? Presenting the recursive definition first establishes correctness clearly, and introducing the explicit-stack version demonstrates stack-safe execution on deep trees.
