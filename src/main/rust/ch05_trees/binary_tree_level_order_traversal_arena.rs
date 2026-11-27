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
    /// Returns node values grouped by level from top to bottom.
    pub fn level_order(&self, root: Option<NodeIndex>) -> Vec<Vec<i32>> {
        let mut queue = VecDeque::<NodeIndex>::from_iter(root);
        let mut levels = Vec::<Vec<i32>>::new();

        while !queue.is_empty() {
            let mut level = Vec::<i32>::with_capacity(queue.len());

            for _ in 0..queue.len() {
                let Some(idx) = queue.pop_front() else { break };
                let node = &self.nodes[idx];

                level.push(node.val);
                queue.extend(node.left);
                queue.extend(node.right);
            }

            levels.push(level);
        }

        levels
    }
}
