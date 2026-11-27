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
    /// Returns `true` if the tree rooted at `root` is height-balanced.
    pub fn is_balanced(&self, root: Option<NodeIndex>) -> bool {
        self.check_height(root).is_some()
    }

    fn check_height(&self, node: Option<NodeIndex>) -> Option<usize> {
        let Some(idx) = node else { return Some(0) };

        let left = self.check_height(self.nodes[idx].left)?;
        let right = self.check_height(self.nodes[idx].right)?;

        if left.abs_diff(right) > 1 {
            return None;
        }

        Some(left.max(right) + 1)
    }
}
