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
    pub fn zigzag_level_order(&self, root: Option<NodeIndex>) -> Vec<Vec<i32>> {
        let mut result = Vec::new();
        let Some(root_idx) = root else {
            return result;
        };

        let mut queue = VecDeque::from([root_idx]);
        let mut left_to_right = true;

        while !queue.is_empty() {
            let level_size = queue.len();
            let mut level = VecDeque::with_capacity(level_size);

            for _ in 0..level_size {
                if let Some(idx) = queue.pop_front() {
                    let node = &self.nodes[idx];

                    if left_to_right {
                        level.push_back(node.val);
                    } else {
                        level.push_front(node.val);
                    }

                    if let Some(left) = node.left {
                        queue.push_back(left);
                    }
                    if let Some(right) = node.right {
                        queue.push_back(right);
                    }
                }
            }

            result.push(level.into_iter().collect());
            left_to_right = !left_to_right;
        }

        result
    }
}
