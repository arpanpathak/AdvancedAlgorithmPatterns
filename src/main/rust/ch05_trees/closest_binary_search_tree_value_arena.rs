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
    pub fn closest_value(&self, root: Option<NodeIndex>, target: f64) -> i32 {
        let Some(root_idx) = root else {
            return 0;
        };

        let mut closest = self.nodes[root_idx].val;
        let mut current = Some(root_idx);

        while let Some(idx) = current {
            let node = &self.nodes[idx];
            let curr_dist = (node.val as f64 - target).abs();
            let best_dist = (closest as f64 - target).abs();

            if curr_dist < best_dist || (curr_dist == best_dist && node.val < closest) {
                closest = node.val;
            }

            current = if target < node.val as f64 {
                node.left
            } else {
                node.right
            };
        }

        closest
    }
}
