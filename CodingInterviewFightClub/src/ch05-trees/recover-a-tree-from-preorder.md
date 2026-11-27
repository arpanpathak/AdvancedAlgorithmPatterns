# 5.19 Recover A Tree From Preorder

> **Source:** [`src/main/kotlin/tree/RecoverATreeFromPreOrderTraversal.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/RecoverATreeFromPreOrderTraversal.kt)
> **Pattern:** Depth-guided reconstruction · **Core page**

## The Problem

Given a string `traversal` encoding the preorder traversal of a binary tree, where each node's value is preceded by $D$ dash characters (`-`) indicating its depth $D$ (with the root at depth $0$), reconstruct and return the binary tree. If a node has only one child, that child is guaranteed to be the left child.

- Constraints: $1 \le n \le 1000$.

## Examples

```
Example 1:
Input:  traversal = "1-2--3--4-5--6--7"
Output: [1, 2, 5, 3, 4, 6, 7]
Explanation:
- "1" (0 dashes) is the root at depth 0.
- "-2" (1 dash) is 1.left; "--3" and "--4" (2 dashes) are 2.left and 2.right.
- "-5" (1 dash) returns to depth 1 as 1.right; "--6" and "--7" (2 dashes) are 5.left and 5.right.

Example 2:
Input:  traversal = "1-401--349---90--88"
Output: [1, 401, null, 349, 88, 90]
Explanation:
- Root 1 has only one depth-1 child "-401", so 401 is placed as 1.left (1.right is null).
- Node 401 has depth-2 children "--349" (left) and "--88" (right); node 349 has single depth-3 child "---90" as 349.left.
```

<figure>
<img src="../figures/ch05_recover_a_tree_from_preorder.svg" alt="Recover A Tree From Preorder diagram"/>
</figure>

## Intuition: Depth Matching with a Shared Cursor

Follow a single cursor `index` across the example string `"1-2--3--4-5--6--7"` while passing each recursive call the depth it expects to parse. At depth `0`, `buildTree(0)` counts `0` dashes before `1`, constructs root `1`, and calls `buildTree(1)` for `1.left`. That call counts `1` dash (`-2`), constructs `2`, and calls `buildTree(2)`, which consumes `--3`. When `3` requests its left child via `buildTree(3)`, the cursor counts `2` dashes before `4` and sees `2 != 3`: `--4` sits at depth `2`, so it cannot belong beneath `3`. Rewinding `index` back over those `2` dashes returns `null` for `3`'s children and leaves the cursor positioned right at `--4` so the enclosing call for `2.right` at depth `2` immediately consumes `4`.

A string-splitting baseline instead attempts to partition `traversal` at each node by scanning forward for the boundary between the left and right subtrees of depth `depth + 1` and slicing substrings recursively. On a skewed tree of $n$ nodes, repeatedly scanning substrings degrades time complexity to $O(n^2)$ and allocates $O(n^2)$ characters of intermediate string slices.

The optimal recursive parser formalizes this lookahead-and-rewind mechanism using the structural invariant of depth-annotated preorder streams. Every subtree rooted at a node $u$ of depth $d$ occupies a contiguous segment of `traversal` in which all descendant tokens have depth strictly greater than $d$, terminated immediately by either the end of the string or a token of depth $d' \le d$, where $d'$ is the leading dash count of the next unconsumed token. Because any single child is guaranteed to be a left child, the shared cursor `index` determines subtree membership with a single depth check: `buildTree(depth)` counts the leading dashes of the next token; if the dash count equals `depth`, it parses the node value and recursively constructs `left` and `right` at `depth + 1`; otherwise, it rewinds `index` by the dash count and returns `null`, handing the unconsumed token back to an ancestor's right subtree.

<div class="callout keyidea">
<span class="label">Key idea</span>

A single shared cursor `index` paired with an expected `depth` parameter eliminates substring slicing. Whenever the next token's dash count `currentDepth` does not equal `depth`, the current subtree has ended; rewinding `index -= currentDepth` restores the stream position so the enclosing ancestor call can consume that token at its true depth.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Two parsing traps must be handled carefully. First, node values can contain multiple digits (up to $10^9$), so a `while` loop must accumulate all consecutive numeric digits via `value = value * 10 + digit` rather than reading a single character. Second, omitting the cursor rewind `index -= currentDepth` on a depth mismatch consumes the leading dashes belonging to an ancestor's right child, corrupting every subsequent depth comparison in the stream.

</div>

Tracing `traversal = "1-2--3--4-5--6--7"` illustrates how depth mismatches trigger cursor rewinds at leaf boundaries:

| Step | Call | `index` on Entry | Dashes Read | Match? | Action / Cursor State |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `buildTree(0)` | `0` | `0` | Yes (`0 == 0`) | Parse `1`; advance `index` to `1`; recurse `left = buildTree(1)` |
| 2 | `buildTree(1)` | `1` | `1` | Yes (`1 == 1`) | Parse `2`; advance `index` to `3`; recurse `left = buildTree(2)` |
| 3 | `buildTree(2)` | `3` | `2` | Yes (`2 == 2`) | Parse `3`; advance `index` to `6`; recurse `left = buildTree(3)` |
| 4 | `buildTree(3)` | `6` | `2` | No (`2 != 3`) | Rewind `index` to `6`; return `null` (same for `3.right`) |
| 5 | `buildTree(2)` | `6` | `2` | Yes (`2 == 2`) | Parse `4` as `2.right`; advance `index` to `9`; `buildTree(3)` reads `1 != 3`, rewinds to `9` |
| 6 | `buildTree(1)` | `9` | `1` | Yes (`1 == 1`) | Parse `5` as `1.right`; recursively parse leaves `6` and `7` at depth `2` |

```kotlin
fun buildTree(depth: Int): TreeNode? {
    if (index >= traversal.length) return null

    var currentDepth = 0
    while (index < traversal.length && traversal[index] == '-') {
        currentDepth++
        index++
    }

    if (currentDepth != depth) {
        index -= currentDepth          // rewind: not our node
        return null
    }

    // read the value digits
    var value = 0
    while (index < traversal.length && traversal[index].isDigit()) {
        value = value * 10 + (traversal[index++] - '0')
    }

    val node = TreeNode(value)
    node.left = buildTree(depth + 1)   // children live one level deeper
    node.right = buildTree(depth + 1)
    return node
}
```

**Purpose of the cursor rewind:** Preorder emits each subtree in the order `(node, left, right)`. When `buildTree(depth)` expects a child at `depth` and encounters a token at a shallower depth, that token belongs to an ancestor's right branch. Rewinding `index` restores the stream position so the enclosing call can consume it, following the same shared-cursor discipline used in [5.6](serialize-and-deserialize-binary-tree.md).

**Expected depth for children:** Every child of a node at depth $d$ resides at depth $d + 1$. The equality check `currentDepth != depth` terminates recursion at the exact boundary of each subtree.

## Approach 1: Iterative Stack-Based Parsing

An iterative parser maintains a stack of `(node, depth)` pairs, popping entries until the top of the stack has depth `currentDepth - 1` and attaching the newly parsed node as its left or right child. This approach achieves the same asymptotic bounds with explicit stack management.

## Approach 2: Shared-Cursor Recursion (Optimal)

Using a shared cursor and an expected-depth parameter mirrors the recursive structure of preorder traversal directly.

```kotlin
class RecoverATreeFromPreOrderTraversal {
    private var index = 0

    /**
     * @param traversal preorder-with-dashes string
     * @return          the rebuilt tree root
     */
    fun recoverFromPreorder(traversal: String): TreeNode? {
        index = 0
        return buildTree(0)
    }

    private fun buildTree(depth: Int): TreeNode? {
        if (index >= traversal.length) return null

        var currentDepth = 0
        while (index < traversal.length && traversal[index] == '-') {
            currentDepth++
            index++
        }

        if (currentDepth != depth) {
            index -= currentDepth      // rewind: belongs to a sibling
            return null
        }

        var value = 0
        while (index < traversal.length && traversal[index].isDigit()) {
            value = value * 10 + (traversal[index++] - '0')
        }

        val node = TreeNode(value)
        node.left = buildTree(depth + 1)
        node.right = buildTree(depth + 1)
        return node
    }
}
```

```java
public class RecoverATreeFromPreorder {
    private String s;
    private int index = 0;

    private TreeNode build(int depth) {
        if (index >= s.length()) return null;

        int dashes = 0;

        while (index < s.length() && s.charAt(index) == '-') { dashes++; index++; }

        if (dashes != depth) {
            index -= dashes;                    // rewind
            return null;
        }

        int value = 0;

        while (index < s.length() && Character.isDigit(s.charAt(index))) {
            value = value * 10 + (s.charAt(index++) - '0');
        }

        TreeNode node = new TreeNode(value);
        node.left = build(depth + 1);
        node.right = build(depth + 1);
        return node;
    }

    /**
     * @param traversal preorder-with-dashes string
     * @return          the rebuilt tree root
     */
    public TreeNode recoverFromPreorder(String traversal) {
        s = traversal;
        index = 0;
        return build(0);
    }
}
```

```cpp
#include <cctype>
#include <string>

class RecoverATreeFromPreorder {
    std::string s;
    int index = 0;

    TreeNode* build(int depth) {
        if (index >= static_cast<int>(s.size())) return nullptr;

        int dashes = 0;

        while (index < static_cast<int>(s.size()) && s[index] == '-') { dashes++; index++; }

        if (dashes != depth) {
            index -= dashes;                    // rewind
            return nullptr;
        }

        int value = 0;

        while (index < static_cast<int>(s.size()) && std::isdigit(static_cast<unsigned char>(s[index]))) {
            value = value * 10 + (s[index++] - '0');
        }

        TreeNode* node = new TreeNode(value);
        node->left = build(depth + 1);
        node->right = build(depth + 1);
        return node;
    }

public:
    /**
     * @param traversal preorder-with-dashes string
     * @return          the rebuilt tree root
     */
    TreeNode* recoverFromPreorder(std::string traversal) {
        s = std::move(traversal);
        index = 0;
        return build(0);
    }
};
```

```python
def recover_from_preorder(traversal: str) -> Optional["TreeNode"]:
    """
    @param traversal: preorder-with-dashes string
    @return:          the rebuilt tree root
    """
    index = 0

    def build(depth: int):
        nonlocal index
        if index >= len(traversal):
            return None

        dashes = 0

        while index < len(traversal) and traversal[index] == "-":
            dashes += 1
            index += 1

        if dashes != depth:
            index -= dashes               # rewind
            return None

        value = 0

        while index < len(traversal) and traversal[index].isdigit():
            value = value * 10 + int(traversal[index])
            index += 1

        node = TreeNode(value)
        node.left = build(depth + 1)
        node.right = build(depth + 1)
        return node

    return build(0)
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
    fn alloc(&mut self, val: i32) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node {
            val,
            left: None,
            right: None,
        });
        idx
    }

    pub fn recover_from_preorder(traversal: &str) -> (Self, Option<NodeIndex>) {
        let mut arena = Self { nodes: Vec::new() };
        let bytes = traversal.as_bytes();
        let mut index = 0;
        let root = arena.build(bytes, &mut index, 0);
        (arena, root)
    }

    fn build(&mut self, bytes: &[u8], index: &mut usize, depth: usize) -> Option<NodeIndex> {
        if *index >= bytes.len() {
            return None;
        }

        let mut dashes = 0;

        while *index < bytes.len() && bytes[*index] == b'-' {
            dashes += 1;
            *index += 1;
        }

        if dashes != depth {
            *index -= dashes;
            return None;
        }

        let mut value = 0;

        while *index < bytes.len() && bytes[*index].is_ascii_digit() {
            value = value * 10 + (bytes[*index] - b'0') as i32;
            *index += 1;
        }

        let idx = self.alloc(value);
        let left = self.build(bytes, index, depth + 1);
        let right = self.build(bytes, index, depth + 1);
        self.nodes[idx].left = left;
        self.nodes[idx].right = right;
        Some(idx)
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param traversal preorder-with-dashes string
    /// @return          the rebuilt tree root
    pub fn recover_from_preorder(traversal: String) -> Option<Rc<RefCell<TreeNode>>> {
        let bytes = traversal.as_bytes();
        let mut index = 0usize;

        fn build(bytes: &[u8], index: &mut usize, depth: usize) -> Option<Rc<RefCell<TreeNode>>> {
            if *index >= bytes.len() {
                return None;
            }

            let mut dashes = 0;

            while *index < bytes.len() && bytes[*index] == b'-' {
                dashes += 1;
                *index += 1;
            }

            if dashes != depth {
                *index -= dashes;
                return None;
            }

            let mut value = 0;

            while *index < bytes.len() && bytes[*index].is_ascii_digit() {
                value = value * 10 + (bytes[*index] - b'0') as i32;
                *index += 1;
            }

            let node = Rc::new(RefCell::new(TreeNode::new(value)));
            node.borrow_mut().left = build(bytes, index, depth + 1);
            node.borrow_mut().right = build(bytes, index, depth + 1);
            Some(node)
        }

        build(bytes, &mut index, 0)
    }
}
```

## Dry Run

**Input:** `traversal = "1-2--3--4-5--6--7"`.

```
build(0): dashes=0 (value 1).  node 1.  left = build(1):
  build(1): dashes=1 (value 2).  node 2.  left = build(2):
    build(2): dashes=2 (value 3).  node 3.  children build(3): dashes=2 != 3 -> rewind, null x2.
  right = build(2): dashes=2 (value 4).  node 4.  children build(3): dashes=1 != 3 -> rewind, null x2.
  right of 1: build(1): dashes=1 (value 5).  node 5.  children: 6 (dashes=2), 7 (dashes=2).
