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
    pub fn has_path_sum(&self, root: Option<NodeIndex>, target_sum: i32) -> bool {
        let Some(idx) = root else {
            return false;
        };
        let node = &self.nodes[idx];

        if node.left.is_none() && node.right.is_none() {
            return target_sum == node.val;
        }

        let remaining = target_sum - node.val;
        self.has_path_sum(node.left, remaining) || self.has_path_sum(node.right, remaining)
    }
}
