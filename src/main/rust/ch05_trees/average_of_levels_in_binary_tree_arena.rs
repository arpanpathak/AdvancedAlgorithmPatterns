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
    pub fn average_of_levels(&self, root: Option<NodeIndex>) -> Vec<f64> {
        let Some(root_idx) = root else {
            return Vec::new();
        };

        let mut result = Vec::new();
        let mut queue = VecDeque::from([root_idx]);

        while !queue.is_empty() {
            let size = queue.len();
            let mut sum = 0.0_f64;

            for _ in 0..size {
                let Some(idx) = queue.pop_front() else {
                    break;
                };
                let node = &self.nodes[idx];
                sum += node.val as f64;

                if let Some(left) = node.left {
                    queue.push_back(left);
                }
                if let Some(right) = node.right {
                    queue.push_back(right);
                }
            }

            result.push(sum / size as f64);
        }

        result
    }
}
