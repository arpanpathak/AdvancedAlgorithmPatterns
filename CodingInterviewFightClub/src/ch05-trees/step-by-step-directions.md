# 5.30 Step-By-Step Directions From A Binary Tree Node To Another

> **Source:** [`src/main/kotlin/tree/StepByStepDirectionsFromANodeToAnother.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/StepByStepDirectionsFromANodeToAnother.kt)
> **Pattern:** Lowest common ancestor + path strings · **Core page**

## The Problem

Given the root of a binary tree with unique node values and two integers `startValue` and `destValue`, return the shortest step-by-step direction string from the start node to the destination node using the characters `'U'` (move to parent), `'L'` (move to left child), and `'R'` (move to right child).

- Constraints: $n \le 10^5$; all node values are unique.

## Examples

```
Example 1:
Input:  root = [5, 1, 2, 3, null, 6, 4], startValue = 3, destValue = 6
Output: "UURL"
Explanation:
- The lowest common ancestor of 3 and 6 is root 5.
- Climb from 3 to 5: 3 -> 1 ('U'), 1 -> 5 ('U'), giving "UU".
- Descend from 5 to 6: 5 -> 2 ('R'), 2 -> 6 ('L'), giving "RL".
- Concatenating both legs yields "UURL".

Example 2:
Input:  root = [2, 1], startValue = 2, destValue = 1
Output: "L"
Explanation:
- Node 2 is the parent of node 1, so LCA(2, 1) = 2.
- Zero upward steps are needed, and stepping left from 2 to 1 yields "L".
```

<figure>
<img src="../figures/ch05_step_by_step_directions.svg" alt="Step-By-Step Directions From A Binary Tree Node To Another diagram"/>
</figure>

## Intuition: Lowest Common Ancestor Path Decomposition

Consider the example tree `root = [5,1,2,3,null,6,4]` with `startValue = 3` and `destValue = 6`. To travel from `3` to `6`, the path must climb upward from `3` to `1` (`'U'`) and from `1` to `5` (`'U'`), where the branches of `3` and `6` first meet, and then descend from `5` right to `2` (`'R'`) and left to `6` (`'L'`), yielding `"UURL"`. Because a tree contains no cycles, there is exactly one simple path between any two nodes, and it always pivots at their [Lowest Common Ancestor (5.3)](lowest-common-ancestor.md): an upward leg of `'U'` moves from `start` to the LCA, followed by a downward leg of `'L'` and `'R'` moves from the LCA to `dest`.

Two alternative approaches carry avoidable overhead. Converting the binary tree of $n$ nodes into an undirected graph (using a parent map or adjacency list) and running BFS from `startValue` to `destValue` finds the shortest path in $O(n)$ time, but allocates $O(n)$ auxiliary graph storage (parent pointers, visited set, queue, and predecessor map) even when the tree is balanced with height $h = O(\log n)$. A second common pitfall is building root-to-node direction strings via immutable string concatenation (`path + "L"`) at each recursive frame, which degrades to $O(h^2)$ time and allocation cost on skewed trees (up to $10^{10}$ character copies for $n = 10^5$).

<div class="callout keyidea">
<span class="label">Key idea</span>

In any rooted tree, let $u$ be the start node, $v$ be the destination node, and $w = \text{LCA}(u, v)$ be their lowest common ancestor. Let $d(w, u)$ and $d(w, v)$ denote the edge distances from $w$ down to $u$ and $v$, respectively. The unique simple path from $u$ to $v$ factors into $d(w, u)$ upward `'U'` edges from $u$ to $w$, followed by the $d(w, v)$ downward `'L'`/`'R'` edges from $w$ to $v$. Mechanically, locating $w$ first restricts both `walk` traversals to the subtree rooted at $w$, skipping all edges above $w$ and using only $O(h)$ recursion stack and mutable buffer space.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

Because `walk` appends direction characters while the recursion stack unwinds from the target back up to `lca`, the characters in `destPath` are recorded in bottom-up (destination-to-LCA) order and must be reversed before concatenation. By contrast, `startPath` contains exclusively `'U'` characters and is invariant under reversal. When `start` is an ancestor of `dest` (`lca === start`), `startPath` is empty; when `dest` is an ancestor of `start` (`lca === dest`), `destPath` is empty. Both boundary cases are handled uniformly without special-case branches.

</div>

The table below traces the intermediate state for `root = [5,1,2,3,null,6,4]`, `startValue = 3`, `destValue = 6`:

| Step | Phase | Active Node | Action / Stack Unwind | `startPath` | `destPath` |
|---|---|---|---|---|---|
| 1 | `findNode` | `5 -> 1 -> 3`, `5 -> 2 -> 6` | Locate `start = Node(3)`, `dest = Node(6)` | `""` | `""` |
| 2 | `lowestCommonAncestor` | `5` | Left returns `3`, right returns `6`; `lca = Node(5)` | `""` | `""` |
| 3 | `walk(5, 3, up=true)` | `3 -> 1` | Target `3` matched; unwind left edge `1 -> 3`, append `'U'` | `"U"` | `""` |
| 4 | `walk(5, 3, up=true)` | `1 -> 5` | Unwind left edge `5 -> 1`, append `'U'` | `"UU"` | `""` |
| 5 | `walk(5, 6, up=false)` | `6 -> 2` | Target `6` matched; unwind left edge `2 -> 6`, append `'L'` | `"UU"` | `"L"` |
| 6 | `walk(5, 6, up=false)` | `2 -> 5` | Unwind right edge `5 -> 2`, append `'R'` | `"UU"` | `"LR"` |
| 7 | Combine | none | Reverse `destPath` (`"LR" -> "RL"`) and concatenate | `"UU"` | `"RL"` -> `"UURL"` |

```kotlin
fun findNode(root: TreeNode?, key: Int): TreeNode? = when {
    root == null -> null
    root.`val` == key -> root
    else -> findNode(root.left, key) ?: findNode(root.right, key)
}

fun lowestCommonAncestor(root: TreeNode?, p: TreeNode?, q: TreeNode?): TreeNode? {
    if (root == null || root === p || root === q) return root

    val left = lowestCommonAncestor(root.left, p, q)
    val right = lowestCommonAncestor(root.right, p, q)

    return when {
        left != null && right != null -> root
        left != null -> left
        else -> right
    }
}

// then: dfs from the LCA to start (collect "U" per edge) and to dest (collect L/R),
// concatenate.
```

Computing the LCA first isolates the exact turning point of the path, ensuring that no redundant edges above the LCA are traversed.

## Approach 1: LCA Followed by Two Path Walks (Optimal)

```kotlin
class StepByStepDirectionsFromANodeToAnother {
    /**
     * @param root        tree root
     * @param startValue  start node value
     * @param destValue   destination node value
     * @return            U/L/R directions
     */
    fun getDirections(root: TreeNode?, startValue: Int, destValue: Int): String {
        val start = findNode(root, startValue)
        val dest = findNode(root, destValue)
        val lca = lowestCommonAncestor(root, start, dest)

        val startPath = StringBuilder()
        val destPath = StringBuilder()

        fun walk(node: TreeNode?, target: TreeNode?, sb: StringBuilder, up: Boolean): Boolean {
            if (node == null) return false
            if (node === target) return true

            if (walk(node.left, target, sb, up)) {
                sb.append(if (up) 'U' else 'L')
                return true
            }
            if (walk(node.right, target, sb, up)) {
                sb.append(if (up) 'U' else 'R')
                return true
            }
            return false
        }

        walk(lca, start, startPath, true)
        walk(lca, dest, destPath, false)

        return startPath.toString() + destPath.reverse().toString()
    }
}
```

```java
public class StepByStepDirections {
    private TreeNode findNode(TreeNode root, int key) {
        if (root == null || root.val == key) return root;
        TreeNode left = findNode(root.left, key);
        return left != null ? left : findNode(root.right, key);
    }

    private TreeNode lca(TreeNode root, TreeNode p, TreeNode q) {
        if (root == null || root == p || root == q) return root;

        TreeNode left = lca(root.left, p, q);
        TreeNode right = lca(root.right, p, q);

        if (left != null && right != null) return root;
        return left != null ? left : right;
    }

    private boolean walk(TreeNode node, TreeNode target, StringBuilder sb, boolean up) {
        if (node == null) return false;
        if (node == target) return true;

        if (walk(node.left, target, sb, up)) { sb.append(up ? 'U' : 'L'); return true; }
        if (walk(node.right, target, sb, up)) { sb.append(up ? 'U' : 'R'); return true; }
        return false;
    }

    /**
     * @param root       tree root
     * @param startValue start node value
     * @param destValue  destination node value
     * @return           U/L/R directions
     */
    public String getDirections(TreeNode root, int startValue, int destValue) {
        TreeNode start = findNode(root, startValue);
        TreeNode dest = findNode(root, destValue);
        TreeNode ancestor = lca(root, start, dest);

        StringBuilder up = new StringBuilder();
        StringBuilder down = new StringBuilder();

        walk(ancestor, start, up, true);
        walk(ancestor, dest, down, false);

        return up.toString() + down.reverse().toString();
    }
}
```

```cpp
#include <algorithm>
#include <string>

class StepByStepDirections {
    TreeNode* findNode(TreeNode* root, int key) {
        if (!root || root->val == key) return root;
        TreeNode* left = findNode(root->left, key);
        return left ? left : findNode(root->right, key);
    }

    TreeNode* lca(TreeNode* root, TreeNode* p, TreeNode* q) {
        if (!root || root == p || root == q) return root;

        TreeNode* left = lca(root->left, p, q);
        TreeNode* right = lca(root->right, p, q);

        if (left && right) return root;
        return left ? left : right;
    }

    bool walk(TreeNode* node, TreeNode* target, std::string& sb, bool up) {
        if (!node) return false;
        if (node == target) return true;

        if (walk(node->left, target, sb, up)) { sb += up ? 'U' : 'L'; return true; }
        if (walk(node->right, target, sb, up)) { sb += up ? 'U' : 'R'; return true; }
        return false;
    }

public:
    /**
     * @param root       tree root
     * @param startValue start node value
     * @param destValue  destination node value
     * @return           U/L/R directions
     */
    std::string getDirections(TreeNode* root, int startValue, int destValue) {
        TreeNode* start = findNode(root, startValue);
        TreeNode* dest = findNode(root, destValue);
        TreeNode* ancestor = lca(root, start, dest);

        std::string up, down;
        walk(ancestor, start, up, true);
        walk(ancestor, dest, down, false);

        std::reverse(down.begin(), down.end());
        return up + down;
    }
};
```

```python
def get_directions(root: Optional["TreeNode"], start_value: int, dest_value: int) -> str:
    """
    @param root:        tree root
    @param start_value: start node value
    @param dest_value:  destination node value
    @return:            U/L/R directions
    """
    def find_node(node, key):
        if not node or node.val == key:
            return node

        return find_node(node.left, key) or find_node(node.right, key)

    def lca(node, p, q):
        if not node or node is p or node is q:
            return node

        left = lca(node.left, p, q)
        right = lca(node.right, p, q)

        if left and right:
            return node

        return left or right

    def walk(node, target, sb, up):
        if not node:
            return False
        if node is target:
            return True

        if walk(node.left, target, sb, up):
            sb.append("U" if up else "L")
            return True
        if walk(node.right, target, sb, up):
            sb.append("U" if up else "R")
            return True

        return False

    start = find_node(root, start_value)
    dest = find_node(root, dest_value)
    ancestor = lca(root, start, dest)

    up, down = [], []
    walk(ancestor, start, up, True)
    walk(ancestor, dest, down, False)

    return "".join(up + down[::-1])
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
    pub fn get_directions(&self, root: Option<NodeIndex>, start_value: i32, dest_value: i32) -> String {
        let Some(start) = self.find_node(root, start_value) else {
            return String::new();
        };
        let Some(dest) = self.find_node(root, dest_value) else {
            return String::new();
        };
        let ancestor = self.lca(root, start, dest);

        let mut up = Vec::new();
        let mut down = Vec::new();
        self.walk(ancestor, start, &mut up, true);
        self.walk(ancestor, dest, &mut down, false);

        down.reverse();
        up.into_iter().chain(down).collect()
    }

    fn find_node(&self, node: Option<NodeIndex>, key: i32) -> Option<NodeIndex> {
        let idx = node?;
        let n = &self.nodes[idx];
        if n.val == key {
            return Some(idx);
        }
        self.find_node(n.left, key).or_else(|| self.find_node(n.right, key))
    }

    fn lca(&self, node: Option<NodeIndex>, p: NodeIndex, q: NodeIndex) -> Option<NodeIndex> {
        let idx = node?;
        if idx == p || idx == q {
            return Some(idx);
        }

        let left = self.lca(self.nodes[idx].left, p, q);
        let right = self.lca(self.nodes[idx].right, p, q);

        match (left, right) {
            (Some(_), Some(_)) => Some(idx),
            (Some(_), None) => left,
            _ => right,
        }
    }

    fn walk(&self, node: Option<NodeIndex>, target: NodeIndex, path: &mut Vec<char>, up: bool) -> bool {
        let Some(idx) = node else {
            return false;
        };
        if idx == target {
            return true;
        }

        if self.walk(self.nodes[idx].left, target, path, up) {
            path.push(if up { 'U' } else { 'L' });
            return true;
        }
        if self.walk(self.nodes[idx].right, target, path, up) {
            path.push(if up { 'U' } else { 'R' });
            return true;
        }

        false
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root        tree root
    /// @param start_value start node value
    /// @param dest_value  destination node value
    /// @return            U/L/R directions
    pub fn get_directions(
        root: Option<Rc<RefCell<TreeNode>>>,
        start_value: i32,
        dest_value: i32,
    ) -> String {
        fn find_node(
            node: &Option<Rc<RefCell<TreeNode>>>,
            key: i32,
        ) -> Option<Rc<RefCell<TreeNode>>> {
            let n = node.as_ref()?;
            if n.borrow().val == key {
                return Some(Rc::clone(n));
            }
            find_node(&n.borrow().left, key).or_else(|| find_node(&n.borrow().right, key))
        }

        fn lca(
            node: &Option<Rc<RefCell<TreeNode>>>,
            p: &Option<Rc<RefCell<TreeNode>>>,
            q: &Option<Rc<RefCell<TreeNode>>>,
        ) -> Option<Rc<RefCell<TreeNode>>> {
            let n = node.as_ref()?;
            if p.as_ref().is_some_and(|np| Rc::ptr_eq(n, np))
                || q.as_ref().is_some_and(|nq| Rc::ptr_eq(n, nq))
            {
                return Some(Rc::clone(n));
            }

            let left = lca(&n.borrow().left, p, q);
            let right = lca(&n.borrow().right, p, q);

            match (left, right) {
                (Some(_), Some(_)) => Some(Rc::clone(n)),
                (Some(l), None) => Some(l),
                (_, r) => r,
            }
        }

        fn walk(
            node: &Option<Rc<RefCell<TreeNode>>>,
            target: &Option<Rc<RefCell<TreeNode>>>,
            path: &mut Vec<char>,
            up: bool,
        ) -> bool {
            let Some(n) = node.as_ref() else {
                return false;
            };
            if target.as_ref().is_some_and(|t| Rc::ptr_eq(n, t)) {
                return true;
            }

            if walk(&n.borrow().left, target, path, up) {
                path.push(if up { 'U' } else { 'L' });
                return true;
            }
            if walk(&n.borrow().right, target, path, up) {
                path.push(if up { 'U' } else { 'R' });
                return true;
            }

            false
        }

        let start = find_node(&root, start_value);
        let dest = find_node(&root, dest_value);
        let ancestor = lca(&root, &start, &dest);

        let mut up = Vec::new();
        let mut down = Vec::new();
        walk(&ancestor, &start, &mut up, true);
        walk(&ancestor, &dest, &mut down, false);

        down.reverse();
        up.into_iter().chain(down).collect()
    }
}
```

## Dry Run

**Input:** `root = [5,1,2,3,null,6,4]`, `startValue = 3`, `destValue = 6`.

```
Tree structure:
        5
       / \
      1   2
     /   / \
    3   6   4

1. findNode(5, 3) -> node 3; findNode(5, 6) -> node 6.
2. lca(5, 3, 6) -> node 5 (3 is in left subtree, 6 is in right subtree).
3. walk(5, 3, startPath, up=true):
     5 -> left(1) -> left(3): target reached, unwinds appending 'U', then 'U'.
     startPath = "UU".
4. walk(5, 6, destPath, up=false):
     5 -> right(2) -> left(6): target reached, unwinds appending 'L', then 'R'.
     destPath = "LR" (collected in bottom-up return order).
5. Reverse destPath -> "RL".
6. Concatenate: "UU" + "RL" = "UURL".
```

## Complexity

**Time.** Let $n$ be the number of nodes in the tree. The algorithm performs a constant number of linear traversals (two node lookups, one LCA pass, and two path walks):

$$
T(n) = O(n)
$$

Each DFS visits every node in its target subtree at most once, and reversing `destPath` touches each downward edge once.

**Space.** Let $h$ be the height of the tree. Both the recursion call stack and the mutable path buffers `startPath` and `destPath` are bounded by $h$:

$$
S(n) = O(h)
$$

In a balanced tree this requires $O(\log n)$ auxiliary space, while in a skewed chain it grows to $O(n)$.

## Variants and Follow-Ups

- **Lowest Common Ancestor** ([5.3](lowest-common-ancestor.md)): provides the core path-decomposition primitive.
- **Alternative root-path prefix stripping:** one can find the paths from `root` to `start` and `root` to `dest` directly, strip their longest common prefix (which ends at the LCA), replace the remaining start-side edges with `'U'`, and append the remaining destination-side edges.
- **Interview follow-up:** *Why must the downward path be reversed while the upward path is not?* The `walk` helper appends direction characters during stack unwinding (from target back to the LCA). Reversing `destPath` restores the top-down LCA-to-destination order, whereas `startPath` consists exclusively of `'U'` characters and is invariant under reversal.
