// Idiomatic Rust (Arena / Simplified)
use std::collections::VecDeque;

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
    /// Returns node values grouped by level from bottom to top.
    pub fn level_order_bottom(&self, root: Option<NodeIndex>) -> Vec<Vec<i32>> {
        let Some(root_idx) = root else { return Vec::new() };

        let mut result = Vec::new();
        let mut queue = VecDeque::from([root_idx]);

        while !queue.is_empty() {
            let level_size = queue.len();
            let mut level = Vec::with_capacity(level_size);

            for _ in 0..level_size {
                if let Some(idx) = queue.pop_front() {
                    let node = &self.nodes[idx];
                    level.push(node.val);
                    if let Some(left) = node.left {
                        queue.push_back(left);
                    }
                    if let Some(right) = node.right {
                        queue.push_back(right);
                    }
                }
            }
            result.push(level);
        }

        result.reverse();
        result
    }
}
