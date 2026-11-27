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
    pub fn range_sum_bst(&self, root: Option<NodeIndex>, low: i32, high: i32) -> i32 {
        let Some(idx) = root else {
            return 0;
        };
        let node = &self.nodes[idx];
        let mut sum = if node.val >= low && node.val <= high {
            node.val
        } else {
            0
        };

        if node.val > low {
            sum += self.range_sum_bst(node.left, low, high);
        }
        if node.val < high {
            sum += self.range_sum_bst(node.right, low, high);
        }

        sum
    }
}