```

After constructing node `3`, `build(3)` reads the two dashes before `4`, observes `2 != 3`, and rewinds `index` by 2. The caller `build(2)` then consumes `--4` as the right child of node `2`. In the same manner, `build(3)` under node `4` observes `-5` (1 dash), rewinds, and allows `build(1)` to attach node `5` as the right child of node `1`.

## Complexity

**Time.** For a tree of $n$ nodes encoded in a string of length $L$, each digit is parsed once, and dash prefixes are re-read only at subtree boundaries (amortized $O(L)$, or $O(n)$ when measured in nodes with bounded depth-prefix lengths):

$$
T(n) = O(n)
$$

Because every node spawns exactly two child calls and each failed lookahead rewinds `index` back to the start of the same dash run, the cursor advances linearly across the token stream without substring copying.

**Space.** For a tree of height $h$, the recursion stack depth is bounded by the deepest root-to-leaf path:

$$
S(n) = O(h)
$$

At any point during reconstruction, the call stack holds at most $h + 1$ active `buildTree` frames corresponding to the current ancestor chain.

## Variants and Follow-Ups

- **Construct Binary Tree From Preorder and Inorder** ([5.5](construct-binary-tree-from-preorder-and-inorder.md)): Reconstructs a binary tree using an index map over two traversals.
- **Serialize and Deserialize Binary Tree** ([5.6](serialize-and-deserialize-binary-tree.md)): Uses the same shared-cursor preorder deserialization pattern with explicit null sentinels.
- **Follow-up question:** *Why must the cursor be shared across calls and rewound on depth mismatch?* The depth comparison is the sole mechanism that identifies subtree boundaries. Rewinding hands an unconsumed token back to the caller so ancestor right subtrees can parse it in sequence.
