# 5.36 Serialize And Deserialize N-ary Tree

> **Source:** [`src/main/kotlin/tree/SerializeAndDeserializeNArrayTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/SerializeAndDeserializeNArrayTree.kt)
> **Pattern:** Preorder traversal with child-count encoding · **Core page**

## The Problem

Design `serialize(root)` and `deserialize(data)` operations for an **N-ary tree**, in which each node may have an arbitrary number of children. The `serialize` operation encodes the tree into a single string, and the `deserialize` operation reconstructs an identical tree from that string.

- Constraints: node values fit in a 32-bit signed integer; each node may have any non-negative number of children; tree sizes up to $10^4$.

## Examples

```
Example 1:
Input:
        1
      / | \
     2  3  4
    / \    |
   5   6   7
Output: serialize   -> "1:3,2:2,5:0,6:0,3:0,4:1,7:0"
        deserialize -> identical N-ary tree
Explanation:
- Preorder emits each node as "val:childCount": root 1 has 3 children ("1:3"), child 2 has 2 children ("2:2") followed by leaves "5:0" and "6:0", child 3 is a leaf ("3:0"), and child 4 has 1 child ("4:1") followed by leaf "7:0".
- Deserialization reads each "val:childCount" header and recursively parses exactly childCount subtrees, reconstructing the original tree.

Example 2:
Input:  root = null
Output: serialize   -> ""
        deserialize -> null
Explanation:
- An empty N-ary tree encodes to the empty string "", and deserialize returns null immediately when data is empty.
```

<figure>
<img src="../figures/ch05_serialize_and_deserialize_n_ary_tree.svg" alt="Serialize And Deserialize N-ary Tree diagram"/>
</figure>

## Intuition: Preorder Traversal with Child Counts

Consider the example tree encoded as `"1:3,2:2,5:0,6:0,3:0,4:1,7:0"`. Reading from left to right, the opening token `"1:3"` announces that node `1` owns the next 3 complete child subtrees. The next token `"2:2"` creates node `2` as the first child of `1` and immediately claims the next 2 subtrees: `"5:0"` (leaf `5`) and `"6:0"` (leaf `6`). Once those 2 leaves finish, node `2` is complete, so the parser moves on to `"3:0"` as the second child of `1`, and finally `"4:1"` with its single child `"7:0"` as the third child of `1`. Every subtree knows its exact boundary as soon as its header is read.

Without those child counts, a plain preorder listing of node values cannot uniquely identify an N-ary tree, because distinct ordered trees share identical preorder sequences (for instance, node `1` with children `[2, 3]` and a linear chain `1 -> 2 -> 3` both yield `[1, 2, 3]`). In a binary tree, emitting explicit `null` markers for absent children resolves this ambiguity because every node has a fixed branching factor of 2 (see [5.5](serialize-and-deserialize-binary-tree.md)). Attempting to generalize fixed-arity `null` padding to an N-ary tree of $n$ nodes by padding every node to the global maximum degree $k_{\max}$ wastes $\Theta(n \cdot k_{\max})$ space on sparse trees: a root with $10^4$ leaf children would emit $10^8$ sentinel tokens. Conversely, emitting an end-of-children sentinel per node doubles the token stream to $2n$ tokens and introduces sentinel-matching branches in the parser.

Pairing each node value with its exact out-degree eliminates both wasted padding and extra sentinel tokens:

> For each node, emit `value:childCount`, followed recursively by the encodings of its children in order. The `childCount` field informs the deserializer of the exact number of child subtrees to parse next, eliminating ambiguity without sentinel markers.

<div class="callout keyidea">
<span class="label">Key idea</span>

Let $n$ be the number of nodes in an ordered rooted tree, and represent its preorder sequence as pairs $(v_i, d_i)$ for $0 \le i < n$, where $v_i$ is the $i$-th node value and $d_i = |\text{children}(v_i)|$ is its out-degree. Every subtree starting at token index $p$ occupies a unique self-delimiting contiguous slice $[p, q]$ whose endpoint $q$ satisfies $\sum_{i=p}^{q} (1 - d_i) = 1$, while every strict prefix $[p, r]$ (for $p \le r < q$) satisfies $\sum_{i=p}^{r} (1 - d_i) \le 0$. Mechanically, each node consumes one expected child slot from its parent and opens $d_i$ new child slots, so the recursive parser closes a subtree at the exact token index $q$ where all opened child slots are filled, allowing one monotonic cursor `index` to reconstruct the entire tree in a single left-to-right pass over $n$ tokens.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

An empty tree (`root == null`) serializes to the empty string `""`. Calling `"".split(",")` in Kotlin, Java, or Python returns a single-element collection `[""]` rather than an empty collection, which would fail integer parsing on `":"`. The deserializer must therefore check `data.isEmpty()` before splitting. Using `":"` as the field separator also preserves negative node values such as `"-5:2"` without ambiguity.

</div>

The table below traces the recursive deserialization of `"1:3,2:2,5:0,6:0,3:0,4:1,7:0"` as the shared cursor `index` advances monotonically:

| Step | Cursor `index` | Token | Node Created | Recursive Calls Scheduled | Subtree Completed |
|---|---|---|---|---|---|
| 1 | `0 -> 1` | `"1:3"` | `Node(1)` | 3 children of `1` | none |
| 2 | `1 -> 2` | `"2:2"` | `Node(2)` | 2 children of `2` | none |
| 3 | `2 -> 3` | `"5:0"` | `Node(5)` | 0 | `5` (child 1 of `2`) |
| 4 | `3 -> 4` | `"6:0"` | `Node(6)` | 0 | `6` (child 2 of `2`), then `2` (child 1 of `1`) |
| 5 | `4 -> 5` | `"3:0"` | `Node(3)` | 0 | `3` (child 2 of `1`) |
| 6 | `5 -> 6` | `"4:1"` | `Node(4)` | 1 child of `4` | none |
| 7 | `6 -> 7` | `"7:0"` | `Node(7)` | 0 | `7` (child 1 of `4`), then `4` (child 3 of `1`), then `1` |

A comma delimiter separates consecutive tokens, where each token has the form `"value:childCount"`. The token stream is exhausted at the exact moment the root call returns, generalizing the binary `null`-marker encoding of [5.5](serialize-and-deserialize-binary-tree.md) to arbitrary out-degree.

## Approach 1: Level-Order Traversal with Child Counts

Breadth-first search (BFS) with per-node child counts achieves the same asymptotic bounds using an explicit queue. Preorder recursion is more concise and directly matches the reference implementation.

## Approach 2: Preorder Traversal with Child-Count Encoding (Optimal)

```kotlin
class SerializeAndDeserializeNArrayTree {
    class Node(var `val`: Int) {
        var children: List<Node?> = listOf()
    }

    class Codec {
        // Encodes a tree to a single string.
        fun serialize(root: Node?): String = when (root) {
            null -> ""
            else -> buildString {
                fun dfs(node: Node?) {
                    node?.let {
                        append("${it.`val`}:${it.children.size}")
                        if (it.children.isNotEmpty()) append(",")
                        it.children.forEachIndexed { index, child ->
                            dfs(child)
                            if (index < it.children.size - 1) append(",")
                        }
                    }
                }
                dfs(root)
            }
        }

        // Decodes your encoded data to a tree.
        fun deserialize(data: String): Node? {
            if (data.isEmpty()) return null

            val tokens = data.split(",")
            var index = 0

            fun parse(): Node? {
                if (index >= tokens.size) return null

                val (valueStr, childCountStr) = tokens[index++].split(":")
                val node = Node(valueStr.toInt())

                node.children = List(childCountStr.toInt()) { parse() }

                return node
            }

            return parse()
        }
    }
}
```

```java
import java.util.*;

class SerializeAndDeserializeNaryTree {
    static class Node {
        public int val;
        public List<Node> children = new ArrayList<>();
        public Node(int val) { this.val = val; }
    }

    static class Codec {
        /**
         * @param root n-ary tree root
         * @return     "val:count,val:count,..." preorder encoding
         */
        public String serialize(Node root) {
            if (root == null) return "";
            StringBuilder sb = new StringBuilder();
            dfs(root, sb);
            return sb.toString();
        }

        private void dfs(Node node, StringBuilder sb) {
            sb.append(node.val).append(':').append(node.children.size());

            for (Node child : node.children) {
                sb.append(',');
                dfs(child, sb);
            }
        }

        /**
         * @param data serialized string
         * @return     reconstructed n-ary tree
         */
        public Node deserialize(String data) {
            if (data.isEmpty()) return null;
            String[] tokens = data.split(",");
            int[] idx = {0};
            return parse(tokens, idx);
        }

        private Node parse(String[] tokens, int[] idx) {
            String[] parts = tokens[idx[0]++].split(":");
            Node node = new Node(Integer.parseInt(parts[0]));
            int count = Integer.parseInt(parts[1]);

            for (int i = 0; i < count; i++) node.children.add(parse(tokens, idx));
            return node;
        }
    }
}
```

```cpp
#include <sstream>
#include <string>
#include <vector>

struct Node {
    int val;
    std::vector<Node*> children;
    explicit Node(int v) : val(v) {}
};

class Codec {
    void dfs(const Node* node, std::string& out) const {
        if (!out.empty()) out.push_back(',');
        out += std::to_string(node->val) + ':' + std::to_string(node->children.size());

        for (const Node* child : node->children) {
            dfs(child, out);
        }
    }

    Node* parse(const std::vector<std::string>& tokens, std::size_t& idx) const {
        if (idx >= tokens.size()) return nullptr;

        const std::string& token = tokens[idx++];
        std::size_t sep = token.find(':');
        int val = std::stoi(token.substr(0, sep));
        int count = std::stoi(token.substr(sep + 1));

        Node* node = new Node(val);
        node->children.reserve(count);

        for (int i = 0; i < count; ++i) {
            node->children.push_back(parse(tokens, idx));
        }

        return node;
    }

public:
    /**
     * @param root n-ary tree root
     * @return     "val:count,val:count,..." preorder encoding
     */
    std::string serialize(const Node* root) const {
        if (!root) return "";
        std::string out;
        dfs(root, out);
        return out;
    }

    /**
     * @param data serialized string
     * @return     reconstructed n-ary tree
     */
    Node* deserialize(const std::string& data) const {
        if (data.empty()) return nullptr;

        std::vector<std::string> tokens;
        std::stringstream ss(data);
        std::string item;

        while (std::getline(ss, item, ',')) {
            tokens.push_back(item);
        }

        std::size_t idx = 0;
        return parse(tokens, idx);
    }
};
```

```python
class Node:
    def __init__(self, val, children=None):
        self.val = val
        self.children = children if children is not None else []

def serialize(root):
    if not root:
        return ""
    parts = []
    def dfs(node):
        parts.append(f"{node.val}:{len(node.children)}")

        for child in node.children:
            dfs(child)
    dfs(root)
    return ",".join(parts)

def deserialize(data):
    if not data:
        return None
    tokens = data.split(",")
    idx = 0
    def parse():
        nonlocal idx
        val_s, count_s = tokens[idx].split(":")
        idx += 1
        node = Node(int(val_s))
        node.children = [parse() for _ in range(int(count_s))]
        return node

    return parse()
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    children: Vec<NodeIndex>,
}

