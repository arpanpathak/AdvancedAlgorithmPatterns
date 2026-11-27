# 5.5 Serialize And Deserialize Binary Tree

> **Source:** [`src/main/kotlin/tree/SerializeAndDeserializeABinaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/SerializeAndDeserializeABinaryTree.kt)
> **Pattern:** Pre-order traversal with null sentinels · **Core page**

## The Problem

Design an algorithm to **serialize** a binary tree into a string and **deserialize** that string back into the original tree structure. Any lossless representation that round-trips identically is permitted.

- Constraints: $0 \le n \le 10^4$; node values fit in a 32-bit signed integer.

## Examples

```
Example 1:
Input:       1
            / \
           2   3
              / \
             4   5
Output: serialize   -> "1,2,null,null,3,4,null,null,5,null,null,"
        deserialize -> [1, 2, 3, null, null, 4, 5]
Explanation:
- Pre-order writes root 1, then left subtree "2,null,null," (leaf 2 with two null children), then right subtree "3,4,null,null,5,null,null,".
- Reading the same token stream in pre-order reconstructs every node and null pointer in exact position.

Example 2:
Input:  root = []
Output: serialize   -> "null,"
        deserialize -> []
Explanation:
- An empty tree emits a single "null," sentinel, which deserialize immediately decodes back to a null root.
```

<figure>
<img src="../figures/ch05_serialize_and_deserialize_binary_tree.svg" alt="Serialize And Deserialize Binary Tree diagram"/>
</figure>

## Intuition: Pre-Order Traversal with Explicit Null Sentinels

Trace how the example tree (`1` with left child `2` and right child `3`, where `3` has leaves `4` and `5`) encodes into `"1,2,null,null,3,4,null,null,5,null,null,"`. Because every missing child writes an explicit `"null"` marker, each subtree announces its own end with no parentheses or length headers: after reading `"1"`, the left call reads `"2"` followed by `"null"` and `"null"`, immediately closing leaf `2` so the very next token `"3"` is guaranteed to be `1.right`. Likewise, `"4,null,null"` closes `3.left` and `"5,null,null"` closes `3.right`, while an empty tree `[]` encodes unambiguously as `"null,"`.

By contrast, a bare pre-order, in-order, or level-order sequence of values does *not* uniquely determine a binary tree, because distinct tree shapes yield identical traversal sequences (for example, a left-leaning chain and a right-leaning chain with the same values produce the same pre-order list). A dual-traversal baseline such as pre-order paired with in-order resolves tree structure only when all node values are strictly unique, breaking on duplicate values and doubling the serialized payload.

Recording an explicit sentinel (`null`) for every absent child resolves this ambiguity without requiring unique keys. In any binary tree with $n$ non-null nodes, there are $2n$ child pointers in total; $n - 1$ of them point to non-root nodes, leaving exactly $2n - (n - 1) = n + 1$ empty child pointers. In a pre-order encoding with sentinels, every non-null token is followed immediately by the complete encodings of its left and right subtrees, and each `null` token terminates a recursive branch. Because any subtree of $k$ nodes emits $k$ value tokens and $k + 1$ `null` tokens (with no proper prefix satisfying that balance), the resulting stream of length $2n + 1$ is prefix-free and self-terminating. Consequently, each recursive `deserialize` call consumes an exact subtree slice from the shared token stream without lookahead.

Post-order with sentinels also round-trips uniquely, but pre-order places each subtree root before its descendants. Consequently, deserialization reads tokens strictly left to right and constructs nodes top-down in the exact order they were emitted.

<div class="callout keyidea">
<span class="label">Key idea</span>

Pre-order emission with explicit `null` sentinels establishes a bijection between binary trees of $n$ nodes and prefix-free token streams of length $2n + 1$ ($n$ values and $n + 1$ sentinels). Because every subtree encoding is self-delimiting, `serialize` (pre-order writer) and `deserialize` (pre-order reader) are exact structural inverses operating over a single shared token stream.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Two implementation pitfalls affect correctness and asymptotic time. First, popping tokens from the front of an array-backed list via `removeAt(0)` shifts $O(n)$ elements per call, degrading deserialization to $O(n^2)$ time; production code should advance an integer cursor `index` or pop from a `VecDeque` or `LinkedList` in $O(1)$ per token. Second, a trailing comma delimiter produces an empty final token after `split(",")`, and an empty tree (`root == null`) serializes to `"null,"`; the deserializer must check for `"null"` or empty tokens before attempting integer parsing.

</div>

<figure>
<img src="../figures/ch05_serialize_and_deserialize_binary_tree_trace.svg" alt="Binary Tree Serialization prefix-free sentinel stream trace"/>
</figure>

Tracing deserialization of `"1,2,null,null,3,4,null,null,5,null,null,"` illustrates how the prefix-free stream self-delimits each subtree without length headers or lookahead:

| Step | Token(s) Consumed | Call Depth | Constructed Node / Return | Pending Subtrees |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `"1"` | `0` | `TreeNode(1)` | `1.left`, `1.right` |
| 2 | `"2"` | `1` | `TreeNode(2)` as `1.left` | `2.left`, `2.right`, `1.right` |
| 3 | `"null"`, `"null"` | `2` | `null`, `null` (`2` complete) | `1.right` |
| 4 | `"3"` | `1` | `TreeNode(3)` as `1.right` | `3.left`, `3.right` |
| 5 | `"4"`, `"null"`, `"null"` | `2 -> 3` | `TreeNode(4)` as `3.left` (`4` complete) | `3.right` |
| 6 | `"5"`, `"null"`, `"null"` | `2 -> 3` | `TreeNode(5)` as `3.right` (`5` complete) | None (return root `1`) |

**Symmetric recursion:** Serialization writes `node.val`, then recurses on `node.left` and `node.right`. Deserialization consumes the next token from the stream, constructs the node, and delegates the remaining stream to recursive calls for `left` and `right`. The two operations are structural inverses: `serialize` performs pre-order writing and `deserialize` performs pre-order reading.

## Approach 1: Level-Order (BFS) Encoding

A breadth-first traversal encodes nodes level by level using a queue, emitting `null` for missing children (for example, `[1,2,3,null,null,4,5]`). This representation is valid and compact, but deserialization requires pairing a queue of parent nodes with an index over the token stream, introducing more bookkeeping than recursive pre-order (similar to the level-fence mechanics in [5.2](binary-tree-level-order-traversal.md)).

## Approach 2: Recursive Pre-Order with Sentinels (Optimal)

Both `serialize` and `deserialize` follow the same recursive pre-order structure, visiting each node and each null sentinel exactly once.

```kotlin
class Codec() {
    // Encodes a tree to a single string.
    /**
     * @param root the root of the binary tree
     * @return     pre-order string with "null," sentinels for missing children
     */
    fun serialize(root: TreeNode?): String {
        val serializedTree = StringBuilder()

        fun dfs(node: TreeNode?) {
            if (node == null) {
                serializedTree.append("null,")
                return
            }
            serializedTree.append("${node.`val`},")
            dfs(node.left)
            dfs(node.right)
        }
        dfs(root)
        return serializedTree.toString()
    }

    // Decodes the encoded string back to a tree.
    /**
     * @param data the string produced by serialize
     * @return     the reconstructed tree root
     */
    fun deserialize(data: String): TreeNode? {
        val nodes = data.split(",").toMutableList()

        fun dfsDeserialize(): TreeNode? {
            if (nodes.isEmpty()) return null
            val value = nodes.removeAt(0)
            if (value == "null") return null

            return TreeNode(value.toInt()).apply {
                left = dfsDeserialize()
                right = dfsDeserialize()
            }
        }
        return dfsDeserialize()
    }
}
```

```java
import java.util.*;

public class Codec {
    /**
     * @param root the root of the binary tree
     * @return     pre-order string with "null," sentinels for missing children
     */
    public String serialize(TreeNode root) {
        StringBuilder sb = new StringBuilder();
        dfs(root, sb);
        return sb.toString();
    }

    private void dfs(TreeNode node, StringBuilder sb) {
        if (node == null) {
            sb.append("null,");
            return;
        }
        sb.append(node.val).append(",");
        dfs(node.left, sb);
        dfs(node.right, sb);
    }

    /**
     * @param data the string produced by serialize
     * @return     the reconstructed tree root
     */
    public TreeNode deserialize(String data) {
        Queue<String> tokens = new LinkedList<>(Arrays.asList(data.split(",")));
        return build(tokens);
    }

    private TreeNode build(Queue<String> tokens) {
        String token = tokens.poll();
        if (token == null || token.equals("null")) return null;
        TreeNode node = new TreeNode(Integer.parseInt(token));
        node.left = build(tokens);
        node.right = build(tokens);
        return node;
    }
}
```

```cpp
#include <string>
#include <sstream>
#include <queue>

class Codec {
    /**
     * @param node  current subtree root
     * @param out   string stream being appended to
     */
    void dfs(TreeNode* node, std::ostringstream& out) {
        if (node == nullptr) {
            out << "null,";
            return;
        }
        out << node->val << ",";
        dfs(node->left, out);
        dfs(node->right, out);
    }

public:
    /**
     * @param root the root of the binary tree
     * @return     pre-order string with "null," sentinels for missing children
     */
    std::string serialize(TreeNode* root) {
        std::ostringstream out;
        dfs(root, out);
        return out.str();
    }

    /**
     * @param data the string produced by serialize
     * @return     the reconstructed tree root
     */
    TreeNode* deserialize(std::string data) {
        std::queue<std::string> tokens;
        std::istringstream in(data);
        std::string token;

        while (std::getline(in, token, ',')) tokens.push(token);
        return build(tokens);
    }

    TreeNode* build(std::queue<std::string>& tokens) {
        std::string token = tokens.front();
        tokens.pop();
        if (token == "null") return nullptr;
        TreeNode* node = new TreeNode(std::stoi(token));
        node->left = build(tokens);
        node->right = build(tokens);
        return node;
    }
};
```

```python
class Codec:
    """
    @param root: the root of the binary tree
    @return:     pre-order string with "null," sentinels for missing children
    """
    def serialize(self, root: TreeNode | None) -> str:
        parts: list[str] = []

        def dfs(node: TreeNode | None) -> None:
            if node is None:
                parts.append("null")
                return
            parts.append(str(node.val))
            dfs(node.left)
            dfs(node.right)

        dfs(root)
        return ",".join(parts)

    """
    @param data: the string produced by serialize
    @return:     the reconstructed tree root
    """
    def deserialize(self, data: str) -> TreeNode | None:
        tokens = data.split(",")
        index = 0

        def build() -> TreeNode | None:
            nonlocal index
            token = tokens[index]
            index += 1
            if token == "null":
                return None
            node = TreeNode(int(token))
            node.left = build()
            node.right = build()
            return node

        return build()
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

    pub fn serialize(&self, root: Option<NodeIndex>) -> String {
        let mut parts = Vec::new();
        self.write_preorder(root, &mut parts);
        parts.join(",")
    }

    fn write_preorder(&self, node: Option<NodeIndex>, parts: &mut Vec<String>) {
        let Some(idx) = node else {
            parts.push("null".to_string());
            return;
        };
        let n = &self.nodes[idx];
        parts.push(n.val.to_string());
        self.write_preorder(n.left, parts);
        self.write_preorder(n.right, parts);
    }

    pub fn deserialize(data: &str) -> (Self, Option<NodeIndex>) {
        let mut arena = Self { nodes: Vec::new() };
        let mut tokens = data.split(',');
        let root = arena.read_preorder(&mut tokens);
        (arena, root)
    }

    fn read_preorder<'a>(&mut self, tokens: &mut std::str::Split<'a, char>) -> Option<NodeIndex> {
        let token = tokens.next()?;
        if token == "null" || token.is_empty() {
            return None;
        }
        let val = token.parse().ok()?;
        let idx = self.alloc(val);
        let left = self.read_preorder(tokens);
        let right = self.read_preorder(tokens);
        self.nodes[idx].left = left;
        self.nodes[idx].right = right;
        Some(idx)
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::VecDeque;
use std::rc::Rc;

impl Codec {
    /// @param root the root of the binary tree
    /// @return     pre-order string with "null" sentinels for missing children
    pub fn serialize(&self, root: Option<Rc<RefCell<TreeNode>>>) -> String {
        let mut parts = Vec::new();
        Self::dfs(&root, &mut parts);
        parts.join(",")
    }

    fn dfs(node: &Option<Rc<RefCell<TreeNode>>>, parts: &mut Vec<String>) {
        let Some(n) = node else {
            parts.push("null".to_string());
            return;
        };
        let borrowed = n.borrow();
        parts.push(borrowed.val.to_string());
        Self::dfs(&borrowed.left, parts);
        Self::dfs(&borrowed.right, parts);
    }

    /// @param data the string produced by serialize
    /// @return     the reconstructed tree root
    pub fn deserialize(&self, data: String) -> Option<Rc<RefCell<TreeNode>>> {
        let mut tokens: VecDeque<String> = data.split(',').map(str::to_string).collect();
        Self::build(&mut tokens)
    }

    fn build(tokens: &mut VecDeque<String>) -> Option<Rc<RefCell<TreeNode>>> {
        let token = tokens.pop_front()?;
        if token == "null" || token.is_empty() {
            return None;
        }
        let node = Rc::new(RefCell::new(TreeNode::new(token.parse().ok()?)));
        node.borrow_mut().left = Self::build(tokens);
        node.borrow_mut().right = Self::build(tokens);
        Some(node)
    }
}
```

## Dry Run

**Input:** the example tree above. Serialization:

```
dfs(1):   append "1,"   -> "1,"
  dfs(2): append "2,"   -> "1,2,"
    dfs(null)  -> "null,"  -> "1,2,null,"
    dfs(null)  -> "null,"  -> "1,2,null,null,"
  dfs(3): append "3,"   -> "1,2,null,null,3,"
    dfs(4): append "4," -> "1,2,null,null,3,4,"
      dfs(null) -> "null,"
      dfs(null) -> "null,"
    dfs(5): append "5," -> "...,5,"
      dfs(null) -> "null,"
      dfs(null) -> "null,"
Output: "1,2,null,null,3,4,null,null,5,null,null,"
```

Deserialization (token stream consumed left to right, root first):

```
pop "1"   -> node 1,  left = build() ...
  pop "2"   -> node 2, left=build() -> pop "null" -> null
                        right=build() -> pop "null" -> null
  pop "3"   -> node 3, left=build() ...
    pop "4" -> node 4, left=null, right=null
    pop "5" -> node 5, left=null, right=null
-> returns 1 with the full tree restored
```

Any binary tree with $n$ nodes has $n + 1$ null child pointers, so the 5-node example emits 6 `null` tokens and $2n + 1 = 11$ total tokens. This invariant guarantees that the pre-order token stream is self-terminating.

## Complexity

**Time.** For a binary tree of $n$ nodes, each of the $n$ nodes and $n + 1$ null sentinels is processed once in both directions, plus $O(n)$ tokenization:

$$
T(n) = O(n)
$$

Both `serialize` and `deserialize` emit or consume each of the $2n + 1$ tokens in $O(1)$ amortized work per token when deserialization advances an index or pops from a queue.

**Space.** For a tree of $n$ nodes and height $h$, the serialized string occupies $O(n)$ space and the recursion stack uses $O(h)$ auxiliary space:

$$
S(n) = O(n) \text{ output} + O(h) \text{ stack}, \quad h \in [\log n, n]
$$

Storing all $2n + 1$ tokens requires $O(n)$ string memory, while the call stack holds at most $h$ active parent frames at once, ranging from $O(\log n)$ on a balanced tree to $O(n)$ on a skewed chain.

## Variants and Follow-Ups

- **Serialize and Deserialize N-ary Tree** ([`src/main/kotlin/tree/SerializeAndDeserializeNArrayTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/SerializeAndDeserializeNArrayTree.kt)): Uses pre-order traversal paired with a child-count token per node so the deserializer knows how many subtrees to parse.
- **Construct Binary Tree From Preorder And Inorder** ([`src/main/kotlin/tree/ConstructBinaryTreeFromPreorderAndInOrderTraversal.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/ConstructBinaryTreeFromPreorderAndInOrderTraversal.kt)): Omits sentinels by combining two traversals, using pre-order for roots and in-order to partition left and right subtrees.
- **Recover A Tree From Preorder Traversal** ([5.19](recover-a-tree-from-preorder.md)): Uses pre-order traversal annotated with depth dashes (`"1-2--3"`) instead of explicit null sentinels.
- **Follow-up question:** *Can the trailing comma be omitted?* Yes; joining tokens with `","` (as in the Python and Rust implementations) omits the trailing delimiter cleanly, whereas appending `","` after each token avoids special-casing the last element.
- **Follow-up question:** *Why prefer pre-order with sentinels over level-order or JSON?* Any self-describing format is valid, and level-order with sentinels achieves the same $O(n)$ time and space bounds. Pre-order with sentinels keeps the serializer and deserializer structurally identical without requiring queue management on the read side.
