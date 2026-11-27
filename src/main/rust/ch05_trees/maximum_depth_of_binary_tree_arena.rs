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
    fn max_depth(&self, root: Option<NodeIndex>) -> i32 {
        let Some(idx) = root else { return 0; };
        let node = &self.nodes[idx];
        1 + self.max_depth(node.left).max(self.max_depth(node.right))
    }
}