struct TreeArena {
    nodes: Vec<Node>,
}

impl TreeArena {
    fn new() -> Self {
        Self { nodes: Vec::new() }
    }

    fn alloc(&mut self, val: i32) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node { val, children: Vec::new() });
        idx
    }

    pub fn serialize(&self, root: Option<NodeIndex>) -> String {
        let Some(root_idx) = root else {
            return String::new();
        };

        let mut parts = Vec::new();
        self.dfs_serialize(root_idx, &mut parts);
        parts.join(",")
    }

    fn dfs_serialize(&self, idx: NodeIndex, parts: &mut Vec<String>) {
        let node = &self.nodes[idx];
        parts.push(format!("{}:{}", node.val, node.children.len()));

        for &child in &node.children {
            self.dfs_serialize(child, parts);
        }
    }

    pub fn deserialize(&mut self, data: &str) -> Option<NodeIndex> {
        if data.is_empty() {
            return None;
        }

        let tokens: Vec<&str> = data.split(',').collect();
        let mut cursor = 0;
        self.parse(&tokens, &mut cursor)
    }

    fn parse(&mut self, tokens: &[&str], cursor: &mut usize) -> Option<NodeIndex> {
        let token = *tokens.get(*cursor)?;
        *cursor += 1;

        let (val_str, count_str) = token.split_once(':')?;
        let val = val_str.parse::<i32>().ok()?;
        let count = count_str.parse::<usize>().ok()?;

        let node_idx = self.alloc(val);
        let mut children = Vec::with_capacity(count);

        for _ in 0..count {
            if let Some(child_idx) = self.parse(tokens, cursor) {
                children.push(child_idx);
            }
        }
        self.nodes[node_idx].children = children;
        Some(node_idx)
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

pub struct Node {
    pub val: i32,
    pub children: Vec<Rc<RefCell<Node>>>,
}

impl Node {
    pub fn new(val: i32) -> Self {
        Self { val, children: Vec::new() }
    }
}

struct Codec;

impl Codec {
    fn serialize(&self, root: Option<Rc<RefCell<Node>>>) -> String {
        fn dfs(node: &Rc<RefCell<Node>>, parts: &mut Vec<String>) {
            let n = node.borrow();
            parts.push(format!("{}:{}", n.val, n.children.len()));

            for child in &n.children {
                dfs(child, parts);
            }
        }

        let Some(root_node) = root else {
            return String::new();
        };
        let mut parts = Vec::new();
        dfs(&root_node, &mut parts);
        parts.join(",")
    }

    fn deserialize(&self, data: String) -> Option<Rc<RefCell<Node>>> {
        fn parse(tokens: &[&str], cursor: &mut usize) -> Option<Rc<RefCell<Node>>> {
            let token = *tokens.get(*cursor)?;
            *cursor += 1;

            let (val_str, count_str) = token.split_once(':')?;
            let val = val_str.parse::<i32>().ok()?;
            let count = count_str.parse::<usize>().ok()?;

            let node = Rc::new(RefCell::new(Node::new(val)));

            for _ in 0..count {
                if let Some(child) = parse(tokens, cursor) {
                    node.borrow_mut().children.push(child);
                }
            }
            Some(node)
        }

        if data.is_empty() {
            return None;
        }
        let tokens: Vec<&str> = data.split(',').collect();
        let mut cursor = 0;
        parse(&tokens, &mut cursor)
    }
}
```

## Reading the Code

**Serialization (top-down):**

1. **Writing the node header:** `append("${it.val}:${it.children.size}")` emits one token per node containing the node value, a colon delimiter, and the child count. This count encodes all structural information, replacing the `null` markers required by binary-tree encodings.
2. **Preorder emission of subtrees:** Recursive `dfs(child)` calls emit child subtrees immediately following their parent header. The comma logic places a single delimiter between adjacent tokens.
3. **Empty tree handling:** A null root serializes to `""`. Deserialization checks `data.isEmpty()` before splitting, because splitting an empty string produces a single empty token `[""]`.

**Deserialization (recursive cursor consumption):**

4. **Header parsing:** `tokens[index++].split(":")` reads the next header token and advances the shared cursor. Destructuring extracts the value and child count.
5. **Self-delimiting recursion:** `List(childCountStr.toInt()) { parse() }` constructs the exact number of child subtrees specified by the header. Each nested `parse()` call consumes its own header and subtree, ensuring that after `"1:3"`, the subsequent three subtrees belong to node `1`.
6. **Monotonic cursor advancement:** Because preorder traversal writes children immediately after their parent, the shared `index` cursor is always positioned at the next expected node without backtracking or lookahead.

Tracing `"1:3,2:2,5:0,6:0,3:0,4:1,7:0"`: `parse` reads `1:3` (3 children) -> `2:2` (2 children) -> `5:0` (leaf) -> `6:0` (leaf) -> completes node `2` -> `3:0` (leaf) -> `4:1` (1 child) -> `7:0` (leaf) -> completes node `4` -> completes node `1`. Every token is consumed exactly once and the original tree is reconstructed.

## Dry Run

```
tokens = ["1:3", "2:2", "5:0", "6:0", "3:0", "4:1", "7:0"]

index=0  token="1:3"  -> Node(1), parse 3 children
  index=1  token="2:2"  -> Node(2), parse 2 children
    index=2  token="5:0"  -> Node(5), 0 children -> return Node(5)
    index=3  token="6:0"  -> Node(6), 0 children -> return Node(6)
  return Node(2) with children [5, 6]
  index=4  token="3:0"  -> Node(3), 0 children -> return Node(3)
  index=5  token="4:1"  -> Node(4), parse 1 child
    index=6  token="7:0"  -> Node(7), 0 children -> return Node(7)
  return Node(4) with children [7]
return Node(1) with children [2, 3, 4]   (index=7 == tokens.size, done)
```

## Complexity

**Time.** Let $n$ be the number of nodes in the tree. Every node is visited once during serialization and once during deserialization:

$$
T(n) = O(n)
$$

Each node emits one `"value:childCount"` header during `serialize` and advances the shared cursor `index` by one during `deserialize`.

**Space.** Let $h$ be the height of the tree. The recursion call stack requires $O(h)$ space, and the serialized token buffer holds one token per node in $O(n)$ space:

$$
S(n) = O(n)
$$

Because $h \le n$, the serialized string and split token list dominate total memory usage.

## Variants and Follow-Ups

- **Serialize And Deserialize Binary Tree** ([5.5](serialize-and-deserialize-binary-tree.md)): the binary special case, where `null` markers serve the role that child counts fulfill here.
- **Serialize And Deserialize N-ary Tree (LeetCode 428):** uses the same preorder degree encoding with flat comma-separated integers (`1,3,2,2,5,0,6,0,3,0,4,1,7,0`) rather than colon-separated pairs.
- **Degree-augmented preorder encodings:** any ordered rooted tree is uniquely determined by its preorder node sequence paired with per-node out-degrees, a representation also used in tree canonicalization.
- **Interview follow-up:** *Why is the child count necessary?* Without per-node counts (or explicit end-of-children delimiters), the parser cannot determine where one variable-sized child subtree ends and the next sibling begins. The child count makes every subtree self-delimiting.
