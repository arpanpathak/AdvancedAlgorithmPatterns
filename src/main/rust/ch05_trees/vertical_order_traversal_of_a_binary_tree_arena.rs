// Idiomatic Rust (Arena / Simplified)
use std::collections::{HashMap, VecDeque};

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
    pub fn vertical_traversal(&self, root: Option<NodeIndex>) -> Vec<Vec<i32>> {
        let Some(root_idx) = root else {
            return Vec::new();
        };

        let mut columns: HashMap<i32, Vec<(i32, i32)>> = HashMap::new();
        let mut queue = VecDeque::from([(root_idx, 0_i32, 0_i32)]);
        let mut min_col = 0;
        let mut max_col = 0;

        while let Some((idx, row, col)) = queue.pop_front() {
            let node = &self.nodes[idx];
            columns.entry(col).or_default().push((row, node.val));
            min_col = min_col.min(col);
            max_col = max_col.max(col);

            if let Some(left) = node.left {
                queue.push_back((left, row + 1, col - 1));
            }
            if let Some(right) = node.right {
                queue.push_back((right, row + 1, col + 1));
            }
        }

        let mut result = Vec::with_capacity((max_col - min_col + 1) as usize);

        for col in min_col..=max_col {
            if let Some(mut items) = columns.remove(&col) {
                items.sort_unstable();
                result.push(items.into_iter().map(|(_, val)| val).collect());
            }
        }

        result
    }
}
