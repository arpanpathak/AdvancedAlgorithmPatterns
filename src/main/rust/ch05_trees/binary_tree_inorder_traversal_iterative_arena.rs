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
