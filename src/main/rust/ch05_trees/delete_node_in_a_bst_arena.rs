// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

pub struct Node {
    pub val: i32,
    pub left: Option<NodeIndex>,
    pub right: Option<NodeIndex>,
}

pub struct TreeArena {
    pub nodes: Vec<Node>,
}

impl TreeArena {
    /// Deletes `key` from the BST rooted at `root` and returns the new subtree root.
    pub fn delete_node(&mut self, root: Option<NodeIndex>, key: i32) -> Option<NodeIndex> {
        let idx = root?;
        let (val, left, right) = (
            self.nodes[idx].val,
            self.nodes[idx].left,
            self.nodes[idx].right,
        );

        if key < val {
            self.nodes[idx].left = self.delete_node(left, key);
            return Some(idx);
        }
        if key > val {
            self.nodes[idx].right = self.delete_node(right, key);
            return Some(idx);
        }

        if left.is_none() {
            return right;
        }
        let Some(right_idx) = right else {
            return left;
        };

        let successor = self.min_value(right_idx);
        self.nodes[idx].val = successor;
        self.nodes[idx].right = self.delete_node(Some(right_idx), successor);
        Some(idx)
    }

    fn min_value(&self, mut idx: NodeIndex) -> i32 {
        while let Some(left) = self.nodes[idx].left {
            idx = left;
        }
        self.nodes[idx].val
    }
}
