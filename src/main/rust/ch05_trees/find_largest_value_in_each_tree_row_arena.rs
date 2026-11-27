// Idiomatic Rust (Arena / Simplified)
use std::collections::VecDeque;

type NodeIndex = usize;

pub struct Node {
    pub val: i32,
    pub left: Option<NodeIndex>,
    pub right: Option<NodeIndex>,
}

pub fn largest_values(nodes: &[Node], root: Option<NodeIndex>) -> Vec<i32> {
    let mut result = Vec::new();
    let Some(root_idx) = root else {
        return result;
    };

    let mut queue = VecDeque::new();
    queue.push_back(root_idx);

    while !queue.is_empty() {
        let mut level_max = i32::MIN;

        for _ in 0..queue.len() {
            if let Some(idx) = queue.pop_front() {
                let node = &nodes[idx];
                level_max = level_max.max(node.val);

                if let Some(left) = node.left {
                    queue.push_back(left);
                }
                if let Some(right) = node.right {
                    queue.push_back(right);
                }
            }
        }
        result.push(level_max);
    }

    result
}
