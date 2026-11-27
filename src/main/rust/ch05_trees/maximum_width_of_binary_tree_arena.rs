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
    pub fn width_of_binary_tree(&self, root: Option<NodeIndex>) -> i32 {
        let Some(root_idx) = root else {
            return 0;
        };

        let mut queue = VecDeque::from([(root_idx, 0_u64)]);
        let mut max_width = 0_u64;

        while !queue.is_empty() {
            let level_size = queue.len();
            let Some(&(_, left)) = queue.front() else {
                break;
            };
            let mut right = left;

            for _ in 0..level_size {
                let Some((node_idx, pos)) = queue.pop_front() else {
                    break;
                };
                right = pos;
                let norm = pos - left;

                if let Some(left_child) = self.nodes[node_idx].left {
                    queue.push_back((left_child, 2 * norm + 1));
                }
                if let Some(right_child) = self.nodes[node_idx].right {
                    queue.push_back((right_child, 2 * norm + 2));
                }
            }

            max_width = max_width.max(right - left + 1);
        }

        max_width as i32
    }
}
